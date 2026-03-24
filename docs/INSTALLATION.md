# 安装指南

## 环境要求

- Python 3.8+
- pip 20.0+
- 一台可以访问的 LLM API（如 OpenAI、Cloudflare Workers AI 等）

## 安装步骤

### 1. 克隆或下载项目

```bash
cd regulatory-flight-simulator
```

### 2. 创建虚拟环境（推荐）

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python -m venv venv
source venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 配置环境变量

复制 `.env.example` 创建 `.env` 文件：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填写你的 LLM API 配置：

```env
LLM_API_URL=https://api.openai.com/v1/chat/completions
LLM_API_KEY=your_api_key_here
LLM_MODEL=gpt-4
LLM_TIMEOUT=30
LLM_MAX_RETRIES=3
APP_HOST=0.0.0.0
APP_PORT=8000
DEBUG=false
```

### 5. 运行应用

```bash
# 使用启动脚本
python start.py

# 或直接运行 uvicorn
uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

## Docker 安装（可选）

如果已安装 Docker：

```bash
docker build -t regulatory-flight-simulator .
docker run -p 8000:8000 --env-file .env regulatory-flight-simulator
```
