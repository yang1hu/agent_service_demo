"""
API 数据模型定义
"""
from typing import Optional, List
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """聊天请求模型"""
    message: str = Field(..., description="用户消息")
    session_id: str = Field(default="default", description="会话ID")
    stream: bool = Field(default=False, description="是否流式返回")


class ChatResponse(BaseModel):
    """聊天响应模型"""
    response: str = Field(..., description="AI 响应")
    session_id: str = Field(..., description="会话ID")


class MessageHistory(BaseModel):
    """消息历史模型"""
    role: str = Field(..., description="角色：user 或 assistant")
    content: str = Field(..., description="消息内容")


class SessionInfo(BaseModel):
    """会话信息模型"""
    session_id: str = Field(..., description="会话ID")
    message_count: int = Field(..., description="消息数量")
    created_at: Optional[str] = Field(None, description="创建时间")
    last_active: Optional[str] = Field(None, description="最后活跃时间")


class KnowledgeAddRequest(BaseModel):
    """添加知识请求模型"""
    text: str = Field(..., description="知识文本内容")
    metadata: Optional[dict] = Field(default=None, description="元数据")


class KnowledgeSearchRequest(BaseModel):
    """知识搜索请求模型"""
    query: str = Field(..., description="搜索查询")
    k: int = Field(default=4, description="返回结果数量")


class KnowledgeSearchResult(BaseModel):
    """知识搜索结果模型"""
    content: str = Field(..., description="文档内容")
    metadata: dict = Field(default_factory=dict, description="文档元数据")
    score: Optional[float] = Field(None, description="相似度分数")


class StatusResponse(BaseModel):
    """状态响应模型"""
    status: str = Field(..., description="状态")
    message: str = Field(..., description="消息")
