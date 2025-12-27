"""
数据存储模块 - 处理压测任务和结果的持久化
"""
import json
import os
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Any
from enum import Enum


class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class BenchmarkStorage:
    """压测任务存储管理"""
    
    def __init__(self, data_dir: str = None):
        if data_dir is None:
            self.data_dir = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                "data"
            )
        else:
            self.data_dir = data_dir
        
        self.tasks_file = os.path.join(self.data_dir, "tasks.json")
        self._ensure_data_dir()
        self._load_tasks()
    
    def _ensure_data_dir(self):
        """确保数据目录存在"""
        os.makedirs(self.data_dir, exist_ok=True)
    
    def _load_tasks(self):
        """从文件加载任务"""
        if os.path.exists(self.tasks_file):
            try:
                with open(self.tasks_file, 'r', encoding='utf-8') as f:
                    self.tasks = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.tasks = {}
        else:
            self.tasks = {}
    
    def _save_tasks(self):
        """保存任务到文件"""
        with open(self.tasks_file, 'w', encoding='utf-8') as f:
            json.dump(self.tasks, f, indent=2, ensure_ascii=False)
    
    def create_task(self, config: Dict[str, Any]) -> str:
        """创建新任务"""
        task_id = str(uuid.uuid4())
        task = {
            "id": task_id,
            "config": config,
            "status": TaskStatus.PENDING.value,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "started_at": None,
            "completed_at": None,
            "result": None,
            "error": None,
            "progress": 0
        }
        self.tasks[task_id] = task
        self._save_tasks()
        return task_id
    
    def get_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        """获取任务详情"""
        return self.tasks.get(task_id)
    
    def get_all_tasks(self, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        """获取所有任务列表"""
        sorted_tasks = sorted(
            self.tasks.values(),
            key=lambda x: x.get("created_at", ""),
            reverse=True
        )
        return sorted_tasks[offset:offset + limit]
    
    def update_task_status(
        self, 
        task_id: str, 
        status: TaskStatus,
        error: Optional[str] = None
    ) -> bool:
        """更新任务状态"""
        if task_id not in self.tasks:
            return False
        
        self.tasks[task_id]["status"] = status.value
        self.tasks[task_id]["updated_at"] = datetime.now().isoformat()
        
        if status == TaskStatus.RUNNING:
            self.tasks[task_id]["started_at"] = datetime.now().isoformat()
        elif status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]:
            self.tasks[task_id]["completed_at"] = datetime.now().isoformat()
        
        if error:
            self.tasks[task_id]["error"] = error
        
        self._save_tasks()
        return True
    
    def update_task_progress(self, task_id: str, progress: int) -> bool:
        """更新任务进度"""
        if task_id not in self.tasks:
            return False
        
        self.tasks[task_id]["progress"] = progress
        self.tasks[task_id]["updated_at"] = datetime.now().isoformat()
        self._save_tasks()
        return True
    
    def save_task_result(self, task_id: str, result: Dict[str, Any]) -> bool:
        """保存任务结果"""
        if task_id not in self.tasks:
            return False
        
        self.tasks[task_id]["result"] = result
        self.tasks[task_id]["status"] = TaskStatus.COMPLETED.value
        self.tasks[task_id]["completed_at"] = datetime.now().isoformat()
        self.tasks[task_id]["updated_at"] = datetime.now().isoformat()
        self.tasks[task_id]["progress"] = 100
        self._save_tasks()
        return True
    
    def delete_task(self, task_id: str) -> bool:
        """删除任务"""
        if task_id not in self.tasks:
            return False
        
        del self.tasks[task_id]
        self._save_tasks()
        return True
    
    def get_tasks_by_status(self, status: TaskStatus) -> List[Dict[str, Any]]:
        """按状态获取任务"""
        return [
            task for task in self.tasks.values() 
            if task.get("status") == status.value
        ]


# 全局存储实例
storage = BenchmarkStorage()
