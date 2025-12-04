"""
知识库管理模块
实现文档加载、向量化和 RAG 检索功能
"""
from typing import List, Optional
from pathlib import Path
from langchain_community.document_loaders import TextLoader, DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document

from src.config import settings


class KnowledgeBase:
    """知识库管理类"""
    
    def __init__(self):
        """初始化知识库"""
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="models/embedding-001",
            google_api_key=settings.google_api_key
        )
        
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
            separators=["\n\n", "\n", "。", "！", "？", ".", "!", "?", " ", ""]
        )
        
        # 初始化或加载向量数据库
        self.vectorstore = Chroma(
            persist_directory=settings.chroma_persist_dir,
            embedding_function=self.embeddings,
            collection_name="customer_service_kb"
        )
    
    def load_documents_from_directory(self, directory: str = None) -> List[Document]:
        """
        从目录加载文档
        
        Args:
            directory: 文档目录路径，默认使用配置中的路径
            
        Returns:
            文档列表
        """
        if directory is None:
            directory = settings.knowledge_base_dir
        
        dir_path = Path(directory)
        if not dir_path.exists():
            print(f"目录不存在: {directory}")
            return []
        
        # 加载文本文件
        loader = DirectoryLoader(
            directory,
            glob="**/*.txt",
            loader_cls=TextLoader,
            loader_kwargs={"encoding": "utf-8"}
        )
        
        documents = loader.load()
        print(f"从 {directory} 加载了 {len(documents)} 个文档")
        return documents
    
    def add_documents(self, documents: List[Document]) -> None:
        """
        添加文档到知识库
        
        Args:
            documents: 要添加的文档列表
        """
        if not documents:
            print("没有文档需要添加")
            return
        
        # 分割文档
        splits = self.text_splitter.split_documents(documents)
        print(f"文档分割成 {len(splits)} 个块")
        
        # 添加到向量数据库
        self.vectorstore.add_documents(splits)
        print(f"成功添加 {len(splits)} 个文档块到知识库")
    
    def add_text(self, text: str, metadata: Optional[dict] = None) -> None:
        """
        添加文本到知识库
        
        Args:
            text: 要添加的文本
            metadata: 文档元数据
        """
        doc = Document(page_content=text, metadata=metadata or {})
        self.add_documents([doc])
    
    def search(self, query: str, k: int = 4) -> List[Document]:
        """
        搜索知识库
        
        Args:
            query: 搜索查询
            k: 返回的结果数量
            
        Returns:
            相关文档列表
        """
        results = self.vectorstore.similarity_search(query, k=k)
        return results
    
    def search_with_score(self, query: str, k: int = 4) -> List[tuple]:
        """
        搜索知识库并返回相似度分数
        
        Args:
            query: 搜索查询
            k: 返回的结果数量
            
        Returns:
            (文档, 分数) 元组列表
        """
        results = self.vectorstore.similarity_search_with_score(query, k=k)
        return results
    
    def get_retriever(self, k: int = 4):
        """
        获取检索器
        
        Args:
            k: 返回的结果数量
            
        Returns:
            检索器对象
        """
        return self.vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={"k": k}
        )
    
    def clear(self) -> None:
        """清空知识库"""
        # 删除集合
        self.vectorstore.delete_collection()
        # 重新创建
        self.vectorstore = Chroma(
            persist_directory=settings.chroma_persist_dir,
            embedding_function=self.embeddings,
            collection_name="customer_service_kb"
        )
        print("知识库已清空")
    
    def initialize_from_directory(self, directory: str = None) -> None:
        """
        从目录初始化知识库
        
        Args:
            directory: 文档目录路径
        """
        documents = self.load_documents_from_directory(directory)
        if documents:
            self.add_documents(documents)
