"""
压测引擎模块 - 封装核心压测逻辑
"""
import asyncio
import time
import random
import uuid
import numpy as np
from openai import AsyncOpenAI
from typing import Optional, Dict, Any, Callable
import logging

# 支持两种导入方式
try:
    from .prompts import SHORT_PROMPTS, LONG_PROMPT_PAIRS
except ImportError:
    from app.core.prompts import SHORT_PROMPTS, LONG_PROMPT_PAIRS

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


class BenchmarkEngine:
    """压测引擎类"""
    
    def __init__(self):
        self.running_tasks: Dict[str, asyncio.Task] = {}

    async def run_benchmark(
        self,
        num_requests: int,
        concurrency: int,
        request_timeout: int,
        output_tokens: int,
        llm_url: str,
        api_key: str,
        model: str,
        use_long_context: bool,
        progress_callback: Optional[Callable] = None,
        task_id: str = None
    ) -> Dict[str, Any]:

        if not task_id:
            task_id = str(uuid.uuid4())[:8]
        
        # 创建内部执行协程并包装成 Task
        benchmark_coro = self._run_internal(
            num_requests, concurrency, request_timeout, output_tokens,
            llm_url, api_key, model, use_long_context, progress_callback
        )
        
        main_task = asyncio.create_task(benchmark_coro)

        # 注册任务
        self.running_tasks[task_id] = main_task
        logging.info(f"压测任务 {task_id} 启动...")

        try:
            return await main_task
        except asyncio.CancelledError:
            logging.info(f"压测任务 {task_id} 任务已被外部手动取消...")
            return {"status": "cancelled", "task_id": task_id}
        except Exception as e:
            logging.error(f"压测任务 {task_id} 异常: {str(e)}")
            raise
        finally:
            if task_id in self.running_tasks:
                del self.running_tasks[task_id]
                logging.info(f"压测任务 {task_id} 注册表已清理")

    async def _run_internal(self, num_requests, concurrency, request_timeout, output_tokens,
                            llm_url, api_key, model, use_long_context, progress_callback):
        client = AsyncOpenAI(base_url=llm_url, api_key=api_key)
        semaphore = asyncio.Semaphore(concurrency)
        queue: asyncio.Queue = asyncio.Queue()
        results = []
        worker_tasks = []

        try:
            # 1. 启动 Worker 协程
            for i in range(concurrency):
                t = asyncio.create_task(
                    self.worker(client, semaphore, queue, results, model,
                                output_tokens, request_timeout, use_long_context, progress_callback)
                )
                worker_tasks.append(t)

            # 2. 填充队列：任务 ID + 哨兵值 (None)
            for i in range(num_requests):
                await queue.put(i)

            for _ in range(concurrency):
                await queue.put(None)

            perf_start_time = time.perf_counter()
            try:
                # 等待所有任务处理完成
                await queue.join()
                perf_end_time = time.perf_counter()
            except asyncio.CancelledError:
                perf_end_time = time.perf_counter()
                raise

        finally:
            for w in worker_tasks:
                if not w.done():
                    w.cancel()
            if worker_tasks:
                await asyncio.gather(*worker_tasks, return_exceptions=True)

        duration = perf_end_time - perf_start_time
            
        return self._calculate_metrics(results, num_requests, concurrency, duration, model, output_tokens, use_long_context, request_timeout)

    async def process_stream(self, stream):
        """处理流式响应"""
        first_token_time = None
        total_tokens = 0
        async for chunk in stream:
            if first_token_time is None:
                first_token_time = time.perf_counter()
            if chunk.choices[0].delta.content or getattr(chunk.choices[0].delta, "reasoning_content", None):
                total_tokens += 1
            if chunk.choices[0].finish_reason is not None:
                break
        return first_token_time, total_tokens

    async def make_request(
        self, 
        client: AsyncOpenAI, 
        model: str, 
        output_tokens: int, 
        request_timeout: int, 
        use_long_context: bool
    ):
        """发送单个请求"""
        if use_long_context:
            prompt_pair = random.choice(LONG_PROMPT_PAIRS)
            content = prompt_pair["context"] + "\n\n" + prompt_pair["prompt"]
        else:
            content = random.choice(SHORT_PROMPTS)

        try:
            req_start_time = time.perf_counter()

            stream = await client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": content}],
                max_tokens=output_tokens,
                stream=True
            )
            
            first_token_time, total_tokens = await asyncio.wait_for(
                self.process_stream(stream), timeout=request_timeout
            )
            
            req_end_time = time.perf_counter()
            elapsed_time = req_end_time - req_start_time
            ttft = first_token_time - req_start_time if first_token_time else None
            tokens_per_second = total_tokens / elapsed_time if elapsed_time > 0 else 0
            return total_tokens, elapsed_time, tokens_per_second, ttft

        except asyncio.TimeoutError:
            logging.warning(f"Request timed out after {request_timeout} seconds")
            return None
        except Exception as e:
            logging.error(f"Error during request: {str(e)}")
            return None

    async def worker(
        self,
        client: AsyncOpenAI,
        semaphore: asyncio.Semaphore,
        queue: asyncio.Queue,
        results: list,
        model: str,
        output_tokens: int,
        request_timeout: int,
        use_long_context: bool,
        progress_callback: Optional[Callable] = None
    ):
        """工作协程"""
        while True:
            async with semaphore:
                task_id = await queue.get()
                if task_id is None:
                    queue.task_done()
                    break
                result = await self.make_request(
                    client, model, output_tokens, request_timeout, use_long_context
                )
                if result:
                    results.append(result)
                    if progress_callback:
                        await progress_callback(len(results))
                else:
                    logging.warning(f"Request {task_id} failed")
                queue.task_done()

    def _calculate_metrics(self, results, num_requests, concurrency, total_time, model, output_tokens, use_long_context, request_timeout):
        """计算性能指标，返回前端兼容的格式"""
        if not results:
            return {"error": "No successful requests"}

        tokens_list, latencies, tps_list, ttft_list = zip(*results)
        
        # 过滤 None 值
        latencies = [x for x in latencies if x is not None]
        tps_list = [x for x in tps_list if x is not None]
        ttft_list = [x for x in ttft_list if x is not None]
        tokens_list = [x for x in tokens_list if x is not None]

        def get_p(data, p, reverse=False):
            if not data: 
                return None
            return float(np.percentile(data, 100-p if reverse else p))

        successful_requests = len(results)
        total_tokens = sum(tokens_list) if tokens_list else 0
        
        # 防止除零错误
        if total_time <= 0:
            total_time = 0.001

        # 返回前端期望的结构
        return {
            "total_requests": num_requests,
            "successful_requests": successful_requests,
            "concurrency": concurrency,
            "request_timeout": request_timeout,
            "max_output_tokens": output_tokens,
            "use_long_context": use_long_context,
            "model": model,
            "total_time": total_time,
            "requests_per_second": successful_requests / total_time if total_time > 0 else 0,
            "total_output_tokens": total_tokens,
            "latency": {
                "average": sum(latencies) / len(latencies) if latencies else 0,
                "p50": get_p(latencies, 50),
                "p95": get_p(latencies, 95),
                "p99": get_p(latencies, 99)
            },
            "tokens_per_second": {
                "average": sum(tps_list) / len(tps_list) if tps_list else 0,
                "p50": get_p(tps_list, 50, True),
                "p95": get_p(tps_list, 95, True),
                "p99": get_p(tps_list, 99, True)
            },
            "time_to_first_token": {
                "average": sum(ttft_list) / len(ttft_list) if ttft_list else 0,
                "p50": get_p(ttft_list, 50),
                "p95": get_p(ttft_list, 95),
                "p99": get_p(ttft_list, 99)
            }
        }
    
    def cancel_task(self, task_id: str) -> bool:
        """取消正在运行的任务"""
        task = self.running_tasks.get(task_id)
        if task and not task.done():
            task.cancel()
            return True
        return False


# 全局引擎实例
benchmark_engine = BenchmarkEngine()
