"""
对话记忆管理模块
管理会话历史和上下文
"""
from typing import Dict, List
from datetime import datetime
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage


class ConversationMemory:
    """对话记忆管理类"""
    
    def __init__(self, max_messages: int = 20):
        """
        初始化对话记忆
        
        Args:
            max_messages: 每个会话保留的最大消息数
        """
        self.max_messages = max_messages
        self.sessions: Dict[str, List[BaseMessage]] = {}
        self.session_metadata: Dict[str, dict] = {}
    
    def create_session(self, session_id: str) -> None:
        """
        创建新会话
        
        Args:
            session_id: 会话ID
        """
        if session_id not in self.sessions:
            self.sessions[session_id] = []
            self.session_metadata[session_id] = {
                "created_at": datetime.now().isoformat(),
                "last_active": datetime.now().isoformat()
            }
    
    def add_message(self, session_id: str, message: BaseMessage) -> None:
        """
        添加消息到会话
        
        Args:
            session_id: 会话ID
            message: 消息对象
        """
        if session_id not in self.sessions:
            self.create_session(session_id)
        
        self.sessions[session_id].append(message)
        self.session_metadata[session_id]["last_active"] = datetime.now().isoformat()
        
        # 保持消息数量在限制内
        if len(self.sessions[session_id]) > self.max_messages:
            # 保留系统消息（如果有的话）和最近的消息
            self.sessions[session_id] = self.sessions[session_id][-self.max_messages:]
    
    def add_user_message(self, session_id: str, content: str) -> None:
        """
        添加用户消息
        
        Args:
            session_id: 会话ID
            content: 消息内容
        """
        self.add_message(session_id, HumanMessage(content=content))
    
    def add_ai_message(self, session_id: str, content: str) -> None:
        """
        添加AI消息
        
        Args:
            session_id: 会话ID
            content: 消息内容
        """
        self.add_message(session_id, AIMessage(content=content))
    
    def get_messages(self, session_id: str) -> List[BaseMessage]:
        """
        获取会话的所有消息
        
        Args:
            session_id: 会话ID
            
        Returns:
            消息列表
        """
        if session_id not in self.sessions:
            self.create_session(session_id)
        return self.sessions[session_id]
    
    def get_recent_messages(self, session_id: str, n: int = 10) -> List[BaseMessage]:
        """
        获取最近的n条消息
        
        Args:
            session_id: 会话ID
            n: 消息数量
            
        Returns:
            最近的消息列表
        """
        messages = self.get_messages(session_id)
        return messages[-n:] if len(messages) > n else messages
    
    def clear_session(self, session_id: str) -> None:
        """
        清空会话
        
        Args:
            session_id: 会话ID
        """
        if session_id in self.sessions:
            self.sessions[session_id] = []
            self.session_metadata[session_id]["last_active"] = datetime.now().isoformat()
    
    def delete_session(self, session_id: str) -> None:
        """
        删除会话
        
        Args:
            session_id: 会话ID
        """
        if session_id in self.sessions:
            del self.sessions[session_id]
        if session_id in self.session_metadata:
            del self.session_metadata[session_id]
    
    def get_all_sessions(self) -> List[str]:
        """
        获取所有会话ID
        
        Returns:
            会话ID列表
        """
        return list(self.sessions.keys())
    
    def get_session_info(self, session_id: str) -> dict:
        """
        获取会话信息
        
        Args:
            session_id: 会话ID
            
        Returns:
            会话信息字典
        """
        if session_id not in self.sessions:
            return {}
        
        return {
            "session_id": session_id,
            "message_count": len(self.sessions[session_id]),
            "metadata": self.session_metadata.get(session_id, {})
        }


# 全局记忆实例
conversation_memory = ConversationMemory()
