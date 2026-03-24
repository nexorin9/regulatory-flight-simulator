"""
Report Generator
实现检查报告的生成和导出功能
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from models import InspectionReport, Question


class ReportGenerator:
    """报告生成器类"""

    def __init__(self):
        self.project_root = Path(__file__).parent.parent.parent

    def generate_markdown_report(self, report: InspectionReport) -> str:
        """
        生成 Markdown 格式的报告

        Args:
            report: 检查报告对象

        Returns:
            Markdown 格式的报告内容
        """
        lines = []

        # 报告头
        lines.append("# 飞行检查报告")
        lines.append("")
        lines.append(f"**报告编号**: {report.report_id}")
        lines.append(f"**医院名称**: {report.hospital_name}")
        lines.append(f"**检查日期**: {report.inspection_date.strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(f"**检查官**: {report.inspector}")
        lines.append("")

        # 风险总结
        lines.append("## 风险总结")
        lines.append("")
        lines.append(f"**总体风险评分**: {report.overall_risk_score}/100")
        lines.append(f"**风险等级**: {self._get_risk_level_desc(report.overall_risk_score)}")
        lines.append(f"**问题总数**: {len(report.questions)}")
        lines.append("")

        # 风险等级分布
        risk_distribution = self._count_risk_distribution(report.questions)
        lines.append("### 风险等级分布")
        lines.append("")
        lines.append(f"- 严重风险: {risk_distribution['CRITICAL']}")
        lines.append(f"- 高风险: {risk_distribution['HIGH']}")
        lines.append(f"- 中风险: {risk_distribution['MEDIUM']}")
        lines.append(f"- 低风险: {risk_distribution['LOW']}")
        lines.append("")

        # 详细问题列表
        if report.questions:
            lines.append("## 问题列表")
            lines.append("")

            for i, q in enumerate(report.questions, 1):
                lines.append(f"### {i}. {q.question_id} - {q.risk_level.value}")
                lines.append("")
                lines.append(f"**问题内容**: {q.question_text}")
                lines.append("")
                lines.append(f"**问题依据**: {q.regulation_basis}")
                if q.context:
                    lines.append(f"**上下文**: {q.context}")
                if q.category:
                    lines.append(f"**问题类别**: {q.category}")
                lines.append("")

        # 整改建议
        if report.recommendations:
            lines.append("## 整改建议")
            lines.append("")
            for i, rec in enumerate(report.recommendations, 1):
                lines.append(f"{i}. {rec}")
            lines.append("")

        # 报告生成时间
        lines.append("---")
        lines.append("")
        lines.append(f"*报告生成时间: {report.generated_at.strftime('%Y-%m-%d %H:%M:%S')}*")

        return "\n".join(lines)

    def generate_json_report(self, report: InspectionReport) -> str:
        """
        生成 JSON 格式的报告

        Args:
            report: 检查报告对象

        Returns:
            JSON 格式的报告内容
        """
        report_dict = {
            "report_id": report.report_id,
            "hospital_name": report.hospital_name,
            "inspection_date": report.inspection_date.isoformat(),
            "inspector": report.inspector,
            "overall_risk_score": report.overall_risk_score,
            "risk_level": self._get_risk_level_desc(report.overall_risk_score),
            "question_count": len(report.questions),
            "questions": [q.model_dump() for q in report.questions],
            "recommendations": report.recommendations,
            "generated_at": report.generated_at.isoformat(),
        }

        return json.dumps(report_dict, ensure_ascii=False, indent=2)

    def generate_html_report(self, report: InspectionReport) -> str:
        """
        生成 HTML 格式的报告

        Args:
            report: 检查报告对象

        Returns:
            HTML 格式的报告内容
        """
        risk_level = self._get_risk_level_desc(report.overall_risk_score)
        risk_color = self._get_risk_color(report.overall_risk_score)

        # 生成问题 HTML
        questions_html = ""
        for i, q in enumerate(report.questions, 1):
            questions_html += f"""
            <div class="question-item">
                <h3>{i}. {q.question_id} - <span class="risk-badge risk-{q.risk_level.value}">{q.risk_level.value}</span></h3>
                <p><strong>问题内容:</strong> {q.question_text}</p>
                <p><strong>问题依据:</strong> {q.regulation_basis}</p>
                {'<p><strong>上下文:</strong> ' + q.context + '</p>' if q.context else ''}
                {'<p><strong>问题类别:</strong> ' + q.category + '</p>' if q.category else ''}
            </div>
            """

        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>飞行检查报告 - {report.hospital_name}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            max-width: 900px;
            margin: 0 auto;
            padding: 40px 20px;
            background: #f5f5f5;
        }}
        .report-header {{
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }}
        .report-header h1 {{
            color: #333;
            margin-bottom: 20px;
            font-size: 28px;
        }}
        .header-row {{
            display: flex;
            flex-wrap: wrap;
            gap: 20px;
        }}
        .header-item {{
            flex: 1;
            min-width: 200px;
        }}
        .header-label {{
            color: #666;
            font-size: 14px;
            margin-bottom: 4px;
        }}
        .header-value {{
            color: #333;
            font-size: 16px;
            font-weight: 500;
        }}
        .risk-summary {{
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            margin-bottom: 30px;
            text-align: center;
        }}
        .risk-score {{
            font-size: 48px;
            font-weight: bold;
            color: {risk_color};
        }}
        .risk-label {{
            font-size: 18px;
            color: #666;
            margin-top: 10px;
        }}
        .risk-distribution {{
            display: flex;
            justify-content: center;
            gap: 30px;
            margin-top: 20px;
        }}
        .distribution-item {{
            text-align: center;
        }}
        .distribution-value {{
            font-size: 24px;
            font-weight: bold;
            color: #333;
        }}
        .distribution-label {{
            font-size: 14px;
            color: #666;
        }}
        .questions-section {{
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }}
        .questions-section h2 {{
            color: #333;
            margin-bottom: 20px;
            font-size: 22px;
        }}
        .question-item {{
            border-left: 4px solid #ddd;
            padding: 15px 20px;
            margin-bottom: 20px;
            background: #fafafa;
        }}
        .question-item h3 {{
            color: #333;
            font-size: 16px;
            margin-bottom: 10px;
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        .risk-badge {{
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 12px;
            font-weight: 500;
        }}
        .risk-badge.risk-严重风险 {{
            background: #fee2e2;
            color: #dc2626;
        }}
        .risk-badge.risk-高风险 {{
            background: #fef3c7;
            color: #d97706;
        }}
        .risk-badge.risk-中风险 {{
            background: #dbeafe;
            color: #2563eb;
        }}
        .risk-badge.risk-低风险 {{
            background: #d1fae5;
            color: #059669;
        }}
        .question-content {{
            color: #666;
            line-height: 1.6;
        }}
        .question-detail {{
            margin-top: 10px;
            font-size: 14px;
            color: #999;
        }}
        .recommendations-section {{
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .recommendations-section h2 {{
            color: #333;
            margin-bottom: 20px;
            font-size: 22px;
        }}
        .recommendation {{
            padding: 12px 15px;
            margin-bottom: 10px;
            background: #f3f4f6;
            border-radius: 4px;
            line-height: 1.6;
        }}
        .footer {{
            text-align: center;
            color: #999;
            font-size: 14px;
            margin-top: 40px;
        }}
        .watermark {{
            position: fixed;
            bottom: 20px;
            right: 20px;
            color: #eee;
            font-size: 48px;
            font-weight: bold;
            transform: rotate(-45deg);
            pointer-events: none;
        }}
    </style>
</head>
<body>
    <div class="report-header">
        <h1>飞行检查报告</h1>
        <div class="header-row">
            <div class="header-item">
                <div class="header-label">报告编号</div>
                <div class="header-value">{report.report_id}</div>
            </div>
            <div class="header-item">
                <div class="header-label">医院名称</div>
                <div class="header-value">{report.hospital_name}</div>
            </div>
            <div class="header-item">
                <div class="header-label">检查日期</div>
                <div class="header-value">{report.inspection_date.strftime('%Y-%m-%d %H:%M:%S')}</div>
            </div>
            <div class="header-item">
                <div class="header-label">检查官</div>
                <div class="header-value">{report.inspector}</div>
            </div>
        </div>
    </div>

    <div class="risk-summary">
        <div class="risk-score">{report.overall_risk_score}</div>
        <div class="risk-label">总体风险评分（满分100分）</div>
        <div class="risk-label" style="color: {risk_color}; font-weight: bold;">{risk_level}</div>
        <div class="risk-distribution">
            <div class="distribution-item">
                <div class="distribution-value" style="color: #dc2626;">{len([q for q in report.questions if q.risk_level.value == '严重风险'])}</div>
                <div class="distribution-label">严重风险</div>
            </div>
            <div class="distribution-item">
                <div class="distribution-value" style="color: #d97706;">{len([q for q in report.questions if q.risk_level.value == '高风险'])}</div>
                <div class="distribution-label">高风险</div>
            </div>
            <div class="distribution-item">
                <div class="distribution-value" style="color: #2563eb;">{len([q for q in report.questions if q.risk_level.value == '中风险'])}</div>
                <div class="distribution-label">中风险</div>
            </div>
            <div class="distribution-item">
                <div class="distribution-value" style="color: #059669;">{len([q for q in report.questions if q.risk_level.value == '低风险'])}</div>
                <div class="distribution-label">低风险</div>
            </div>
        </div>
    </div>

    <div class="questions-section">
        <h2>问题列表（共 {len(report.questions)} 个）</h2>
        {questions_html}
    </div>

    {f'<div class="recommendations-section"><h2>整改建议</h2><div class="recommendation">' + '</div><div class="recommendation">'.join(report.recommendations) + '</div></div>' if report.recommendations else ''}

    <div class="footer">
        报告生成时间: {report.generated_at.strftime('%Y-%m-%d %H:%M:%S')} | Regulatory Flight Simulator v0.1.0
    </div>

    <div class="watermark">草案</div>
</body>
</html>"""

        return html

    def _get_risk_level_desc(self, score: float) -> str:
        """
        根据风险评分获取风险等级描述

        Args:
            score: 风险评分（0-100）

        Returns:
            风险等级描述
        """
        if score >= 80:
            return "严重风险"
        elif score >= 60:
            return "高风险"
        elif score >= 40:
            return "中风险"
        else:
            return "低风险"

    def _get_risk_color(self, score: float) -> str:
        """
        根据风险评分获取颜色

        Args:
            score: 风险评分（0-100）

        Returns:
            颜色代码
        """
        if score >= 80:
            return "#dc2626"
        elif score >= 60:
            return "#d97706"
        elif score >= 40:
            return "#2563eb"
        else:
            return "#059669"

    def _count_risk_distribution(self, questions: list[Question]) -> dict[str, int]:
        """
        统计风险等级分布

        Args:
            questions: 问题列表

        Returns:
            风险等级分布字典
        """
        distribution = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}

        for q in questions:
            risk_level = q.risk_level.value if hasattr(q.risk_level, "value") else q.risk_level

            if "严重" in risk_level or "CRITICAL" in risk_level:
                distribution["CRITICAL"] += 1
            elif "高风险" in risk_level or "HIGH" in risk_level:
                distribution["HIGH"] += 1
            elif "中风险" in risk_level or "MEDIUM" in risk_level:
                distribution["MEDIUM"] += 1
            else:
                distribution["LOW"] += 1

        return distribution


# 全局实例
report_generator: ReportGenerator = ReportGenerator()


def generate_markdown_report_api(report: InspectionReport) -> str:
    """生成 Markdown 报告（API版）"""
    return report_generator.generate_markdown_report(report)


def generate_json_report_api(report: InspectionReport) -> str:
    """生成 JSON 报告（API版）"""
    return report_generator.generate_json_report(report)


def generate_html_report_api(report: InspectionReport) -> str:
    """生成 HTML 报告（API版）"""
    return report_generator.generate_html_report(report)


def save_report(report: InspectionReport, output_path: str, format: str = "markdown") -> bool:
    """
    保存报告到文件

    Args:
        report: 检查报告对象
        output_path: 输出文件路径
        format: 格式（markdown/json/html）

    Returns:
        是否保存成功
    """
    try:
        # 确保目录存在
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        # 根据格式生成报告
        if format == "markdown":
            content = report_generator.generate_markdown_report(report)
        elif format == "json":
            content = report_generator.generate_json_report(report)
        elif format == "html":
            content = report_generator.generate_html_report(report)
        else:
            raise ValueError(f"不支持的格式: {format}")

        # 写入文件
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(content)

        return True

    except Exception as e:
        print(f"保存报告失败: {e}")
        return False
