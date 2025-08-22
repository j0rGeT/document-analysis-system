# 🔧 安装指南 / Installation Guide

详细的安装和配置指南 / Detailed installation and configuration guide

## 📋 系统要求 / System Requirements

### 最低要求 / Minimum Requirements
- **操作系统 / OS:** Windows 10+, macOS 10.14+, Ubuntu 18.04+
- **Python:** 3.8+
- **内存 / RAM:** 4GB+
- **磁盘空间 / Disk Space:** 2GB+
- **网络 / Network:** 互联网连接（用于模型下载）/ Internet connection (for model downloads)

### 推荐配置 / Recommended Configuration
- **Python:** 3.9 或 3.10 / or 3.10
- **内存 / RAM:** 8GB+
- **磁盘空间 / Disk Space:** 5GB+
- **GPU:** NVIDIA GPU（可选，用于加速）/ Optional, for acceleration

## 🚀 快速安装 / Quick Installation

### 1. 准备环境 / Prepare Environment

**Windows:**
```cmd
# 检查 Python 版本 / Check Python version
python --version

# 如果没有 Python，请从 python.org 下载
# If no Python, download from python.org
```

**macOS:**
```bash
# 使用 Homebrew 安装 Python / Install Python with Homebrew
brew install python@3.9

# 或使用系统自带的 Python / Or use system Python
python3 --version
```

**Ubuntu/Debian:**
```bash
# 更新包列表 / Update package list
sudo apt update

# 安装 Python 和 pip / Install Python and pip
sudo apt install python3 python3-pip python3-venv

# 检查版本 / Check version
python3 --version
```

### 2. 克隆项目 / Clone Project

```bash
# 如果使用 Git / If using Git
git clone <repository-url>
cd document-analysis-system

# 或者下载 ZIP 并解压 / Or download ZIP and extract
```

### 3. 创建虚拟环境 / Create Virtual Environment

**Windows:**
```cmd
# 创建虚拟环境 / Create virtual environment
python -m venv venv

# 激活虚拟环境 / Activate virtual environment
venv\\Scripts\\activate

# 确认激活 / Confirm activation
where python
```

**macOS/Linux:**
```bash
# 创建虚拟环境 / Create virtual environment
python3 -m venv venv

# 激活虚拟环境 / Activate virtual environment
source venv/bin/activate

# 确认激活 / Confirm activation
which python
```

### 4. 安装依赖 / Install Dependencies

```bash
# 升级 pip / Upgrade pip
pip install --upgrade pip

# 安装项目依赖 / Install project dependencies
pip install -r requirements.txt

# 验证安装 / Verify installation
pip list
```

### 5. 下载语言模型 / Download Language Models

```bash
# 下载 spaCy 英文模型 / Download spaCy English model
python -m spacy download en_core_web_sm

# 验证模型安装 / Verify model installation
python -c \"import spacy; nlp = spacy.load('en_core_web_sm'); print('spaCy model loaded successfully')\"
```

### 6. 配置环境变量 / Configure Environment Variables

```bash
# 复制示例配置文件 / Copy example configuration
cp .env.example .env

# 编辑配置文件 / Edit configuration file
# Windows: notepad .env
# macOS: open -e .env
# Linux: nano .env
```

**.env 文件配置 / .env File Configuration:**
```bash
# OpenAI API 密钥（可选）/ OpenAI API Key (optional)
OPENAI_API_KEY=your_openai_api_key_here

# 数据库路径 / Database paths
CHROMA_DB_PATH=./data/chroma_db
UPLOAD_DIR=./data/uploads
PROCESSED_DIR=./data/processed

# 服务器配置 / Server configuration
HOST=0.0.0.0
PORT=8000
DEBUG=True

# 模型配置 / Model configuration
EMBEDDING_MODEL=all-MiniLM-L6-v2
SUMMARIZATION_MODEL=facebook/bart-large-cnn
MAX_CHUNK_SIZE=1000
CHUNK_OVERLAP=200
```

## 🔧 详细配置 / Detailed Configuration

### API 密钥配置 / API Key Configuration

