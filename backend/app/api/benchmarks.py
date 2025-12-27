"""
压测任务 API 路由
"""
import asyncio
from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import List, Optional
from pydantic import BaseModel

# 支持两种导入方式
try:
    from ..schemas.benchmark import BenchmarkConfig, BenchmarkResult
    from ..core.engine import benchmark_engine
    from ..utils.storage import storage, TaskStatus
except ImportError:
    from app.schemas.benchmark import BenchmarkConfig, BenchmarkResult
    from app.core.engine import benchmark_engine
    from app.utils.storage import storage, TaskStatus

router = APIRouter(prefix="/api/benchmarks", tags=["benchmarks"])


class TaskResponse(BaseModel):
    """任务响应模型"""
    id: str
    status: str
    config: dict
    created_at: str
    updated_at: str
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    result: Optional[dict] = None
    error: Optional[str] = None
    progress: int = 0


class TaskListResponse(BaseModel):
    """任务列表响应"""
    tasks: List[TaskResponse]
    total: int


class CreateTaskRequest(BaseModel):
    """创建任务请求"""
    llm_url: str
    api_key: str = "default"
    model: str = "deepseek-r1"
    num_requests: int
    concurrency: int
    request_timeout: int = 60
    output_tokens: int = 50
    use_long_context: bool = False


class CreateTaskResponse(BaseModel):
    """创建任务响应"""
    task_id: str
    message: str


async def run_benchmark_task(task_id: str, config: dict):
    """后台运行压测任务"""
    try:
        storage.update_task_status(task_id, TaskStatus.RUNNING)
        
        total_requests = config["num_requests"]
        
        async def progress_callback(completed: int):
            progress = int((completed / total_requests) * 100)
            storage.update_task_progress(task_id, progress)
        
        result = await benchmark_engine.run_benchmark(
            num_requests=config["num_requests"],
            concurrency=config["concurrency"],
            request_timeout=config["request_timeout"],
            output_tokens=config["output_tokens"],
            llm_url=config["llm_url"],
            api_key=config["api_key"],
            model=config["model"],
            use_long_context=config["use_long_context"],
            progress_callback=progress_callback,
            task_id=task_id
        )
        
        # 只有在没有被取消且成功的情况下才保存结果
        if isinstance(result, dict) and result.get("status") == "cancelled":
            storage.update_task_status(task_id, status=TaskStatus.CANCELLED)
        else:
            storage.save_task_result(task_id, result)
        
    except asyncio.CancelledError:
        storage.update_task_status(task_id, TaskStatus.CANCELLED)
    except Exception as e:
        storage.update_task_status(task_id, TaskStatus.FAILED, error=str(e))


@router.post("", response_model=CreateTaskResponse)
async def create_benchmark(request: CreateTaskRequest, background_tasks: BackgroundTasks):
    """
    创建并启动压测任务
    """
    config = request.model_dump()
    task_id = storage.create_task(config)
    
    # 在后台运行压测任务
    background_tasks.add_task(run_benchmark_task, task_id, config)
    
    return CreateTaskResponse(
        task_id=task_id,
        message="Benchmark task created and started"
    )


@router.get("", response_model=TaskListResponse)
async def list_benchmarks(limit: int = 50, offset: int = 0):
    """
    获取所有压测任务列表
    """
    tasks = storage.get_all_tasks(limit=limit, offset=offset)
    return TaskListResponse(
        tasks=[TaskResponse(**task) for task in tasks],
        total=len(storage.tasks)
    )


@router.get("/{task_id}", response_model=TaskResponse)
async def get_benchmark(task_id: str):
    """
    获取特定压测任务的详情
    """
    task = storage.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return TaskResponse(**task)


@router.delete("/{task_id}")
async def delete_benchmark(task_id: str):
    """
    删除压测任务
    """
    task = storage.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # 如果任务正在运行，先取消它
    if task["status"] == TaskStatus.RUNNING.value:
        benchmark_engine.cancel_task(task_id)
    
    storage.delete_task(task_id)
    return {"message": "Task deleted successfully"}


@router.post("/{task_id}/rerun", response_model=CreateTaskResponse)
async def rerun_benchmark(task_id: str, background_tasks: BackgroundTasks):
    """
    使用相同配置重新运行压测任务（创建新任务）
    """
    task = storage.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # 允许已完成、失败、取消的任务重新运行
    if task["status"] == TaskStatus.RUNNING.value:
        raise HTTPException(status_code=400, detail="Task is still running")
    
    if task["status"] == TaskStatus.PENDING.value:
        raise HTTPException(status_code=400, detail="Task is pending")
    
    # 使用原任务的配置创建新任务
    config = task["config"]
    new_task_id = storage.create_task(config)

    # 在后台运行新任务
    background_tasks.add_task(run_benchmark_task, new_task_id, config)
    
    return CreateTaskResponse(
        task_id=new_task_id,
        message="Benchmark task created from previous config"
    )


@router.post("/{task_id}/cancel")
async def cancel_benchmark(task_id: str):
    """
    取消正在运行的压测任务
    """
    task = storage.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    if task["status"] != TaskStatus.RUNNING.value:
        raise HTTPException(status_code=400, detail="Task is not running")
    
    benchmark_engine.cancel_task(task_id)
    storage.update_task_status(task_id, TaskStatus.CANCELLED)
    
    return {"message": "Task cancelled successfully"}

