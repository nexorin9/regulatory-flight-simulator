# 配置说明

## 环境变量说明

| 变量名 | 说明 | 默认值 | 示例 |
|--------|------|--------|------|
| LLM_API_URL | LLM API 地址 | https://api.openai.com/v1/chat/completions | https://api.cloudflare.com/src/v1/chat/completions |
| LLM_API_KEY | API 密钥 | your_api_key_here | sk-1234567890abcdef |
| LLM_MODEL | 模型名称 | gpt-4 | @cf/meta/llama-3-8b-instruct |
| LLM_TIMEOUT | 请求超时（秒） | 30 | 60 |
| LLM_MAX_RETRIES | 最大重试次数 | 3 | 5 |
| APP_HOST | 应用主机 | 0.0.0.0 | 127.0.0.1 |
| APP_PORT | 应用端口 | 8000 | 8080 |
| DEBUG | 调试模式 | false | true |
| LOG_LEVEL | 日志级别 | INFO | DEBUG |

## 支持的 LLM 提供商

### OpenAI

```env
LLM_API_URL=https://api.openai.com/v1/chat/completions
LLM_API_KEY=sk-your_openai_api_key
LLM_MODEL=gpt-4
```

### Cloudflare Workers AI

```env
LLM_API_URL=https://api.cloudflare.com/src/v1/chat/completions
LLM_API_KEY=your_cloudflare_api_key
LLM_MODEL=@cf/meta/llama-3-8b-instruct
```

### 本地模型（通过 Ollama）

```env
LLM_API_URL=http://localhost:11434/v1/chat/completions
LLM_API_KEY=dummy
LLM_MODEL=llama3
```

### 阿里云通义千问

```env
LLM_API_URL=https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions
LLM_API_KEY=your_dashscope_api_key
LLM_MODEL=qwen-plus
```

## 配置文件

项目使用 `.env` 文件存储配置。"`/.env`" 文件已添加到 `.gitignore`，不会被提交到版本控制系统。

## 打印机

项目默认使用本地打印或控制台输出。如需配置打印机，请在代码中修改相关设置。
