"""
Configuration Management Module
加载环境变量和默认配置，管理 LLM 和检查官角色设置
"""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


@dataclass
class LLMConfig:
    """LLM API 配置"""

    api_url: str
    api_key: str
    model: str
    timeout: int
    max_retries: int

    @classmethod
    def from_env(cls) -> "LLMConfig":
        """从环境变量加载配置"""
        return cls(
            api_url=os.getenv("LLM_API_URL", "https://api.openai.com/v1/chat/completions"),
            api_key=os.getenv("LLM_API_KEY", ""),
            model=os.getenv("LLM_MODEL", "gpt-4"),
            timeout=int(os.getenv("LLM_TIMEOUT", "30")),
            max_retries=int(os.getenv("LLM_MAX_RETRIES", "3")),
        )


@dataclass
class InspectorConfig:
    """检查官角色配置"""

    name: str
    role_description: str
    check_focus: list[str]
    question_style: str
    regulatory_documents: list[str]

    @classmethod
    def from_env(cls) -> "InspectorConfig":
        """从环境变量加载检查官角色配置"""
        return cls(
            name=" regulatory Inspector",
            role_description=(
                "你是一位经验丰富的国家卫生健康委员会飞行检查专家，"
                "专注于医院管理、医疗质量与安全、医保基金使用合规性等领域的监督检查。"
                "你以严谨、专业、敏锐著称，善于从数据和文档中发现潜在风险。"
            ),
            check_focus=[
                "药品管理与处方合规",
                "病历书写质量与内涵",
                "医保基金使用规范",
                "医疗质量安全核心制度",
                "医务人员资质与执业",
                "医疗技术临床应用",
                "医疗器械与耗材管理",
                "医院感染防控",
                "数据上报与信息化建设",
                "医疗费用合理性",
            ],
            question_style=(
                "问题直接、尖锐，注重证据链，善于追问细节。"
                "经常引用具体的法规条款作为依据，"
                "风格类似于卫健委飞行检查现场的质询。"
            ),
            regulatory_documents=[
                "医疗机构管理条例",
                "医疗质量管理办法",
                "病历书写基本规范",
                "国家卫生健康委飞行检查工作细则",
                "医疗保障基金使用监督管理条例",
                "DRG/DIP 支付方式改革配套文件",
                "医院等级评审标准",
                "医疗技术临床应用管理办法",
            ],
        )


@dataclass
class AppConfig:
    """应用全局配置"""

    host: str
    port: int
    debug: bool
    project_root: Path

    @classmethod
    def from_env(cls) -> "AppConfig":
        """从环境变量加载应用配置"""
        return cls(
            host=os.getenv("APP_HOST", "0.0.0.0"),
            port=int(os.getenv("APP_PORT", "8000")),
            debug=os.getenv("DEBUG", "false").lower() == "true",
            project_root=Path(__file__).parent.parent,
        )


# Global configuration instances
llm_config: LLMConfig = LLMConfig.from_env()
inspector_config: InspectorConfig = InspectorConfig.from_env()
app_config: AppConfig = AppConfig.from_env()


def get_project_root() -> Path:
    """获取项目根目录"""
    return app_config.project_root


def get_data_dir() -> Path:
    """获取数据目录"""
    return get_project_root() / "data"


def get_templates_dir() -> Path:
    """获取模板目录"""
    return get_project_root() / "templates"


def get_logs_dir() -> Path:
    """获取日志目录"""
    return get_project_root() / "logs"


def get_configs_dir() -> Path:
    """获取配置文件目录"""
    return get_project_root() / "configs"
