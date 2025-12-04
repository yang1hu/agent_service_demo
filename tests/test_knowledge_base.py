"""
测试知识库模块
"""
import pytest
from unittest.mock import MagicMock, patch
from src.knowledge_base import KnowledgeBase

@pytest.fixture
def mock_settings():
    with patch("src.knowledge_base.settings") as mock:
        mock.chroma_persist_dir = "./data/test_chroma"
        mock.google_api_key = "test_key"
        yield mock

@pytest.fixture
def knowledge_base(mock_settings):
    with patch("src.knowledge_base.GoogleGenerativeAIEmbeddings") as mock_embeddings:
        with patch("src.knowledge_base.Chroma") as mock_chroma:
            kb = KnowledgeBase()
            kb.vectorstore = mock_chroma.return_value
            return kb

def test_add_text(knowledge_base):
    """测试添加文本"""
    knowledge_base.add_text("测试文本", {"source": "test"})
    knowledge_base.vectorstore.add_documents.assert_called_once()

def test_search(knowledge_base):
    """测试搜索"""
    knowledge_base.search("测试查询")
    knowledge_base.vectorstore.similarity_search.assert_called_once_with("测试查询", k=4)
