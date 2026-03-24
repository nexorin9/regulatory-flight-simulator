"""
Regulatory Knowledge Base Module
构建监管文件知识库，支持问题依据检索
"""

import re
from typing import Any, Optional
from collections.abc import Iterator


class RegulatoryKB:
    """监管知识库类"""

    def __init__(self) -> None:
        # 基础监管文件列表
        self.regulatory_documents = [
            {
                "name": "医疗机构管理条例",
                "type": "行政法规",
                "year": 1994,
                "relevance": ["医疗机构设置审批", "执业许可", "监督管理", "处罚"],
            },
            {
                "name": "医疗质量管理办法",
                "type": "部门规章",
                "year": 2016,
                "relevance": ["医疗质量管理", "核心制度", "不良事件", "持续改进"],
            },
            {
                "name": "病历书写基本规范",
                "type": "部门规章",
                "year": 2010,
                "relevance": ["病历书写", "客观真实", "及时完整", "修改规范"],
            },
            {
                "name": "国家卫生健康委飞行检查工作细则",
                "type": "规范性文件",
                "year": 2020,
                "relevance": ["飞行检查", "检查程序", "证据固定", "结果处理"],
            },
            {
                "name": "医疗保障基金使用监督管理条例",
                "type": "行政法规",
                "year": 2021,
                "relevance": ["医保基金", "欺诈骗保", "定点管理", "结算规范"],
            },
            {
                "name": "DRG/DIP 支付方式改革配套文件",
                "type": "规范性文件",
                "year": 2021,
                "relevance": ["医保支付", "DRG", "DIP", "分组器", "结算"],
            },
            {
                "name": "医院等级评审标准",
                "type": "规范性文件",
                "year": 2022,
                "relevance": ["等级评审", "评审指标", "持续改进", " Quality and Safety"],
            },
            {
                "name": "医疗技术临床应用管理办法",
                "type": "部门规章",
                "year": 2018,
                "relevance": ["技术准入", "限制类技术", "备案管理", "伦理审查"],
            },
            {
                "name": "处方管理办法",
                "type": "部门规章",
                "year": 2007,
                "relevance": ["处方开具", "处方审核", "处方调配", "处方点评"],
            },
            {
                "name": "医疗机构手术分级管理办法",
                "type": "部门规章",
                "year": 2012,
                "relevance": ["手术分级", "人员授权", "患者知情", "安全管理"],
            },
            {
                "name": "抗菌药物临床应用管理办法",
                "type": "部门规章",
                "year": 2012,
                "relevance": ["抗菌药物分级", "处方权限", "监测评价", "细菌耐药"],
            },
            {
                "name": "医疗废物管理条例",
                "type": "行政法规",
                "year": 2003,
                "relevance": ["医疗废物分类", "收集运输", "储存处置", "处罚"],
            },
        ]

        # 常见问题清单（用于快速匹配）
        self.common_issues = [
            {
                "category": "药品管理",
                "issue_type": "处方管理",
                "question": "是否存在未按照处方管理办法开具处方的情况？",
                "regulation_basis": "《处方管理办法》第X条",
                "risk_level": "中风险",
            },
            {
                "category": "药品管理",
                "issue_type": "抗菌药物使用",
                "question": "抗菌药物分级管理是否落实？是否存在超权限使用情况？",
                "regulation_basis": "《抗菌药物临床应用管理办法》第X条",
                "risk_level": "高风险",
            },
            {
                "category": "医保结算",
                "issue_type": "欺诈骗保",
                "question": "是否存在虚假住院、挂床住院等欺诈骗保行为？",
                "regulation_basis": "《医疗保障基金使用监督管理条例》第X条",
                "risk_level": "严重风险",
            },
            {
                "category": "医保结算",
                "issue_type": "超标准收费",
                "question": "是否存在分解收费、重复收费、超标准收费等问题？",
                "regulation_basis": "《医疗保障基金使用监督管理条例》第X条",
                "risk_level": "高风险",
            },
            {
                "category": "病历质量",
                "issue_type": "文书书写",
                "question": "病历书写是否及时、客观、真实、准确、完整、规范？",
                "regulation_basis": "《病历书写基本规范》第X条",
                "risk_level": "中风险",
            },
            {
                "category": "病历质量",
                "issue_type": "核心制度",
                "question": "医疗质量安全核心制度是否落实到位？",
                "regulation_basis": "《医疗质量管理办法》第X条",
                "risk_level": "高风险",
            },
            {
                "category": "人员资质",
                "issue_type": "执业准入",
                "question": "医务人员是否持有有效执业证书？是否存在无证行医情况？",
                "regulation_basis": "《医疗机构管理条例》第X条",
                "risk_level": "严重风险",
            },
            {
                "category": "技术准入",
                "issue_type": "限制类技术",
                "question": "限制类技术是否按规定备案？人员授权是否符合要求？",
                "regulation_basis": "《医疗技术临床应用管理办法》第X条",
                "risk_level": "高风险",
            },
        ]

        # 监管文件与关键词的映射
        self.keyword_map: dict[str, list[str]] = self._build_keyword_map()

    def _build_keyword_map(self) -> dict[str, list[str]]:
        """构建关键词到监管文件的映射"""
        keyword_map: dict[str, list[str]] = {}
        for doc in self.regulatory_documents:
            relevance = doc.get("relevance", [])
            if isinstance(relevance, list):
                for keyword in relevance:
                    if keyword not in keyword_map:
                        keyword_map[keyword] = []
                    keyword_map[keyword].append(str(doc["name"]))
        return keyword_map

    def get_relevant_documents(self, keywords: list[str]) -> list[dict[str, Any]]:
        """
        根据关键词检索相关监管文件

        Args:
            keywords: 关键词列表

        Returns:
            相关监管文件列表，按相关度排序
        """
        doc_scores: dict[str, int] = {}

        for keyword in keywords:
            if keyword in self.keyword_map:
                for doc_name in self.keyword_map[keyword]:
                    doc_scores[doc_name] = doc_scores.get(doc_name, 0) + 1

        # 按得分排序
        sorted_docs = sorted(
            doc_scores.items(), key=lambda x: x[1], reverse=True
        )

        # 返回完整文档信息
        result = []
        for doc_name, score in sorted_docs:
            for doc in self.regulatory_documents:
                if doc["name"] == doc_name:
                    result.append({**doc, "relevance_score": score})
                    break

        return result

    def get_regulation_basis(self, category: str, issue_type: str) -> str:
        """
        获取问题的监管依据

        Args:
            category: 问题类别
            issue_type: 问题类型

        Returns:
            监管依据文本
        """
        # 查找常见问题清单
        for issue in self.common_issues:
            if issue["category"] == category and issue["issue_type"] == issue_type:
                return issue["regulation_basis"]

        # 根据关键词匹配监管文件
        documents = self.get_relevant_documents([category, issue_type])

        if documents:
            top_doc = documents[0]["name"]
            return f"《{top_doc}》相关条款"

        return "相关法规规定"

    def generate_question_with_basis(
        self, category: str, issue_type: str, question_text: str
    ) -> dict:
        """
        生成带监管依据的问题

        Args:
            category: 问题类别
            issue_type: 问题类型
            question_text: 问题内容

        Returns:
            完整问题字典
        """
        # 查找常见问题清单
        for issue in self.common_issues:
            if issue["category"] == category and issue["issue_type"] == issue_type:
                return {
                    "question_text": question_text or issue["question"],
                    "regulation_basis": issue["regulation_basis"],
                    "risk_level": issue["risk_level"],
                    "category": category,
                }

        # 默认问题模板
        regulation_basis = self.get_regulation_basis(category, issue_type)

        return {
            "question_text": question_text,
            "regulation_basis": regulation_basis,
            "risk_level": "中风险",
            "category": category,
        }

    def get_common_questions_by_category(self, category: str) -> list[dict]:
        """获取指定类别的常见问题"""
        return [
            issue
            for issue in self.common_issues
            if issue["category"] == category
        ]

    def search_issues(self, keyword: str) -> list[dict]:
        """搜索相关问题"""
        keyword_lower = keyword.lower()

        result = []
        for issue in self.common_issues:
            if (
                keyword_lower in issue["category"].lower()
                or keyword_lower in issue["issue_type"].lower()
                or keyword_lower in issue["question"].lower()
            ):
                result.append(issue)

        return result


# 全局实例
regulatory_kb: RegulatoryKB = RegulatoryKB()


def retrieve_regulatory_basis(question_type: str) -> str:
    """
    依据检索函数（简化版）

    Args:
        question_type: 问题类型

    Returns:
        相关监管条款
    """
    return regulatory_kb.get_regulation_basis(question_type, question_type)


def get_inspection_categories() -> list[str]:
    """获取检查类别列表"""
    categories = set()
    for issue in RegulatoryKB().common_issues:
        categories.add(issue["category"])
    return sorted(list(categories))


def get_inspection_subcategories(category: str) -> list[str]:
    """获取指定类别的子类别"""
    subcategories = set()
    for issue in RegulatoryKB().common_issues:
        if issue["category"] == category:
            subcategories.add(issue["issue_type"])
    return sorted(list(subcategories))