#### OpenAI API 密钥 / OpenAI API Key
1. 访问 [OpenAI Platform](https://platform.openai.com/)
2. 创建账户并获取 API 密钥 / Create account and get API key
3. 将密钥添加到 `.env` 文件 / Add key to `.env` file

**注意 / Note:** OpenAI API 密钥是可选的，系统可以在没有它的情况下运行大部分功能。
OpenAI API key is optional, the system can run most features without it.

### 数据目录配置 / Data Directory Configuration

系统会自动创建以下目录 / The system will automatically create these directories:
```
data/
├── uploads/          # 上传的原始文件 / Uploaded raw files
├── processed/        # 处理后的文本文件 / Processed text files
└── chroma_db/        # 向量数据库文件 / Vector database files
```

### 模型配置 / Model Configuration

#### 嵌入模型 / Embedding Models
- `all-MiniLM-L6-v2` (默认 / default) - 快速，较小 / Fast, smaller
- `all-mpnet-base-v2` - 更准确，较大 / More accurate, larger
- `all-distilroberta-v1` - 平衡性能 / Balanced performance

#### 摘要模型 / Summarization Models
- `facebook/bart-large-cnn` (默认 / default)
- `t5-small` - 更快，资源占用少 / Faster, less resource usage
- `google/pegasus-xsum` - 适合新闻摘要 / Good for news summarization

## 🧪 验证安装 / Verify Installation

### 1. 运行测试 / Run Tests

```bash
# 检查依赖 / Check dependencies
python run.py --check-deps

# 设置环境 / Setup environment
python run.py --setup

# 运行基本测试 / Run basic tests
python -c \"
from src.config import get_settings
from src.document_processor import DocumentProcessor
from src.knowledge_base import KnowledgeBase
print('✅ All components loaded successfully')
\"
```

### 2. 启动应用 / Start Application

**Web 界面 / Web Interface:**
```bash
# 使用启动脚本 / Using startup script
python run.py --mode web

# 或直接使用 Streamlit / Or directly with Streamlit
streamlit run app.py
```

**API 服务器 / API Server:**
```bash
# 使用启动脚本 / Using startup script
python run.py --mode api

# 或直接运行 / Or run directly
python api.py
```

### 3. 访问应用 / Access Application

- **Web 界面 / Web Interface:** http://localhost:8501
- **API 文档 / API Documentation:** http://localhost:8000/docs
- **API 健康检查 / API Health Check:** http://localhost:8000/health

## 🔍 故障排除 / Troubleshooting

### 常见错误 / Common Errors

#### 1. Python 版本错误 / Python Version Error
```
ERROR: Python 3.7 is not supported
```
**解决方案 / Solution:** 升级到 Python 3.8+ / Upgrade to Python 3.8+

#### 2. 依赖安装失败 / Dependency Installation Failed
```
ERROR: Failed building wheel for [package]
```
**解决方案 / Solutions:**
```bash
# 升级 pip 和 setuptools / Upgrade pip and setuptools
pip install --upgrade pip setuptools wheel

# 清除缓存 / Clear cache
pip cache purge

# 重新安装 / Reinstall
pip install -r requirements.txt --no-cache-dir
```

#### 3. spaCy 模型未找到 / spaCy Model Not Found
```
OSError: [E050] Can't find model 'en_core_web_sm'
```
**解决方案 / Solution:**
```bash
python -m spacy download en_core_web_sm --user
```

#### 4. 内存不足 / Out of Memory
```
RuntimeError: CUDA out of memory
```
**解决方案 / Solutions:**
- 减少 `MAX_CHUNK_SIZE` / Reduce `MAX_CHUNK_SIZE`
- 使用更小的模型 / Use smaller models
- 增加系统内存 / Increase system memory

#### 5. 端口被占用 / Port Already in Use
```
OSError: [Errno 48] Address already in use
```
**解决方案 / Solution:**
```bash
# 查找占用端口的进程 / Find process using port
lsof -i :8501  # for Streamlit
lsof -i :8000  # for FastAPI

# 终止进程 / Kill process
kill -9 <PID>

# 或使用不同端口 / Or use different port
streamlit run app.py --server.port 8502
```

### 性能优化 / Performance Optimization

#### 内存优化 / Memory Optimization
```bash
# 在 .env 中设置较小的块大小 / Set smaller chunk size in .env
MAX_CHUNK_SIZE=500
CHUNK_OVERLAP=100
```

#### 速度优化 / Speed Optimization
```bash
# 使用更小的嵌入模型 / Use smaller embedding model
EMBEDDING_MODEL=all-MiniLM-L6-v2

# 使用更快的摘要模型 / Use faster summarization model
SUMMARIZATION_MODEL=t5-small
```

### 日志和调试 / Logging and Debugging

#### 启用详细日志 / Enable Verbose Logging
```bash
# 设置日志级别 / Set log level
export LOG_LEVEL=DEBUG

# 或在 .env 文件中 / Or in .env file
LOG_LEVEL=DEBUG
```

#### 查看日志文件 / View Log Files
```bash
# 应用日志通常在控制台输出 / App logs are usually in console output
# 可以重定向到文件 / Can redirect to file
python app.py > app.log 2>&1
```

## 🎯 下一步 / Next Steps

1. **阅读用户指南** / Read user guide: [README.md](README.md)
2. **上传测试文档** / Upload test documents
3. **探索分析功能** / Explore analysis features
4. **查看 API 文档** / Check API documentation
5. **自定义配置** / Customize configuration

## 📞 获取帮助 / Get Help

- **GitHub Issues:** 报告 bug 和功能请求 / Report bugs and feature requests
- **文档 / Documentation:** 查看项目文档 / Check project documentation
- **社区 / Community:** 加入讨论 / Join discussions

---

**安装完成！🎉 / Installation Complete! 🎉**

现在您可以开始使用文档分析系统了！
Now you can start using the Document Analysis System!