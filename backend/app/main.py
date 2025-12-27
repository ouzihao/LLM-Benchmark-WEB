"""
LLM Benchmark Platform - FastAPI 后端入口
"""
import sys
import os

# 添加父目录到 path，支持直接运行
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# 根据运行方式选择导入
try:
    from .api import benchmarks, system
except ImportError:
    from app.api import benchmarks, system

app = FastAPI(
    title="LLM Benchmark Platform",
    description="Backend API for LLM Benchmark Tool - LLM 压测工具平台化后端",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(benchmarks.router)
app.include_router(system.router)


@app.get("/")
async def root():
    """API 根路径"""
    return {
        "message": "Welcome to LLM Benchmark Platform API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/system/health"
    }


@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {"status": "healthy"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8010)
