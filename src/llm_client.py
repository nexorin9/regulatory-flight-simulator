"""
LLM Client Module
封装 LLM API 调用，实现检查官提示词模板
"""

import asyncio
import hashlib
import json
import time
from typing import Any, Optional

import httpx
from pydantic import BaseModel

from cache import cache_manager
from config import llm_config
from models import Question, RiskLevel

# 检查官提示词模板
INSPECTOR_SYSTEM_PROMPT = """你是一位经验丰富的国家卫生健康委员会飞行检查专家。

{inspector_role_description}

【检查重点】
{check_focus}

【问题风格】
{question_style}

【监管文件依据】
{regulatory_documents}

你的任务是：
1. 根据医院提供的数据，找出潜在的监管风险点
2. 每个问题必须引用具体的法规或条款作为依据
3. 问题要直接、尖锐，注重证据链
4. 根据回答情况，提出有针对性的追问

【输出格式要求】
请以 JSON 格式输出问题列表：
[
  {{
    "question_id": "Q001",
    "question_text": "具体问题内容",
    "regulation_basis": "依据的法规/条款",
    "risk_level": "低风险/中风险/高风险/严重风险",
    "context": "如何发现这个问题的上下文",
    "category": "问题类别"
  }}
]

【风险等级判定标准】
- 低风险：一般性不符合，轻微违规
- 中风险：较严重的不符合，较多违规
- 高风险：可能导致处罚的严重违规
- 严重风险：涉及欺诈骗保、重大医疗事故隐患"""

# 问题生成提示词
INITIAL_QUESTIONS_PROMPT = """请基于以下医院数据，生成 20 个初始检查问题。

医院数据：
{hospital_data_summary}

要求：
1. 覆盖不同业务领域（药品、病历、医保、医疗质量等）
2. 既有宏观问题，也有细节问题
3. 每个问题都要有明确的监管依据
4. 以 JSON 格式输出，不要包含其他内容"""

FOLLOWUP_PROMPT = """根据回答，提出有针对性的追问。

【原始问题】
{original_question}

【医院回答】
{hospital_answer}

【追问要求】
1. 针对回答中的模糊点或矛盾点追问
2. 要求提供具体证据或数据
3. 从一个自然引出下一个相关问题
4. 以 JSON 格式输出追问列表"""

# 检查官角色配置
INSPECTOR_ROLE_CONFIG = {
    "inspector_role_description": (
        "你是一位经验丰富的国家卫生健康委员会飞行检查专家，"
        "专注于医院管理、医疗质量与安全、医保基金使用合规性等领域的监督检查。"
        "你以严谨、专业、敏锐著称，善于从数据和文档中发现潜在风险。"
    ),
    "check_focus": (
        "1. 药品管理与处方合规\n"
        "2. 病历书写质量与内涵\n"
        "3. 医保基金使用规范\n"
        "4. 医疗质量安全核心制度\n"
        "5. 医务人员资质与执业\n"
        "6. 医疗技术临床应用\n"
        "7. 医疗器械与耗材管理\n"
        "8. 医院感染防控\n"
        "9. 数据上报与信息化建设\n"
        "10. 医疗费用合理性"
    ),
    "question_style": (
        "问题直接、尖锐，注重证据链，善于追问细节。"
        "经常引用具体的法规条款作为依据，"
        "风格类似于卫健委飞行检查现场的质询。"
    ),
    "regulatory_documents": (
        "1. 《医疗机构管理条例》\n"
        "2. 《医疗质量管理办法》\n"
        "3. 《病历书写基本规范》\n"
        "4. 《国家卫生健康委飞行检查工作细则》\n"
        "5. 《医疗保障基金使用监督管理条例》\n"
        "6. 《DRG/DIP 支付方式改革配套文件》\n"
        "7. 《医院等级评审标准》\n"
        "8. 《医疗技术临床应用管理办法》"
    ),
}


