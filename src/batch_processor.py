"""
Batch Processor
支持批量处理多个医院数据
"""

import os
from datetime import datetime
from pathlib import Path
from typing import Any, List, Optional

from data_loader import (
    generate_hospital_data_summary,
    load_excel,
    load_json,
    load_hospital_data_from_directory,
)
from models import InspectionReport
from report_generator import report_generator


class BatchProcessor:
    """批处理处理器类"""

    def __init__(self):
        self.results: List[dict[str, Any]] = []
        self.processed_count = 0
        self.failed_count = 0

    async def process_directory(
        self,
        directory: str,
        max_hospitals: Optional[int] = None,
    ) -> dict[str, Any]:
        """
        批量处理目录中的所有医院数据

        Args:
            directory: 目录路径
            max_hospitals: 最大处理医院数（None 表示全部）

        Returns:
            批处理结果
        """
        self.results = []
        self.processed_count = 0
        self.failed_count = 0

        # 加载目录中的所有数据
        try:
            data_list = load_hospital_data_from_directory(directory)
        except FileNotFoundError as e:
            return {"success": False, "error": str(e)}

        if max_hospitals:
            data_list = data_list[:max_hospitals]

        # 处理每个医院数据
        for hospital_data in data_list:
            try:
                # 生成数据摘要
                summary = generate_hospital_data_summary(hospital_data)

                # 导入问题引擎生成问题
                from question_engine import generate_initial_questions

                questions = await generate_initial_questions(summary)

                # 计算风险评分
                overall_risk_score = self._calculate_overall_risk(questions)

                # 生成建议
                recommendations = self._generate_recommendations(questions)

                # 构建报告
                report = InspectionReport(
                    report_id=f"REP{datetime.now().strftime('%Y%m%d%H%M%S')}",
                    hospital_name=hospital_data.get("basic_info", {}).get(
                        "hospital_name", "未知"
                    ),
                    inspection_date=datetime.now(),
                    questions=questions,
                    overall_risk_score=overall_risk_score,
                    recommendations=recommendations,
                )

                self.results.append(
                    {
                        "hospital_name": report.hospital_name,
                        "report_id": report.report_id,
                        "overall_risk_score": report.overall_risk_score,
                        "question_count": len(report.questions),
                        "status": "completed",
                    }
                )
                self.processed_count += 1

            except Exception as e:
                self.results.append(
                    {
                        "hospital_name": "未知",
                        "error": str(e),
                        "status": "failed",
                    }
                )
                self.failed_count += 1

        return {
            "success": True,
            "total": len(data_list),
            "processed": self.processed_count,
            "failed": self.failed_count,
            "results": self.results,
        }

    def generate_batch_report(self, output_path: str) -> bool:
        """
        生成批处理报告

        Args:
            output_path: 输出文件路径

        Returns:
            是否成功
        """
        try:
            # 生成 Markdown 报告
            lines = ["# 批量检查报告", ""]
            lines.append(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            lines.append("")
            lines.append("## 概述")
            lines.append("")
            lines.append(f"- **处理医院数**: {self.processed_count}")
            lines.append(f"- **失败医院数**: {self.failed_count}")
            lines.append(f"- **总医院数**: {len(self.results)}")
            lines.append("")

            # 风险分布
            risk_scores = [
                r["overall_risk_score"]
                for r in self.results
                if r.get("status") == "completed"
            ]
            if risk_scores:
                avg_risk = sum(risk_scores) / len(risk_scores)
                lines.append(f"- **平均风险评分**: {avg_risk:.1f}")
                lines.append("")

                # 严重风险医院
                high_risk = [r for r in self.results if r.get("overall_risk_score", 0) >= 80]
                if high_risk:
                    lines.append("## 高风险医院")
                    lines.append("")
                    for r in high_risk:
                        lines.append(f"- {r['hospital_name']}: {r['overall_risk_score']}分")
                    lines.append("")

            # 详细结果
            lines.append("## 详细结果")
            lines.append("")

            for result in self.results:
                if result["status"] == "completed":
                    lines.append(f"### {result['hospital_name']}")
                    lines.append("")
                    lines.append(f"- 报告ID: {result['report_id']}")
                    lines.append(f"- 风险评分: {result['overall_risk_score']}")
                    lines.append(f"- 问题数: {result['question_count']}")
                    lines.append("")
                else:
                    lines.append(f"### {result['hospital_name']} (失败)")
                    lines.append("")
                    lines.append(f"- 错误: {result.get('error', '未知错误')}")
                    lines.append("")

            # 写入文件
            with open(output_path, "w", encoding="utf-8") as f:
                f.write("\n".join(lines))

            return True

        except Exception as e:
            print(f"生成批量报告失败: {e}")
            return False

    def _calculate_overall_risk(self, questions: list) -> float:
        """计算总体风险评分"""
        if not questions:
            return 0.0

        risk_scores = {
            "低风险": 20,
            "中风险": 50,
            "高风险": 80,
            "严重风险": 100,
        }

        total_score = 0
        for q in questions:
            risk_level = q.get("risk_level", "中风险")
            total_score += risk_scores.get(risk_level, 50)

        return round(total_score / len(questions), 1)

    def _generate_recommendations(self, questions: list[dict[str, Any]]) -> list[str]:
        """生成整改建议"""
        recommendations: list[str] = []
        categories: dict[str, list[dict[str, Any]]] = {}

        for q in questions:
            category = q.get("category", "未知")
            if category not in categories:
                categories[category] = []
            categories[category].append(q)

        if "医保结算" in categories:
            recommendations.append("加强医保结算管理")

        if "药品管理" in categories:
            recommendations.append("规范药品管理")

        if "病历质量" in categories:
            recommendations.append("提高病历书写质量")

        return recommendations


# 全局实例
batch_processor: BatchProcessor = BatchProcessor()


async def process_directory_api(
    directory: str, max_hospitals: Optional[int] = None
) -> dict[str, Any]:
    """批处理目录（API版）"""
    processor = BatchProcessor()
    return await processor.process_directory(directory, max_hospitals)


def generate_batch_report_api(output_path: str) -> bool:
    """生成批量报告（API版）"""
    return batch_processor.generate_batch_report(output_path)
