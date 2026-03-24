"""
Question Engine Module
实现基于 LLM 的问题生成核心逻辑
"""

import json
import re
from typing import Any

from models import Question, RiskLevel
from llm_client import LLMClient, create_inspector_prompt, create_followup_prompt

# 预定义的常见检查问题模板（用于 fallback）
COMMON_QUESTIONS_TEMPLATES = {
    "medication_management": [
        {
            "question_text": "抽查近期处方，发现处方点评制度执行不到位，请说明具体原因和整改措施。",
            "regulation_basis": "《处方管理办法》第X条",
            "risk_level": RiskLevel.MEDIUM,
            "category": "药品管理",
        },
        {
            "question_text": "检查药品库存，发现近效期药品管理不规范，请提供完整的近效期药品管理记录。",
            "regulation_basis": "《医疗机构药事管理规定》第X条",
            "risk_level": RiskLevel.LOW,
            "category": "药品管理",
        },
    ],
    "medical_records": [
        {
            "question_text": "抽查病历，发现病历书写不及时，存在补记现象，请说明原因并提供整改方案。",
            "regulation_basis": "《病历书写基本规范》第X条",
            "risk_level": RiskLevel.MEDIUM,
            "category": "病历质控",
        },
        {
            "question_text": "检查危急值报告制度落实情况，发现部分危急值记录不完整，请提供完整的记录和处理流程。",
            "regulation_basis": "《医疗质量安全核心制度要点》第X条",
            "risk_level": RiskLevel.HIGH,
            "category": "医疗质量",
        },
    ],
    "insurance_fraud": [
        {
            "question_text": "检查医保结算数据，发现某些项目存在重复收费现象，请核实并说明原因。",
            "regulation_basis": "《医疗保障基金使用监督管理条例》第X条",
            "risk_level": RiskLevel.CRITICAL,
            "category": "医保结算",
        },
        {
            "question_text": "抽查高值耗材使用记录，发现部分耗材无trace记录，请提供完整的使用追溯信息。",
            "regulation_basis": "《医疗器械使用质量监督管理办法》第X条",
            "risk_level": RiskLevel.HIGH,
            "category": "医保结算",
        },
    ],
    "medical_quality": [
        {
            "question_text": "检查手术安全核查制度落实情况，发现手术安全核查表填写不完整，请说明原因。",
            "regulation_basis": "《手术安全核查制度》第X条",
            "risk_level": RiskLevel.HIGH,
            "category": "医疗质量",
        },
        {
            "question_text": "抽查Ⅰ类切口手术患者预防用药情况，发现预防用药不规范，请提供整改方案。",
            "regulation_basis": "《抗菌药物临床应用管理办法》第X条",
            "risk_level": RiskLevel.MEDIUM,
            "category": "医疗质量",
        },
    ],
}


def calculate_risk_level(question: dict[str, Any] | Question) -> RiskLevel:
    """
    根据问题内容计算风险等级

    Args:
        question: 问题字典或 Question 对象

    Returns:
        风险等级
    """
    # 如果是 Question 对象，转换为字典
    if isinstance(question, Question):
        question_dict = question.model_dump()
    else:
        question_dict = question

    question_text = question_dict.get("question_text", "").lower()
    category = question_dict.get("category", "").lower()
    regulation_basis = question_dict.get("regulation_basis", "").lower()

    # 高风险关键词 - 严重违规
    high_risk_keywords = [
        "欺诈骗保",
        "虚假住院",
        "过度医疗",
        "无证行医",
        "非法执业",
        "重大安全",
        "严重违规",
        "非法使用",
        "套取医保",
        "虚构服务",
    ]

    # 中风险关键词 - 较严重问题
    medium_risk_keywords = [
        "记录不全",
        "制度不落实",
        "管理不规范",
        "存在缺陷",
        "有待加强",
        "未按规定",
        "未严格执行",
        "存在超范围",
        "违规使用",
    ]

    # 检查高风险关键词
    for keyword in high_risk_keywords:
        if keyword in question_text:
            return RiskLevel.CRITICAL

    # 检查中风险关键词
    for keyword in medium_risk_keywords:
        if keyword in question_text:
            return RiskLevel.HIGH

    # 根据类别判断
    critical_categories = ["医保结算", "药品管理", "医疗质量"]
    high_categories = ["病历质控", "人员资质", "医疗技术"]

    if any(cat in category for cat in critical_categories):
        return RiskLevel.HIGH

    if any(cat in category for cat in high_categories):
        return RiskLevel.MEDIUM

    # 检查监管依据中是否包含关键词
    if "欺诈骗保" in regulation_basis or "虚假" in regulation_basis:
        return RiskLevel.CRITICAL

    return RiskLevel.LOW


