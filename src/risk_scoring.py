"""
Risk Scoring System
实现综合风险评分和优先级排序
"""

from typing import Any, Optional

from models import Question


class RiskScoringSystem:
    """风险评分系统类"""

    def __init__(self) -> None:
        # 风险等级基础分
        self.base_scores = {
            "低风险": 20,
            "中风险": 50,
            "高风险": 80,
            "严重风险": 100,
            "LOW": 20,
            "MEDIUM": 50,
            "HIGH": 80,
            "CRITICAL": 100,
        }

        # 类别权重（不同类别的风险权重）
        self.category_weights = {
            "医保结算": 1.5,
            "欺诈骗保": 1.5,
            "人员资质": 1.3,
            "技术准入": 1.3,
            "药品管理": 1.2,
            "病历质控": 1.1,
            "医疗安全": 1.4,
            "核心制度": 1.2,
            "默认": 1.0,
        }

        # 问题严重度因子
        self.severity_factors = {
            "频发问题": 1.2,
            "系统性问题": 1.3,
            "历史遗留问题": 1.1,
            "首次发现": 1.0,
        }

    def calculate_overall_risk(
        self, questions: list[Question], custom_weights: Optional[dict[str, float]] = None
    ) -> float:
        """
        计算总体风险评分

        Args:
            questions: 问题列表
            custom_weights: 自定义类别权重

        Returns:
            总体风险评分（0-100）
        """
        if not questions:
            return 0.0

        total_weighted_score = 0.0
        total_weight = 0.0

        for question in questions:
            # 基础风险分
            risk_level = (
                question.risk_level.value
                if hasattr(question.risk_level, "value")
                else question.risk_level
            )
            base_score = self.base_scores.get(risk_level, 50)

            # 类别权重
            category = question.category if question.category else "默认"
            category_weight = self.category_weights.get(
                category, self.category_weights["默认"]
            )
            if custom_weights and category in custom_weights:
                category_weight = custom_weights[category]

            # 计算加权分数
            weighted_score = base_score * category_weight
            total_weighted_score += weighted_score
            total_weight += category_weight

        # 计算平均风险评分
        if total_weight > 0:
            average_score = total_weighted_score / total_weight
        else:
            average_score = total_weighted_score / len(questions)

        # 限制在 0-100 范围内
        return round(min(max(average_score, 0), 100), 1)

    def prioritize_questions(
        self, questions: list[Question], top_n: int = 10
    ) -> list[Question]:
        """
        对问题进行优先级排序

        Args:
            questions: 问题列表
            top_n: 返回前 N 个问题

        Returns:
            排序后的questions列表
        """
        scored_questions = []

        for question in questions:
            score = self.calculate_question_priority(question)
            scored_questions.append((score, question))

        # 按分数降序排序
        scored_questions.sort(key=lambda x: x[0], reverse=True)

        # 返回前 top_n 个问题
        return [q for _, q in scored_questions[:top_n]]

    def calculate_question_priority(self, question: Question) -> float:
        """
        计算单个问题的优先级分数

        Args:
            question: 问题对象

        Returns:
            优先级分数
        """
        # 基础风险分
        risk_level = (
            question.risk_level.value
            if hasattr(question.risk_level, "value")
            else question.risk_level
        )
        base_score = self.base_scores.get(risk_level, 50)

        # 类别权重
        category = question.category if question.category else "默认"
        category_weight = self.category_weights.get(category, 1.0)

        # 综合评分
        priority_score = base_score * category_weight

        # 添加问题 id 的数字部分作为次要排序依据
        # 确保相同分数时保持稳定排序
        try:
            question_num = int(question.question_id.replace("Q", "").replace("F", ""))
            priority_score += question_num * 0.001
        except ValueError:
            pass

        return round(priority_score, 2)

    def generate_recommendations(
        self, questions: list[Question], top_n: int = 5
    ) -> list[str]:
        """
        生成整改建议

        Args:
            questions: 问题列表
            top_n: 生成前 N 条建议

        Returns:
            整改建议列表
        """
        if not questions:
            return []

        # 按优先级排序
        prioritized = self.prioritize_questions(questions)

        # 分类统计
        categories: dict[str, list[Question]] = {}
        high_risk_count = 0
        critical_count = 0

        for q in prioritized:
            category = q.category if q.category else "未知"
            if category not in categories:
                categories[category] = []
            categories[category].append(q)

            risk_level = (
                q.risk_level.value
                if hasattr(q.risk_level, "value")
                else q.risk_level
            )
            if "高风险" in risk_level or risk_level == "HIGH":
                high_risk_count += 1
            elif "严重风险" in risk_level or risk_level == "CRITICAL":
                critical_count += 1

        recommendations = []

        # 根据风险等级生成建议
        if critical_count > 0:
            recommendations.append(
                f"【紧急整改】发现 {critical_count} 个严重风险问题，建议立即成立专项小组进行整改，防止事态扩大"
            )

        if high_risk_count > 0:
            recommendations.append(
                f"【重点整改】发现 {high_risk_count} 个高风险问题，建议在 1 周内完成整改并提交报告"
            )

        # 根据类别生成具体建议
        if "医保结算" in categories:
            recommendations.append(
                "医保结算问题：建议立即开展医保结算专项自查，重点核查高费用病例和超支病例，确保医保基金使用合规"
            )

        if "药品管理" in categories:
            recommendations.append(
                "药品管理问题：建议加强药品采购、储存、使用全流程管理，特别是抗菌药物和高危药品的管理"
            )

        if "病历质控" in categories:
            recommendations.append(
                "病历质控问题：建议加强病历书写培训，严格落实三级查房和病例讨论制度"
            )

        if "人员资质" in categories:
            recommendations.append(
                "人员资质问题：建议立即开展全员资质核查，确保所有人员持证上岗，杜绝无证行医"
            )

        if "技术准入" in categories:
            recommendations.append(
                "技术准入问题：建议严格医疗技术准入管理，确保所有开展的技术均按规定备案"
            )

        # 通用建议
        if len(categories) >= 3:
            recommendations.append(
                "系统性整改建议：建议建立多部门联动机制，由院领导牵头，各职能部门协同，全面开展整改工作"
            )

        if len(recommendations) == 0:
            recommendations.append(
                "建议加强日常监测和自查，及时发现并整改潜在问题"
            )

        return recommendations[:top_n]

    def get_risk_distribution(self, questions: list[Question]) -> dict[str, int]:
        """
        获取风险等级分布

        Args:
            questions: 问题列表

        Returns:
            风险等级分布字典
        """
        distribution = {
            "严重风险": 0,
            "高风险": 0,
            "中风险": 0,
            "低风险": 0,
        }

        for q in questions:
            risk_level = (
                q.risk_level.value
                if hasattr(q.risk_level, "value")
                else q.risk_level
            )

            if "严重" in risk_level or risk_level == "CRITICAL":
                distribution["严重风险"] += 1
            elif "高风险" in risk_level or risk_level == "HIGH":
                distribution["高风险"] += 1
            elif "中风险" in risk_level or risk_level == "MEDIUM":
                distribution["中风险"] += 1
            else:
                distribution["低风险"] += 1

        return distribution


# 全局实例
risk_scoring_system: RiskScoringSystem = RiskScoringSystem()


def calculate_overall_risk_api(
    questions: list[Question], custom_weights: Optional[dict[str, float]] = None
) -> float:
    """计算总体风险（API版）"""
    return risk_scoring_system.calculate_overall_risk(questions, custom_weights)


def prioritize_questions_api(
    questions: list[Question], top_n: int = 10
) -> list[Question]:
    """问题优先级排序（API版）"""
    return risk_scoring_system.prioritize_questions(questions, top_n)


def generate_recommendations_api(
    questions: list[Question], top_n: int = 5
) -> list[str]:
    """生成整改建议（API版）"""
    return risk_scoring_system.generate_recommendations(questions, top_n)


def get_risk_distribution_api(questions: list[Question]) -> dict[str, int]:
    """获取风险分布（API版）"""
    return risk_scoring_system.get_risk_distribution(questions)
