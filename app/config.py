from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    groq_api_key: str
    groq_model: str = "openai/gpt-oss-120b"
    groq_vision_model: str = "qwen/qwen3.8-27b"
    groq_base_url: str = "https://api.groq.com/openai/v1"

    confidence_threshold: float = 70.0

    embedding_model: str = "all-MiniLM-L6-v2"
    kb_dir: str = "data/knowledge_base"
    interactions_kb_dir: str = "data/interactions"
    rag_top_k: int = 3
    rag_top_k_by_specialty: dict[str, int] = Field(
        default_factory=lambda: {
            "cardiology": 4,
            "radiology": 4,
            "pathology": 4,
            "neurology": 4,
            "general": 3,
            "diagnosis": 5,
            "treatment": 5,
        }
    )

    database_url: str = "sqlite:///./medical_cases.db"
    redis_url: str = "redis://localhost:6379/0"

    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:5173", "http://127.0.0.1:5173"]
    )

    critical_symptoms: list[str] = Field(
        default_factory=lambda: [
            "chest pain",
            "shortness of breath",
            "slurred speech",
            "facial droop",
            "seizure",
            "hemoptysis",
        ]
    )

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