def generate_initial_questions_from_templates(
    hospital_data: dict[str, Any], max_questions: int = 20
) -> list[Question]:
    """
    从模板生成初始问题（用于 fallback 或快速原型）

    Args:
        hospital_data: 医院数据
        max_questions: 最大问题数

    Returns:
        问题列表
    """
    questions = []
    question_id = 1

    # 根据医院数据特征选择模板
    template_categories = [
        "medication_management",
        "medical_records",
        "insurance_fraud",
        "medical_quality",
    ]

    for category_key in template_categories:
        for template in COMMON_QUESTIONS_TEMPLATES.get(category_key, [])[:5]:
            if question_id > max_questions:
                break

            question = Question(
                question_id=f"Q{question_id:03d}",
                question_text=template["question_text"],
                regulation_basis=template["regulation_basis"],
                risk_level=template["risk_level"],
                context=f"从医院数据摘要中发现潜在问题: {template['category']}",
                category=template["category"],
            )
            questions.append(question)
            question_id += 1

    # 如果问题不足，生成补充问题
    while len(questions) < max_questions:
        question = Question(
            question_id=f"Q{question_id:03d}",
            question_text=f"请就{template_categories[(question_id - 1) % len(template_categories)]}领域提出进一步质询。",
            regulation_basis="飞行检查通用标准",
            risk_level=RiskLevel.MEDIUM,
            context="初始化检查问题",
            category=template_categories[(question_id - 1) % len(template_categories)],
        )
        questions.append(question)
        question_id += 1

    return questions[:max_questions]


async def generate_initial_questions(
    hospital_data_summary: str,
    max_questions: int = 20,
) -> list[Question]:
    """
    生成初始检查问题

    Args:
        hospital_data_summary: 医院数据摘要
        max_questions: 最大问题数

    Returns:
        问题列表
    """
    try:
        async with LLMClient() as client:
            messages = create_inspector_prompt(hospital_data_summary, "initial")

            response = await client.call_llm(messages)

            if response:
                parsed = client.parse_json_response(response)
                if parsed and isinstance(parsed, list):
                    questions = []
                    for i, q in enumerate(parsed[:max_questions]):
                        try:
                            if isinstance(q, dict):
                                # 确保 question_id 存在
                                if "question_id" not in q:
                                    q["question_id"] = f"Q{i+1:03d}"
                                # 确保 risk_level 是枚举类型
                                if "risk_level" in q:
                                    risk_val = q["risk_level"]
                                    if isinstance(risk_val, str):
                                        try:
                                            q["risk_level"] = RiskLevel(risk_val)
                                        except ValueError:
                                            q["risk_level"] = RiskLevel.MEDIUM
                                questions.append(Question(**q))
                            else:
                                questions.append(
                                    Question(
                                        question_id=f"Q{i+1:03d}",
                                        question_text=str(q),
                                        regulation_basis="飞行检查通用标准",
                                        risk_level=RiskLevel.MEDIUM,
                                        context="LLM 生成问题",
                                        category="通用问题",
                                    )
                                )
                        except (ValueError, TypeError):
                            questions.append(
                                Question(
                                    question_id=f"Q{i+1:03d}",
                                    question_text=str(q),
                                    regulation_basis="飞行检查通用标准",
                                    risk_level=RiskLevel.MEDIUM,
                                    context="LLM 生成问题（解析异常）",
                                    category="通用问题",
                                )
                            )
                    return questions
    except Exception as e:
        print(f"生成初始问题失败: {e}")

    # Fallback: 使用模板生成
    return generate_initial_questions_from_templates({}, max_questions)


