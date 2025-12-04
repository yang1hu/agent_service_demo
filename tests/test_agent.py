"""
测试 Agent 模块
"""
import pytest
from unittest.mock import MagicMock, patch
from src.agent import CustomerServiceAgent

@pytest.fixture
def mock_settings():
    with patch("src.agent.settings") as mock:
        mock.gemini_model = "gemini-2.0-flash-exp"
        mock.google_api_key = "test_key"
        mock.temperature = 0.7
        mock.max_tokens = 2048
        yield mock

@pytest.fixture
def agent(mock_settings):
    with patch("src.agent.ChatGoogleGenerativeAI") as mock_llm:
        with patch("src.agent.create_react_agent") as mock_create_agent:
            with patch("src.agent.MemorySaver"):
                agent_instance = CustomerServiceAgent()
                agent_instance.agent = mock_create_agent.return_value
                return agent_instance

def test_chat_sync(agent):
    """测试同步对话"""
    # 模拟 agent.invoke 返回
    mock_response = {
        "messages": [
            MagicMock(type="human", content="hello"),
            MagicMock(type="ai", content="world")
        ]
    }
    agent.agent.invoke.return_value = mock_response
    
    response = agent.chat("hello", session_id="test_session")
    assert response == "world"
    agent.agent.invoke.assert_called_once()

def test_clear_session(agent):
    """测试清空会话"""
    with patch("src.agent.conversation_memory") as mock_memory:
        agent.clear_session("test_session")
        mock_memory.clear_session.assert_called_once_with("test_session")
