# Regulators Flight Simulator

Use LLM to simulate WHO flight inspectors, generate 100 potentially questionable questions, input hospital data, and output simulated inspection conversations to help hospitals proactively identify regulatory risks.

## Project Introduction

**Regulators Flight Simulator** is an intelligent regulatory risk detection tool that uses large language models to simulate the thinking approach of WHO flight inspectors and conduct in-depth reviews of hospital-submitted data.

### Core Features

- **Intelligent Question Generation**: Automatically generates 100+ questions that may be questioned, covering dimensions such as drug management, medical record quality control, medical insurance settlement, and personnel qualifications
- **Deep Follow-up Chain**: Generate coherent follow-up questions based on answers, similar to real inspectors digging deeper step by step
- **Risk Scoring System**: Automatically calculates the risk level of each question, prioritizing exposure of high-risk items
- **Multi-format Output**: Supports inspection reports in Markdown/JSON/HTML/PDF/Word formats
- **Batch Processing Capability**: Supports batch processing of multiple hospital data and generates comparison reports

### Technical Features

- **FastAPI Backend**: Provides RESTful API service
- **Asynchronous LLM Calls**: Supports multiple LLM providers (OpenAI, Cloudflare Workers AI, local models)
- **CLI + Web Interface**: Supports both command-line and Web interaction methods
- **Conversation Session Management**: Supports saving and restoring inspection sessions
- **Performance Optimization**: LLM call result caching mechanism

## Quick Start

### Installation

```bash
cd regulatory-flight-simulator
pip install -r requirements.txt
```

### Configure Environment Variables

Copy `.env.example` to create `.env` file:

```bash
cp .env.example .env
```

Edit `.env` and fill in your LLM API configuration:

```env
LLM_API_URL=https://api.openai.com/v1/chat/completions
LLM_API_KEY=your_api_key_here
LLM_MODEL=gpt-4o-mini
```

### Run

#### Command Line Mode

```bash
python start.py check

# Or specify data file
python start.py check -f data/hospital_data.json

# Save report to file
python start.py check -f data/hospital_data.json -o reports/report.md
```

#### Web Service

```bash
python start.py

# Or use uvicorn directly
uvicorn src.main:app --reload
```

Visit `http://localhost:8000` to use the Web interface.

## Data Format

Supports two data formats: Excel and JSON.

### Excel Format Requirements

Sheet Name | Description
----------|----------
Basic Information | Hospital name, level, bed count, etc.
HIS Data | HIS-related data such as registration, charging, pharmacy
QC Data | Medical record quality control, medical quality indicators
Insurance Data | Medical insurance settlement, DRG/DIP data

### JSON Format

```json
{
  "basic_info": {...},
  "his_data": {...},
  "qc_data": {...},
  "insurance_data": {...}
}
```

## Project Structure

```
regulatory-flight-simulator/
├── src/                  # Python source code
│   ├── __init__.py
│   ├── main.py          # FastAPI application entry point
│   ├── config.py        # Configuration management
│   ├── models.py        # Data models
│   ├── llm_client.py    # LLM client
│   ├── regulatory_kb.py # Regulatory knowledge base
│   ├── data_loader.py   # Data loader
│   ├── question_engine.py # Question generation engine
│   ├── cli.py           # CLI module
│   ├── routes/          # API routes
│   │   ├── __init__.py
│   │   └── inspection.py
│   ├── report_generator.py # Report generator
│   ├── dialogue_manager.py # Dialogue manager
│   ├── risk_scoring.py  # Risk scoring
│   └── logging_config.py # Logging configuration
├── templates/            # Template files
│   ├── question_templates.yaml
│   └── answer_templates.yaml
├── data/                 # Sample data
│   ├── README.md
│   ├── test_cases/      # Test data
│   │   ├── normal_hospital.json
│   │   └── high_risk_hospital.json
│   └── sample_kb.yaml   # Knowledge base sample
├── docs/                 # Documentation
│   ├── INSTALLATION.md  # Installation guide
│   ├── CONFIGURATION.md # Configuration guide
│   ├── USAGE.md         # Usage guide
│   └── API.md           # API documentation
├── tests/                # Unit tests
│   ├── test_models.py
│   └── test_llm_client.py
├── .env.example          # Environment variable template
├── requirements.txt
├── start.py              # Python startup script
├── start.ps1             # Windows PowerShell startup script
├── start.sh              # Linux/Mac startup script
└── README.md
```

## LLM Provider Configuration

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

### Local Model (OLLAMA/LM Studio)

```env
LLM_API_URL=http://localhost:11434/v1/chat/completions
LLM_API_KEY=dummy
LLM_MODEL=llama3
```

## Contribution Guide

Issues and Pull Requests are welcome!

## License

MIT License

---

## Support Author

If you find this project helpful, welcome to support with a tip!
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| Currency | Address |
|----------|---------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
