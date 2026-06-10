from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from pydantic import BaseModel, Field, validator

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _load_huggingface_token() -> Optional[str]:
    token = (
        os.getenv("HUGGINGFACEHUB_API_TOKEN")
        or os.getenv("HF_TOKEN")
        or os.getenv("HUGGINGFACE_API_TOKEN")
    )
    if token:
        token = token.strip()
        if token.startswith("hf_"):
            return token
    return None


class Settings(BaseModel):
    model_name: str = Field("meta-llama/Meta-Llama-3-8B-Instruct")
    embedding_model: str = Field("sentence-transformers/all-MiniLM-L6-v2")
    huggingface_token: Optional[str] = Field(default_factory=_load_huggingface_token)
    device: str = Field(default_factory=lambda: os.getenv("DEVICE", "cuda"))
    api_url: str = Field(default_factory=lambda: os.getenv("NEXT_PUBLIC_API_URL", "http://localhost:8000"))
    max_new_tokens: int = Field(default_factory=lambda: int(os.getenv("MAX_NEW_TOKENS", "1024")))
    pdf_upload_max_mb: int = Field(default_factory=lambda: int(os.getenv("PDF_UPLOAD_MAX_MB", "25")))
    groq_api_key: Optional[str] = Field(default_factory=lambda: os.getenv("GROQ_API_KEY"))
    groq_model: Optional[str] = Field(default_factory=lambda: os.getenv("GROQ_MODEL"))
    use_bf16: bool = Field(default_factory=lambda: os.getenv("USE_BF16", "False").lower() in {"1", "true", "yes"})
    enable_gpu_monitoring: bool = Field(default_factory=lambda: os.getenv("ENABLE_GPU_MONITORING", "True").lower() in {"1", "true", "yes"})

    @validator("device", pre=True)
    def normalize_device(cls, v: str) -> str:
        if not v:
            return "cuda"
        if v.lower() in {"cuda", "gpu"}:
            return "cuda"
        return "cpu"

    @validator("api_url")
    def validate_api_url(cls, v: str) -> str:
        if not v.startswith("http"):
            raise ValueError("NEXT_PUBLIC_API_URL must be a valid URL")
        return v.rstrip("/")

    @validator("pdf_upload_max_mb")
    def validate_upload_limit(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("PDF_UPLOAD_MAX_MB must be a positive integer")
        return v