async def generate_followup_questions(
    original_question: Question | dict[str, Any],
    hospital_answer: str,
    max_questions: int = 5,
) -> list[Question]:
    """
    根据回答生成追问问题

    Args:
        original_question: 原始问题
        hospital_answer: 医院回答
        max_questions: 最大追问数

    Returns:
        追问问题列表
    """
    # 转换 original_question 为字典
    if isinstance(original_question, Question):
        original_question_dict = original_question.model_dump()
    else:
        original_question_dict = original_question

    original_question_text = original_question_dict.get("question_text", "")
    original_category = original_question_dict.get("category", "通用问题")
    original_regulation = original_question_dict.get(
        "regulation_basis", "飞行检查通用标准"
    )
    original_id = original_question_dict.get("question_id", "unknown")

    try:
        async with LLMClient() as client:
            messages = create_followup_prompt(
                original_question_text, hospital_answer
            )

            response = await client.call_llm(messages)

            if response:
                parsed = client.parse_json_response(response)
                if parsed and isinstance(parsed, list):
                    questions = []
                    for i, q in enumerate(parsed[:max_questions]):
                        try:
                            if isinstance(q, dict):
                                followup_text = q.get("followup_question_text", q.get("question_text", ""))
                                followup_reason = q.get("followup_reason", "追问原因未说明")
                                regulation_basis = q.get("regulation_basis", original_regulation)

                                questions.append(
                                    Question(
                                        question_id=f"FU{i+1:03d}",
                                        question_text=followup_text,
                                        regulation_basis=regulation_basis,
                                        risk_level=RiskLevel.MEDIUM,
                                        context=f"追问: 来自问题 {original_id}",
                                        category=original_category,
                                    )
                                )
                            else:
                                questions.append(
                                    Question(
                                        question_id=f"FU{i+1:03d}",
                                        question_text=str(q),
                                        regulation_basis=original_regulation,
                                        risk_level=RiskLevel.MEDIUM,
                                        context=f"追问: 来自问题 {original_id}",
                                        category=original_category,
                                    )
                                )
                        except (ValueError, TypeError):
                            questions.append(
                                Question(
                                    question_id=f"FU{i+1:03d}",
                                    question_text=str(q),
                                    regulation_basis=original_regulation,
                                    risk_level=RiskLevel.MEDIUM,
                                    context=f"追问: 来自问题 {original_id}",
                                    category=original_category,
                                )
                            )
                    return questions
    except Exception as e:
        print(f"生成追问问题失败: {e}")

    # Fallback: 根据回答内容生成简单追问
    return generate_followup_questions_fallback(
        original_question_dict, hospital_answer, max_questions
    )


def generate_followup_questions_fallback(
    original_question: dict[str, Any],
    hospital_answer: str,
    max_questions: int = 5,
) -> list[Question]:
    """
    Fallback: 根据回答内容生成简单追问

    Args:
        original_question: 原始问题
        hospital_answer: 医院回答
        max_questions: 最大追问数

    Returns:
        追问问题列表
    """
    questions: list[Question] = []

    # 简单的关键词分析生成追问
    keywords_to_followup = {
        "不知道": "请说明为什么不知道，并提供相关责任人名单。",
        "不清楚": "请说明为什么不清楚，并提供相关文件记录。",
        "正在整改": "请说明整改措施和预计完成时间。",
        "已整改": "请提供整改证明材料和复查结果。",
        "无": "请说明为什么没有，并提供NULL值处理方案。",
    }

    answer_lower = hospital_answer.lower()
    for keyword, followup_text in keywords_to_followup.items():
        if keyword in answer_lower:
            questions.append(
                Question(
                    question_id=f"FU{len(questions)+1:03d}",
                    question_text=followup_text,
                    regulation_basis="飞行检查通用标准",
                    risk_level=RiskLevel.MEDIUM,
                    context=f"根据回答 '{hospital_answer[:50]}...' 生成的追问",
                    category=original_question.get("category", "通用问题"),
                )
            )
            if len(questions) >= max_questions:
                break

    # 如果 still not enough，生成通用追问
    while len(questions) < max_questions:
        questions.append(
            Question(
                question_id=f"FU{len(questions)+1:03d}",
                question_text=f"请就 '{original_question.get('question_text', '原始问题')}' 这一问题，提供更详细的说明和证明材料。",
                regulation_basis="飞行检查通用标准",
                risk_level=RiskLevel.LOW,
                context=f"追问: 来自问题 {original_question.get('question_id', 'unknown')}",
                category=original_question.get("category", "通用问题"),
            )
        )

    return questions


