"""
智能客服 Agent 核心模块
基于 LangGraph 实现的客服代理
"""
from typing import List, Optional
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver

from src.config import settings
from src.tools import ALL_TOOLS
from src.memory import conversation_memory


class CustomerServiceAgent:
    """智能客服 Agent"""
    
    # 系统提示词
    SYSTEM_PROMPT = """你是一个专业、友好的智能客服助手。你的职责是帮助用户解决问题，提供准确的信息和优质的服务。

工作原则：
1. 始终保持礼貌、专业和友好的态度
2. 认真倾听用户的问题，理解用户的真实需求
3. 优先使用工具搜索知识库来获取准确信息
4. 如果不确定答案，诚实告知用户，不要编造信息
5. 对于订单、物流等具体信息，使用相应的工具查询
6. 回答要简洁明了，避免过于冗长
7. 如果用户情绪激动，要耐心安抚

可用工具：
- search_knowledge_base: 搜索知识库获取产品信息、使用方法等
- get_order_status: 查询订单状态和物流信息
- get_faq: 获取常见问题解答

记住：你的目标是让用户满意，解决用户的问题！
"""
    
    def __init__(self):
        """初始化客服 Agent"""
        # 初始化 Gemini 模型
        self.llm = ChatGoogleGenerativeAI(
            model=settings.gemini_model,
            google_api_key=settings.google_api_key,
            temperature=settings.temperature,
            max_output_tokens=settings.max_tokens,
        )
        
        # 创建 checkpointer 用于状态持久化
        self.checkpointer = MemorySaver()
        
        # 创建 Agent
        self.agent = create_react_agent(
            model=self.llm,
            tools=ALL_TOOLS,
            checkpointer=self.checkpointer,
            state_modifier=self.SYSTEM_PROMPT
        )
    
    def chat(
        self,
        message: str,
        session_id: str = "default",
        stream: bool = False
    ):
        """
        与 Agent 对话
        
        Args:
            message: 用户消息
            session_id: 会话ID
            stream: 是否流式返回
            
        Returns:
            Agent 的响应
        """
        # 获取会话历史
        history = conversation_memory.get_messages(session_id)
        
        # 添加用户消息到历史
        conversation_memory.add_user_message(session_id, message)
        
        # 构建消息列表
        messages = history + [HumanMessage(content=message)]
        
        # 配置
        config = {
            "configurable": {
                "thread_id": session_id
            }
        }
        
        if stream:
            # 流式响应
            return self._stream_chat(messages, config, session_id)
        else:
            # 非流式响应
            return self._sync_chat(messages, config, session_id)
    
    def _sync_chat(self, messages: List[BaseMessage], config: dict, session_id: str):
        """同步对话"""
        result = self.agent.invoke(
            {"messages": messages},
            config=config
        )
        
        # 获取最后一条 AI 消息
        ai_messages = [msg for msg in result["messages"] if msg.type == "ai"]
        if ai_messages:
            response = ai_messages[-1].content
            # 保存 AI 响应到历史
            conversation_memory.add_ai_message(session_id, response)
            return response
        
        return "抱歉，我现在无法回答您的问题。"
    
    async def _stream_chat(self, messages: List[BaseMessage], config: dict, session_id: str):
        """流式对话"""
        full_response = ""
        
        async for event in self.agent.astream_events(
            {"messages": messages},
            config=config,
            version="v2"
        ):
            kind = event["event"]
            
            # 处理 LLM 流式输出
            if kind == "on_chat_model_stream":
                content = event["data"]["chunk"].content
                if content:
                    full_response += content
                    yield content
            
            # 处理工具调用
            elif kind == "on_tool_start":
                tool_name = event["name"]
                yield f"\n[正在使用工具: {tool_name}]\n"
            
            elif kind == "on_tool_end":
                yield "\n"
        
        # 保存完整响应到历史
        if full_response:
            conversation_memory.add_ai_message(session_id, full_response)
    
    def clear_session(self, session_id: str) -> None:
        """
        清空会话历史
        
        Args:
            session_id: 会话ID
        """
        conversation_memory.clear_session(session_id)
    
    def get_session_history(self, session_id: str) -> List[dict]:
        """
        获取会话历史
        
        Args:
            session_id: 会话ID
            
        Returns:
            消息历史列表
        """
        messages = conversation_memory.get_messages(session_id)
        return [
            {
                "role": "user" if msg.type == "human" else "assistant",
                "content": msg.content
            }
            for msg in messages
        ]


# 全局 Agent 实例
_agent_instance = None


def get_agent() -> CustomerServiceAgent:
    """获取 Agent 实例（单例模式）"""
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = CustomerServiceAgent()
    return _agent_instance
