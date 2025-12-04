"""
配置管理模块
处理环境变量和系统配置
"""
import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """应用配置"""
    
    # Google AI API
    google_api_key: str
    
    # LangSmith (可选)
    langsmith_api_key: str = ""
    langsmith_tracing: bool = False
    langsmith_project: str = "customer-service-agent"
    
    # 应用配置
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    app_debug: bool = True
    
    # 知识库配置
    chroma_persist_dir: str = "./data/chroma_db"
    knowledge_base_dir: str = "./data/knowledge"
    
    # 模型配置
    gemini_model: str = "gemini-2.0-flash-exp"
    temperature: float = 0.7
    max_tokens: int = 2048
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # 确保必要的目录存在
        Path(self.chroma_persist_dir).mkdir(parents=True, exist_ok=True)
        Path(self.knowledge_base_dir).mkdir(parents=True, exist_ok=True)
        
        # 配置 LangSmith
        if self.langsmith_tracing and self.langsmith_api_key:
            os.environ["LANGCHAIN_TRACING_V2"] = "true"
            os.environ["LANGCHAIN_API_KEY"] = self.langsmith_api_key
            os.environ["LANGCHAIN_PROJECT"] = self.langsmith_project


# 全局配置实例
settings = Settings()