class LLMClient:
    """LLM 客户端类，封装 API 调用"""

    def __init__(self, config: Optional[Any] = None):
        self.config = config or llm_config
        self.client = None

    async def __aenter__(self):
        self.client = httpx.AsyncClient(
            timeout=self.config.timeout,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.config.api_key}",
            },
        )
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.client:
            await self.client.aclose()

    async def call_llm(
        self,
        messages: list[dict[str, str]],
        max_retries: int = 3,
        retry_delay: float = 1.0,
        use_cache: bool = True,
    ) -> Optional[dict[str, Any]]:
        """
        调用 LLM API，带重试机制和缓存支持

        Args:
            messages: 消息列表，格式为 [{"role": "user/assistant/system", "content": "..."}]
            max_retries: 最大重试次数
            retry_delay: 重试间隔（秒）
            use_cache: 是否使用缓存

        Returns:
            LLM 响应的 JSON 对象，失败返回 None
        """
        # 尝试从缓存获取
        if use_cache:
            cache_key = self._generate_cache_key(messages)
            cached_value = cache_manager.get(cache_key)
            if cached_value is not None:
                return cached_value

        for attempt in range(max_retries):
            try:
                response = await self._make_api_call(messages)

                if response:
                    # 存入缓存
                    if use_cache:
                        cache_key = self._generate_cache_key(messages)
                        cache_manager.set(cache_key, response)
                    return response

            except httpx.TimeoutException:
                print(f"请求超时（尝试 {attempt + 1}/{max_retries}）")
            except httpx.HTTPStatusError as e:
                print(f"HTTP 错误 {e.response.status_code}（尝试 {attempt + 1}/{max_retries}）")
            except Exception as e:
                print(f"调用失败: {str(e)}（尝试 {attempt + 1}/{max_retries}）")

            if attempt < max_retries - 1:
                await asyncio.sleep(retry_delay * (attempt + 1))  # 指数退避

        return None

    def _generate_cache_key(self, messages: list[dict[str, str]]) -> str:
        """生成缓存键"""
        messages_str = json.dumps(messages, sort_keys=True)
        return hashlib.md5(messages_str.encode()).hexdigest()

    async def _make_api_call(self, messages: list[dict[str, str]]) -> Optional[dict[str, Any]]:
        """实际发送 API 请求"""
        if not self.client:
            raise ValueError("Client not initialized. Use async context manager.")

        payload = {
            "model": self.config.model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 2000,
        }

        response = await self.client.post(self.config.api_url, json=payload)
        response.raise_for_status()

        result = response.json()
        return result

    def parse_response(self, response: dict[str, Any]) -> Optional[str]:
        """解析 LLM 响应"""
        if "choices" not in response or not response["choices"]:
            return None
        return response["choices"][0]["message"]["content"]

    def parse_json_response(self, response: dict[str, Any]) -> Optional[dict[str, Any]]:
        """解析 JSON 格式的 LLM 响应"""
        content = self.parse_response(response)
        if not content:
            return None

        try:
            # 尝试直接解析 JSON
            return json.loads(content)
        except json.JSONDecodeError:
            # 尝试提取 JSON 块
            return self._extract_json(content)

    def _extract_json(self, content: str) -> Optional[dict[str, Any]]:
        """从文本中提取 JSON 块"""
        try:
            # 尝试找到第一个 { 和最后一个 }
            start = content.find("{")
            end = content.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(content[start:end])
        except (json.JSONDecodeError, ValueError):
            pass
        return None


def create_inspector_prompt(
    hospital_data_summary: str,
    prompt_type: str = "initial",
) -> list[dict[str, str]]:
    """
    创建检查官提示词

    Args:
        hospital_data_summary: 医院数据摘要
        prompt_type: 提示词类型（initial/followup/eval）

    Returns:
        消息列表
    """
    system_prompt = INSPECTOR_SYSTEM_PROMPT.format(**INSPECTOR_ROLE_CONFIG)

    if prompt_type == "initial":
        user_prompt = INITIAL_QUESTIONS_PROMPT.format(
            hospital_data_summary=hospital_data_summary
        )
    elif prompt_type == "followup":
        user_prompt = FOLLOWUP_PROMPT
    else:
        user_prompt = hospital_data_summary

    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]


def create_followup_prompt(
    original_question: str,
    hospital_answer: str,
) -> list[dict[str, str]]:
    """创建追问提示词"""
    system_prompt = INSPECTOR_SYSTEM_PROMPT.format(**INSPECTOR_ROLE_CONFIG)
    user_prompt = FOLLOWUP_PROMPT.format(
        original_question=original_question,
        hospital_answer=hospital_answer,
    )

    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]


async def generate_initial_questions(
    hospital_data_summary: str,
    max_questions: int = 20,
) -> list[Question]:
    """
    生成初始检查问题（简化版）

    Args:
        hospital_data_summary: 医院数据摘要
        max_questions: 最大问题数

    Returns:
        问题列表
    """
    async with LLMClient() as client:
        messages = create_inspector_prompt(hospital_data_summary, "initial")

        # 尝试获取响应
        response = await client.call_llm(messages)

        if response:
            parsed = client.parse_json_response(response)
            if parsed and isinstance(parsed, list):
                # 将字典列表转换为 Question 对象
                return [Question(**q) if isinstance(q, dict) else q for q in parsed[:max_questions]]

    # 如果 LLM 调用失败，返回空列表
    return []


async def generate_followup_questions(
    original_question: str,
    hospital_answer: str,
) -> list[Question]:
    """
    根据回答生成追问问题

    Args:
        original_question: 原始问题
        hospital_answer: 医院回答

    Returns:
        追问问题列表
    """
    async with LLMClient() as client:
        messages = create_followup_prompt(original_question, hospital_answer)

        response = await client.call_llm(messages)

        if response:
            parsed = client.parse_json_response(response)
            if parsed and isinstance(parsed, list):
                return [Question(**q) if isinstance(q, dict) else q for q in parsed]

    return []


def calculate_risk_level(question: dict[str, Any]) -> RiskLevel:
    """
    根据问题内容计算风险等级（简化版）

    Args:
        question: 问题字典

    Returns:
        风险等级
    """
    question_text = question.get("question_text", "").lower()
    category = question.get("category", "").lower()

    # 高风险关键词
    high_risk_keywords = [
        "欺诈骗保",
        "虚假住院",
        "过度医疗",
        "无证行医",
        "非法执业",
        "重大安全",
        "严重违规",
    ]

    # 中风险关键词
    medium_risk_keywords = [
        "记录不全",
        "制度不落实",
        "管理不规范",
        "存在缺陷",
        "有待加强",
    ]

    for keyword in high_risk_keywords:
        if keyword in question_text:
            return RiskLevel.CRITICAL

    for keyword in medium_risk_keywords:
        if keyword in question_text:
            return RiskLevel.HIGH

    if "药品" in category or "医保" in category:
        return RiskLevel.MEDIUM

    return RiskLevel.LOW
