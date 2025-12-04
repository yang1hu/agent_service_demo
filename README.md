# 智能客服系统

基于 LangChain 和 Google Gemini 构建的现代化智能客服系统，支持知识库检索、多轮对话、工具调用等高级功能。

## ✨ 功能特性

- 🤖 **智能对话**：基于 Google Gemini 的强大语言理解能力
- 📚 **知识库检索**：RAG 技术实现精准的知识检索
- 🛠️ **工具调用**：支持订单查询、FAQ 检索等自定义工具
- 💬 **多轮对话**：完整的对话历史管理和上下文保持
- 🎨 **现代化界面**：精美的深色主题 + 玻璃态设计
- 🚀 **高性能**：异步处理，支持流式响应
- 🔌 **RESTful API**：完整的 API 接口，易于集成

## 🏗️ 技术栈

- **后端框架**：FastAPI
- **AI 框架**：LangChain + LangGraph
- **大语言模型**：Google Gemini
- **向量数据库**：Chroma
- **前端**：HTML + CSS + JavaScript（原生）

## 📦 安装步骤

### 1. 克隆项目

```bash
git clone <repository-url>
cd agent_service
```

### 2. 创建虚拟环境（推荐）

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 配置环境变量

复制 `.env.example` 为 `.env`：

```bash
copy .env.example .env  # Windows
cp .env.example .env    # Linux/Mac
```

编辑 `.env` 文件，填入您的 Google AI API 密钥：

```env
GOOGLE_API_KEY=your_google_api_key_here
```

> 💡 **获取 API 密钥**：访问 [Google AI Studio](https://aistudio.google.com/apikey) 免费获取

### 5. 准备知识库（可选）

将您的知识文档（.txt 格式）放入 `data/knowledge/` 目录。系统启动时会自动加载。

## 🚀 启动应用

```bash
python main.py
```

应用将在 `http://localhost:8000` 启动。

## 📖 使用指南

### Web 界面

1. 打开浏览器访问 `http://localhost:8000`
2. 在输入框中输入您的问题
3. 点击发送或按 Enter 键
4. 使用快速提问按钮快速开始对话

### API 接口

#### 1. 发送消息

```bash
POST /api/chat
Content-Type: application/json

{
  "message": "产品有哪些特点？",
  "session_id": "session_123",
  "stream": false
}
```

#### 2. 获取会话历史

```bash
GET /api/sessions/{session_id}/history
```

#### 3. 清空会话

```bash
DELETE /api/sessions/{session_id}
```

#### 4. 添加知识

```bash
POST /api/knowledge/add
Content-Type: application/json

{
  "text": "这是一条新的知识...",
  "metadata": {"source": "manual"}
}
```

#### 5. 搜索知识库

```bash
POST /api/knowledge/search
Content-Type: application/json

{
  "query": "产品特点",
  "k": 4
}
```

## 🎯 项目结构

```
agent_service/
├── src/
│   ├── config.py           # 配置管理
│   ├── knowledge_base.py   # 知识库管理
│   ├── agent.py            # 智能客服 Agent
│   ├── tools.py            # 工具集合
│   ├── memory.py           # 对话记忆管理
│   └── api/
│       ├── main.py         # FastAPI 应用
│       └── models.py       # 数据模型
├── static/
│   ├── index.html          # 前端页面
│   ├── css/
│   │   └── style.css       # 样式文件
│   └── js/
│       └── app.js          # 前端逻辑
├── data/
│   ├── knowledge/          # 知识库文档
│   └── chroma_db/          # 向量数据库（自动生成）
├── main.py                 # 应用入口
├── requirements.txt        # 依赖列表
├── .env.example            # 环境变量模板
└── README.md               # 项目说明
```

## ⚙️ 配置说明

在 `.env` 文件中可以配置以下参数：

```env
# Google AI API Key（必需）
GOOGLE_API_KEY=your_api_key

# 应用配置
APP_HOST=0.0.0.0
APP_PORT=8000
APP_DEBUG=true

# 知识库配置
CHROMA_PERSIST_DIR=./data/chroma_db
KNOWLEDGE_BASE_DIR=./data/knowledge

# 模型配置
GEMINI_MODEL=gemini-2.0-flash-exp
TEMPERATURE=0.7
MAX_TOKENS=2048

# LangSmith（可选，用于调试）
LANGSMITH_API_KEY=your_langsmith_key
LANGSMITH_TRACING=false
LANGSMITH_PROJECT=customer-service-agent
```

## 🔧 自定义开发

### 添加新工具

在 `src/tools.py` 中添加新的工具函数：

```python
@tool
def your_custom_tool(param: Annotated[str, "参数描述"]) -> str:
    """工具描述"""
    # 实现您的逻辑
    return "结果"

# 添加到工具列表
ALL_TOOLS = [
    search_knowledge_base,
    get_order_status,
    get_faq,
    your_custom_tool  # 新工具
]
```

### 修改系统提示词

编辑 `src/agent.py` 中的 `SYSTEM_PROMPT` 变量来自定义 Agent 的行为。

### 更换 LLM 模型

修改 `.env` 文件中的 `GEMINI_MODEL` 参数：

```env
# 可选模型
GEMINI_MODEL=gemini-2.0-flash-exp      # 最新实验版本
GEMINI_MODEL=gemini-1.5-pro            # Pro 版本
GEMINI_MODEL=gemini-1.5-flash          # Flash 版本
```

## 🐛 常见问题

### Q: 启动时提示找不到 API 密钥？

A: 请确保已创建 `.env` 文件并正确配置了 `GOOGLE_API_KEY`。

### Q: 知识库检索不准确？

A: 尝试以下方法：
- 增加知识文档的数量和质量
- 调整 `knowledge_base.py` 中的 `chunk_size` 参数
- 使用更具体的问题描述

### Q: 如何部署到生产环境？

A: 
1. 将 `APP_DEBUG` 设置为 `false`
2. 使用 Gunicorn 或 Uvicorn 部署
3. 配置反向代理（Nginx）
4. 使用持久化的向量数据库

## 📝 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📧 联系方式

如有问题，请通过以下方式联系：
- Email: support@example.com
- GitHub Issues: [项目地址]

---

**享受智能客服带来的便利！** 🎉
