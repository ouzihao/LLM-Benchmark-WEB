"""
系统信息 API 路由
"""
import psutil
import platform
from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/api/system", tags=["system"])


class SystemInfo(BaseModel):
    """系统信息模型"""
    platform: str
    platform_release: str
    platform_version: str
    architecture: str
    processor: str
    cpu_count: int
    cpu_percent: float
    memory_total: int
    memory_available: int
    memory_percent: float
    python_version: str


@router.get("/info", response_model=SystemInfo)
async def get_system_info():
    """
    获取系统资源使用情况
    """
    memory = psutil.virtual_memory()
    
    return SystemInfo(
        platform=platform.system(),
        platform_release=platform.release(),
        platform_version=platform.version(),
        architecture=platform.machine(),
        processor=platform.processor(),
        cpu_count=psutil.cpu_count(),
        cpu_percent=psutil.cpu_percent(interval=1),
        memory_total=memory.total,
        memory_available=memory.available,
        memory_percent=memory.percent,
        python_version=platform.python_version()
    )


@router.get("/health")
async def health_check():
    """
    健康检查
    """
    return {"status": "healthy"}

