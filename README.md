# Regulators Flight Simulator（监管飞行检查模拟器）

用 LLM 模拟卫健委飞行检查官，生成 100 个可能质疑的问题，输入医院数据后输出模拟检查对话，帮医院主动发现监管风险。

## 项目简介

**Regulators Flight Simulator** 是一个智能监管风险检测工具，利用大语言模型模拟卫健委飞行检查官的思维方式，对医院提交的数据进行深度审查。

### 核心功能

- **智能问题生成**：自动生成 100+ 个可能被质疑的问题，覆盖药品管理、病历质控、医保结算、人员资质等维度
- **深度追问链**：基于回答生成连贯的追问，像真实检查官一样层层深入
- **风险评分系统**：自动计算每个问题的风险等级，优先暴露高风险项
- **多格式输出**：支持 Markdown/JSON/HTML/PDF/Word 格式的检查报告
- **批处理能力**：支持批量处理多个医院数据，生成对比报告

### 技术特点

- **FastAPI 后端**：提供 RESTful API 服务
- **异步 LLM 调用**：支持多种 LLM 提供商（OpenAI、Cloudflare Workers AI、本地模型）
- **CLI + Web 界面**：支持命令行和 Web 两种交互方式
- **对话 Session 管理**：支持保存和恢复检查会话
- **性能优化**：LLM 调用结果缓存机制

## 快速开始

### 安装

```bash
cd regulatory-flight-simulator
pip install -r requirements.txt
```

### 配置环境变量

复制 `.env.example` 创建 `.env` 文件：

```bash
cp .env.example .env
```

编辑 `.env` 填写你的 LLM API 配置：

```env
LLM_API_URL=https://api.openai.com/v1/chat/completions
LLM_API_KEY=your_api_key_here
LLM_MODEL=gpt-4o-mini
```

### 运行

#### 命令行模式

```bash
python start.py check

# 或指定数据文件
python start.py check -f data/hospital_data.json

# 保存报告到文件
python start.py check -f data/hospital_data.json -o reports/report.md
```

#### Web 服务

```bash
python start.py

# 或直接使用 uvicorn
uvicorn src.main:app --reload
```

访问 `http://localhost:8000` 使用 Web 界面。

## 数据格式

支持 Excel 和 JSON 两种数据格式。

### Excel 格式要求

工作表名称 | 说明
----------|----------
基本信息 | 医院名称、级别、床位数等
HIS数据 | 挂号、收费、药房等 HIS 相关数据
质控数据 | 病历质控、医疗质量等指标
医保数据 | 医保结算、DRG/DIP 等数据

### JSON 格式

```json
{
  "basic_info": {...},
  "his_data": {...},
  "qc_data": {...},
  "insurance_data": {...}
}
```

## 项目结构

```
regulatory-flight-simulator/
├── src/                  # Python 源代码
│   ├── __init__.py
│   ├── main.py          # FastAPI 应用入口
│   ├── config.py        # 配置管理
│   ├── models.py        # 数据模型
│   ├── llm_client.py    # LLM 客户端
│   ├── regulatory_kb.py # 监管知识库
│   ├── data_loader.py   # 数据加载
│   ├── question_engine.py # 问题生成引擎
│   ├── cli.py           # CLI 模块
│   ├── routes/          # API 路由
│   │   ├── __init__.py
│   │   └── inspection.py
│   ├── report_generator.py # 报告生成
│   ├── dialogue_manager.py # 对话管理
│   ├── risk_scoring.py  # 风险评分
│   └── logging_config.py # 日志配置
├── templates/            # 模板文件
│   ├── question_templates.yaml
│   └── answer_templates.yaml
├── data/                 # 示例数据
│   ├── README.md
│   ├── test_cases/      # 测试数据
│   │   ├── normal_hospital.json
│   │   └── high_risk_hospital.json
│   └── sample_kb.yaml   # 知识库示例
├── docs/                 # 文档
│   ├── INSTALLATION.md  # 安装指南
│   ├── CONFIGURATION.md # 配置说明
│   ├── USAGE.md         # 使用方法
│   └── API.md           # API 文档
├── tests/                # 单元测试
│   ├── test_models.py
│   └── test_llm_client.py
├── .env.example          # 环境变量模板
├── requirements.txt
├── start.py              # Python 启动脚本
├── start.ps1             # Windows PowerShell 启动脚本
├── start.sh              # Linux/Mac 启动脚本
└── README.md
```

## LLM 提供商配置

### OpenAI

```env
LLM_API_URL=https://api.openai.com/v1/chat/completions
LLM_API_KEY=sk-...
LLM_MODEL=gpt-4o-mini
```

### Cloudflare Workers AI

```env
LLM_API_URL=https://api.cloudflare.com/v1/accounts/{account_id}/ai/run/{model_id}
LLM_API_KEY=your_cloudflare_api_token
LLM_MODEL=@cf/meta/llama-2-7b-chat-fp16
```

### 本地模型（OLLAMA/LM Studio）

```env
LLM_API_URL=http://localhost:11434/v1/chat/completions
LLM_API_KEY=dummy
LLM_MODEL=llama3
```

## 贡献指南

欢迎提交 Issue 和 Pull Request！

## 许可证

MIT License

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
