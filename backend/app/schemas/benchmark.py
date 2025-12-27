from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class BenchmarkConfig(BaseModel):
    llm_url: str = Field(..., description="LLM Server URL")
    api_key: str = Field(default="default", description="API Key")
    model: str = Field(default="deepseek-r1", description="Model Name")
    num_requests: int = Field(..., gt=0, description="Total number of requests")
    concurrency: int = Field(..., gt=0, description="Number of concurrent requests")
    request_timeout: int = Field(default=60, gt=0, description="Request timeout in seconds")
    output_tokens: int = Field(default=50, gt=0, description="Max output tokens")
    use_long_context: bool = Field(default=False, description="Use long context prompt pairs")


class MetricStats(BaseModel):
    average: float
    p50: Optional[float]
    p95: Optional[float]
    p99: Optional[float]


class BenchmarkResult(BaseModel):
    total_requests: int
    successful_requests: int
    concurrency: int
    request_timeout: int
    max_output_tokens: int
    use_long_context: bool
    model: str
    total_time: float
    requests_per_second: float
    total_output_tokens: int
    latency: MetricStats
    tokens_per_second: MetricStats
    time_to_first_token: MetricStats