async def generate_risk_assessment_report(
    questions: list[Question],
) -> dict[str, Any]:
    """
    生成风险评估报告摘要

    Args:
        questions: 问题列表

    Returns:
        风险评估报告
    """
    risk_counts = {level: 0 for level in RiskLevel}
    risk_list = []

    for question in questions:
        level = question.risk_level if isinstance(question.risk_level, RiskLevel) else RiskLevel.MEDIUM
        risk_counts[level] += 1
        risk_list.append(
            {
                "question_id": question.question_id,
                "risk_level": level.value,
                "category": question.category,
                "question_text": question.question_text[:100],
            }
        )

    total = len(questions)
    if total == 0:
        return {
            "total_questions": 0,
            "risk_distribution": {},
            "overall_risk_level": "未知",
            "risk_summary": "无问题数据",
        }

    # 计算总体风险等级
    critical_ratio = risk_counts[RiskLevel.CRITICAL] / total
    high_ratio = risk_counts[RiskLevel.HIGH] / total

    if critical_ratio > 0.1 or (critical_ratio > 0 and high_ratio > 0.3):
        overall_risk = "严重风险"
    elif high_ratio > 0.2:
        overall_risk = "高风险"
    elif risk_counts[RiskLevel.MEDIUM] / total > 0.3:
        overall_risk = "中风险"
    else:
        overall_risk = "低风险"

    return {
        "total_questions": total,
        "risk_distribution": {
            level.value: count for level, count in risk_counts.items()
        },
        "overall_risk_level": overall_risk,
        "risk_summary": (
            f"共检查 {total} 个问题，"
            f"严重风险 {risk_counts[RiskLevel.CRITICAL]} 个，"
            f"高风险 {risk_counts[RiskLevel.HIGH]} 个，"
            f"中风险 {risk_counts[RiskLevel.MEDIUM]} 个，"
            f"低风险 {risk_counts[RiskLevel.LOW]} 个。"
            f"总体风险等级: {overall_risk}"
        ),
        "risk_list": risk_list,
    }


def parse_questions_from_text(text: str) -> list[Question]:
    """
    从文本中解析问题（用于非 JSON 格式的 LLM 响应）

    Args:
        text: 包含问题的文本

    Returns:
        问题列表
    """
    questions = []

    # 尝试解析 JSON
    try:
        parsed = json.loads(text)
        if isinstance(parsed, list):
            for i, q in enumerate(parsed):
                if isinstance(q, dict):
                    questions.append(
                        Question(
                            question_id=f"Q{i+1:03d}",
                            question_text=str(q.get("question_text", q.get("text", ""))),
                            regulation_basis=str(q.get("regulation_basis", "飞行检查通用标准")),
                            risk_level=RiskLevel.MEDIUM,
                            context="文本解析问题",
                            category=q.get("category", "通用问题"),
                        )
                    )
            return questions
    except json.JSONDecodeError:
        pass

    # 如果 JSON 解析失败，尝试正则匹配
    question_pattern = r"问题[:：]?\s*(.+?)\s*(?=问题[:：]|\Z|\d+\.)"
    matches = re.findall(question_pattern, text, re.DOTALL)

    for i, match in enumerate(matches, 1):
        question_text = match.strip()
        if question_text:
            questions.append(
                Question(
                    question_id=f"Q{i:03d}",
                    question_text=question_text,
                    regulation_basis="飞行检查通用标准",
                    risk_level=RiskLevel.MEDIUM,
                    context="正则解析问题",
                    category="通用问题",
                )
            )

    return questions
