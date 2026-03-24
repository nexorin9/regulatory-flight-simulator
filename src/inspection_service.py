"""
Inspection Service
集成 LLM 调用与问题生成的核心服务
"""

import json
from datetime import datetime
from typing import Any, Optional

from data_loader import generate_hospital_data_summary
from dialogue_manager import dialogue_manager
from llm_client import LLMClient, create_inspector_prompt
from models import Answer, InspectionReport, Question
from regulatory_kb import regulatory_kb


class InspectionService:
    """ inspection 服务类，集成所有检查相关功能 """

    def __init__(self):
        self.llm_client = LLMClient()
        self.dialogue_manager = dialogue_manager

    async def run_inspection(
        self,
        hospital_data: dict[str, Any],
        max_questions: int = 20,
    ) -> InspectionReport:
        """
        运行完整检查流程

        Args:
            hospital_data: 医院数据字典
            max_questions: 最大问题数

        Returns:
            检查报告
        """
        # 生成数据摘要
        summary = generate_hospital_data_summary(hospital_data)

        # 初始问题生成
        initial_questions = await self._generate_initial_questions(summary, max_questions)

        # 构建初始报告
        report = InspectionReport(
            report_id=f"REP{datetime.now().strftime('%Y%m%d%H%M%S')}",
            hospital_name=hospital_data.get("basic_info", {}).get("hospital_name", "未知"),
            inspection_date=datetime.now(),
            questions=initial_questions,
            overall_risk_score=self._calculate_overall_risk(initial_questions),
            recommendations=self._generate_recommendations(initial_questions),
        )

        # 存储到对话管理器
        for question in initial_questions:
            self.dialogue_manager.add_question(question)

        return report

    async def _generate_initial_questions(
        self, summary: str, max_questions: int
    ) -> list[Question]:
        """生成初始问题（内部方法）"""

        async with self.llm_client:
            messages = create_inspector_prompt(summary, "initial")
            response = await self.llm_client.call_llm(messages)

            if response:
                parsed = self.llm_client.parse_json_response(response)
                if parsed and isinstance(parsed, list):
                    questions = []
                    for i, q in enumerate(parsed[:max_questions], 1):
                        if isinstance(q, dict):
                            question = Question(
                                question_id=f"Q{i:03d}",
                                question_text=q.get("question_text", ""),
                                regulation_basis=q.get("regulation_basis", ""),
                                risk_level=q.get("risk_level", "中风险"),
                                context=q.get("context", ""),
                                category=q.get("category", "未知"),
                            )
                            questions.append(question)
                    return questions

        return []

    async def generate_followup_questions(
        self, original_question: Question, hospital_answer: str
    ) -> list[Question]:
        """
        生成追问问题

        Args:
            original_question: 原始问题
            hospital_answer: 医院回答

        Returns:
            追问问题列表
        """
        async with self.llm_client:
            messages = self._create_followup_prompt(
                original_question, hospital_answer
            )
            response = await self.llm_client.call_llm(messages)

            followup_questions = []

            if response:
                parsed = self.llm_client.parse_json_response(response)
                if parsed and isinstance(parsed, list):
                    for i, q in enumerate(parsed, 1):
                        if isinstance(q, dict):
                            question = Question(
                                question_id=f"F{i:03d}",
                                question_text=q.get("question_text", ""),
                                regulation_basis=q.get("regulation_basis", ""),
                                risk_level=q.get("risk_level", "中风险"),
                                context="追问问题",
                                category="未知",
                            )
                            followup_questions.append(question)

                            # 添加追问到对话管理器（使用字典而不是动态创建对象）
                            followup = {
                                "source_question_id": original_question.question_id,
                                "followup_question_text": question.question_text,
                                "followup_reason": q.get("reason", "根据回答追问"),
                                "regulation_basis": question.regulation_basis,
                            }
                            self.dialogue_manager.add_followup(
                                original_question.question_id,
                                type("FollowupQuestion", (), {
                                    **followup,
                                    "model_dump": lambda self=followup: self,
                                })(),
                            )

            return followup_questions

    def _create_followup_prompt(
        self, original_question: Question, hospital_answer: str
    ) -> list[dict[str, str]]:
        """创建追问提示词"""

        system_prompt = """你是一位经验丰富的国家卫生健康委员会飞行检查专家。

你的任务是根据医院的回答，提出有针对性的追问问题。

【追问要求】
1. 针对回答中的模糊点或矛盾点追问
2. 要求提供具体证据或数据
3. 从一个自然引出下一个相关问题
4. 以 JSON 格式输出追问列表，不超过3个

【输出格式】
[
  {
    "question_text": "追问问题内容",
    "reason": "追问原因",
    "regulation_basis": "依据的法规/条款",
    "risk_level": "低风险/中风险/高风险/严重风险"
  }
]"""

        user_prompt = f"""根据回答，提出有针对性的追问。

【原始问题】
{original_question.question_text}

【医院回答】
{hospital_answer}

【追问要求】
1. 针对回答中的模糊点或矛盾点追问
2. 要求提供具体证据或数据
3. 从一个自然引出下一个相关问题
4. 以 JSON 格式输出追问列表，不超过3个"""

        return [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

    def parse_questions_from_text(self, text: str) -> list[Question]:
        """从文本解析问题（备用方案）"""
        questions = []

        try:
            parsed = json.loads(text)
            if isinstance(parsed, list):
                for i, q in enumerate(parsed, 1):
                    if isinstance(q, dict):
                        questions.append(
                            Question(
                                question_id=f"Q{i:03d}",
                                question_text=q.get("question_text", ""),
                                regulation_basis=q.get("regulation_basis", ""),
                                risk_level=q.get("risk_level", "中风险"),
                                context=q.get("context", ""),
                                category=q.get("category", "未知"),
                            )
                        )
                return questions
        except json.JSONDecodeError:
            pass

        return questions

    def _calculate_overall_risk(self, questions: list[Question]) -> float:
        """计算总体风险评分"""
        if not questions:
            return 0.0

        risk_scores = {
            "低风险": 20,
            "中风险": 50,
            "高风险": 80,
            "严重风险": 100,
            "LOW": 20,
            "MEDIUM": 50,
            "HIGH": 80,
            "CRITICAL": 100,
        }

        total_score = 0
        for q in questions:
            risk_level = (
                q.risk_level.value
                if hasattr(q.risk_level, "value")
                else q.risk_level
            )
            total_score += risk_scores.get(risk_level, 50)

        return round(total_score / len(questions), 1)

    def _generate_recommendations(self, questions: list[Question]) -> list[str]:
        """生成整改建议"""
        recommendations: list[str] = []

        categories: dict[str, list[Question]] = {}
        for q in questions:
            category = q.category if q.category else "未知"
            if category not in categories:
                categories[category] = []
            categories[category].append(q)

        if "医保结算" in categories:
            recommendations.append(
                "加强医保结算管理，确保符合医保报销规定，避免超标准收费和不合理用药"
            )

        if "药品管理" in categories:
            recommendations.append(
                "规范药品管理，特别是抗菌药物的使用，严格执行处方管理办法"
            )

        if "病历质量" in categories:
            recommendations.append(
                "提高病历书写质量，落实医疗质量安全核心制度"
            )

        if "人员资质" in categories:
            recommendations.append(
                "加强医务人员资质管理，确保所有人员持证上岗"
            )

        if "技术准入" in categories:
            recommendations.append(
                "严格医疗技术准入管理，确保限制类技术按规定备案"
            )

        if len(questions) >= 5:
            recommendations.append(
                "建立定期自查机制，及时发现并整改潜在问题"
            )

        return recommendations

    def evaluate_answer_quality(
        self, question: Question, answer: str
    ) -> dict[str, Any]:
        """
        评估回答质量

        Args:
            question: 问题
            answer: 回答

        Returns:
            评估结果
        """
        evaluation: dict[str, Any] = {
            "answer_quality_score": 0.0,
            "completeness": 0,
            "clarity": 0,
            "specificity": 0,
            "recommend_followup": False,
        }

        # 基础检查
        if not answer or len(answer.strip()) < 10:
            evaluation["answer_quality_score"] = 10
            evaluation["recommend_followup"] = True
            return evaluation

        # 计算各种指标
        words = len(answer.split())
        sentences = answer.count("。") + answer.count(".") + 1

        # 完整性（回答长度）
        if words > 200:
            evaluation["completeness"] = 10
        elif words > 100:
            evaluation["completeness"] = 7
        elif words > 50:
            evaluation["completeness"] = 4
        else:
            evaluation["completeness"] = 1

        # 具体性（是否有具体数据、例子）
        specific_keywords = [
            "大约",
            "左右",
            "大约",
            "约",
            "具体",
            "数据",
            "案例",
            "记录",
            "文件",
        ]
        specific_count = sum(
            1 for kw in specific_keywords if kw in answer
        )

        if specific_count >= 2:
            evaluation["specificity"] = 8
        elif specific_count == 1:
            evaluation["specificity"] = 5
        else:
            evaluation["specificity"] = 2

        # 清晰度（是否有逻辑结构）
        structure_keywords = ["第一", "第二", "第三", "首先", "其次", "另外", "最后"]
        structure_count = sum(
            1 for kw in structure_keywords if kw in answer
        )

        if structure_count >= 2:
            evaluation["clarity"] = 8
        elif structure_count == 1:
            evaluation["clarity"] = 5
        else:
            evaluation["clarity"] = 3

        # 综合评分
        evaluation["answer_quality_score"] = round(
            (
                evaluation["completeness"]
                + evaluation["specificity"]
                + evaluation["clarity"]
            )
            / 3,
            1,
        )

        # 是否建议追问
        if (
            evaluation["answer_quality_score"] < 6
            or evaluation["specificity"] < 3
        ):
            evaluation["recommend_followup"] = True

        return evaluation


# 全局实例
inspection_service: InspectionService = InspectionService()


async def run_inspection_api(
    hospital_data: dict[str, Any], max_questions: int = 20
) -> InspectionReport:
    """运行检查（API版）"""
    service = InspectionService()
    return await service.run_inspection(hospital_data, max_questions)


async def generate_followup_questions_api(
    original_question: Question, hospital_answer: str
) -> list[Question]:
    """生成追问（API版）"""
    service = InspectionService()
    return await service.generate_followup_questions(
        original_question, hospital_answer
    )


def evaluate_answer_quality_api(
    question: Question, answer: str
) -> dict[str, Any]:
    """评估回答质量（API版）"""
    service = InspectionService()
    return service.evaluate_answer_quality(question, answer)
