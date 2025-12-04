"""
FastAPI 主应用
提供 RESTful API 接口
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import StreamingResponse, FileResponse
from typing import List
import asyncio

from src.config import settings
from src.agent import get_agent
from src.knowledge_base import KnowledgeBase
from src.memory import conversation_memory
from src.api.models import (
    ChatRequest,
    ChatResponse,
    MessageHistory,
    SessionInfo,
    KnowledgeAddRequest,
    KnowledgeSearchRequest,
    KnowledgeSearchResult,
    StatusResponse
)

# 创建 FastAPI 应用
app = FastAPI(
    title="智能客服系统 API",
    description="基于 LangChain 和 Google Gemini 的智能客服系统",
    version="1.0.0"
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态文件
app.mount("/static", StaticFiles(directory="static"), name="static")

# 全局实例
agent = None
knowledge_base = None


@app.on_event("startup")
async def startup_event():
    """应用启动时初始化"""
    global agent, knowledge_base
    
    print("正在初始化智能客服系统...")
    
    # 初始化知识库
    knowledge_base = KnowledgeBase()
    
    # 尝试从目录加载知识
    try:
        knowledge_base.initialize_from_directory()
        print("知识库初始化完成")
    except Exception as e:
        print(f"知识库初始化警告: {e}")
    
    # 初始化 Agent
    agent = get_agent()
    print("Agent 初始化完成")
    
    print(f"智能客服系统已启动！访问 http://{settings.app_host}:{settings.app_port}")


@app.get("/")
async def root():
    """根路径，返回前端页面"""
    return FileResponse("static/index.html")


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    聊天接口
    
    Args:
        request: 聊天请求
        
    Returns:
        聊天响应
    """
    try:
        if request.stream:
            # 流式响应
            async def generate():
                async for chunk in agent.chat(
                    message=request.message,
                    session_id=request.session_id,
                    stream=True
                ):
                    yield chunk
            
            return StreamingResponse(
                generate(),
                media_type="text/event-stream"
            )
        else:
            # 同步响应
            response = agent.chat(
                message=request.message,
                session_id=request.session_id,
                stream=False
            )
            
            return ChatResponse(
                response=response,
                session_id=request.session_id
            )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"对话失败: {str(e)}")


@app.get("/api/sessions/{session_id}/history", response_model=List[MessageHistory])
async def get_session_history(session_id: str):
    """
    获取会话历史
    
    Args:
        session_id: 会话ID
        
    Returns:
        消息历史列表
    """
    try:
        history = agent.get_session_history(session_id)
        return [MessageHistory(**msg) for msg in history]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取历史失败: {str(e)}")


@app.delete("/api/sessions/{session_id}")
async def clear_session(session_id: str):
    """
    清空会话
    
    Args:
        session_id: 会话ID
        
    Returns:
        状态响应
    """
    try:
        agent.clear_session(session_id)
        return StatusResponse(
            status="success",
            message=f"会话 {session_id} 已清空"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"清空会话失败: {str(e)}")


@app.get("/api/sessions", response_model=List[SessionInfo])
async def list_sessions():
    """
    列出所有会话
    
    Returns:
        会话信息列表
    """
    try:
        session_ids = conversation_memory.get_all_sessions()
        sessions = []
        
        for sid in session_ids:
            info = conversation_memory.get_session_info(sid)
            sessions.append(SessionInfo(
                session_id=info["session_id"],
                message_count=info["message_count"],
                created_at=info["metadata"].get("created_at"),
                last_active=info["metadata"].get("last_active")
            ))
        
        return sessions
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取会话列表失败: {str(e)}")


@app.post("/api/knowledge/add")
async def add_knowledge(request: KnowledgeAddRequest):
    """
    添加知识到知识库
    
    Args:
        request: 添加知识请求
        
    Returns:
        状态响应
    """
    try:
        knowledge_base.add_text(request.text, request.metadata)
        return StatusResponse(
            status="success",
            message="知识已添加到知识库"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"添加知识失败: {str(e)}")


@app.post("/api/knowledge/search", response_model=List[KnowledgeSearchResult])
async def search_knowledge(request: KnowledgeSearchRequest):
    """
    搜索知识库
    
    Args:
        request: 搜索请求
        
    Returns:
        搜索结果列表
    """
    try:
        results = knowledge_base.search_with_score(request.query, request.k)
        
        return [
            KnowledgeSearchResult(
                content=doc.page_content,
                metadata=doc.metadata,
                score=float(score)
            )
            for doc, score in results
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"搜索知识库失败: {str(e)}")


@app.get("/api/health")
async def health_check():
    """健康检查接口"""
    return {
        "status": "healthy",
        "service": "智能客服系统",
        "version": "1.0.0"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.api.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=settings.app_debug
    )
