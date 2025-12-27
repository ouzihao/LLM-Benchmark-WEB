from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import benchmarks

app = FastAPI(
    title="LLM Benchmark Platform",
    description="Backend API for LLM Benchmark Tool",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(benchmarks.router, prefix="/api/benchmarks", tags=["benchmarks"])

@app.get("/")
async def root():
    return {"message": "Welcome to LLM Benchmark Platform API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
