"""
Export Module
实现检查报告的 PDF 和 Word 导出功能
"""

import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Optional, Union

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    Table,
    TableStyle,
    Paragraph,
    Spacer,
    PageBreak,
    SimpleDocTemplate,
)
from models import InspectionReport, Question, RiskLevel
from report_generator import ReportGenerator


def _normalize_report(report: Any) -> InspectionReport:
    """
    将字典或 InspectionReport 对象转换为 InspectionReport 对象

    Args:
        report: 报告对象（字典或 InspectionReport）

    Returns:
        InspectionReport 对象
    """
    if isinstance(report, InspectionReport):
        return report

    # 假设是字典格式
    if isinstance(report, dict):
        # 将字典转换为 InspectionReport
        questions_data = report.get("questions", [])

        # 转换问题列表
        questions = []
        for q_data in questions_data:
            q = Question(
                question_id=q_data.get("question_id", "Q001"),
                question_text=q_data.get("question_text", ""),
                regulation_basis=q_data.get("regulation_basis", ""),
                risk_level=q_data.get("risk_level", "MEDIUM"),
                context=q_data.get("context", ""),
                category=q_data.get("category", ""),
            )
            questions.append(q)

        # 解析日期
        inspection_date_str = report.get("inspection_date", datetime.now().isoformat())
        if isinstance(inspection_date_str, str):
            inspection_date = datetime.fromisoformat(inspection_date_str.replace("Z", "+00:00").replace("+00:00", ""))
        else:
            inspection_date = inspection_date_str

        return InspectionReport(
            report_id=report.get("report_id", "IR-001"),
            hospital_name=report.get("hospital_name", "未知医院"),
            inspection_date=inspection_date,
            inspector="飞行检查官",
            overall_risk_score=report.get("overall_risk_score", 0),
            questions=questions,
            recommendations=report.get("recommendations", []),
            generated_at=datetime.now(),
        )

    raise TypeError(f"不支持的报告类型: {type(report)}")


class PDFGenerator:
    """PDF 报告生成器"""

    def __init__(self):
        self.report_gen = ReportGenerator()
        self.styles = getSampleStyleSheet()
        self.custom_styles = self._create_custom_styles()

    def _create_custom_styles(self) -> dict:
        """创建自定义样式"""
        custom_styles = {}

        # 标题样式
        custom_styles["title"] = ParagraphStyle(
            "Title",
            parent=self.styles["Heading1"],
            fontSize=18,
            textColor=colors.HexColor("#333333"),
            spaceAfter=20,
        )

        custom_styles["subtitle"] = ParagraphStyle(
            "Subtitle",
            parent=self.styles["Heading2"],
            fontSize=14,
            textColor=colors.HexColor("#666666"),
            spaceAfter=12,
        )

        custom_styles["heading3"] = ParagraphStyle(
            "Heading3",
            parent=self.styles["Heading3"],
            fontSize=12,
            textColor=colors.HexColor("#333333"),
            spaceAfter=8,
        )

        custom_styles["risk_CRITICAL"] = ParagraphStyle(
            "RiskCritical",
            parent=self.styles["Normal"],
            textColor=colors.HexColor("#dc2626"),
            fontWeight="bold",
        )

        custom_styles["risk_HIGH"] = ParagraphStyle(
            "RiskHigh",
            parent=self.styles["Normal"],
            textColor=colors.HexColor("#d97706"),
            fontWeight="bold",
        )

        custom_styles["risk_MEDIUM"] = ParagraphStyle(
            "RiskMedium",
            parent=self.styles["Normal"],
            textColor=colors.HexColor("#2563eb"),
            fontWeight="bold",
        )

        custom_styles["risk_LOW"] = ParagraphStyle(
            "RiskLow",
            parent=self.styles["Normal"],
            textColor=colors.HexColor("#059669"),
            fontWeight="bold",
        )

        return custom_styles

    def _get_risk_style(self, risk_level: str) -> ParagraphStyle:
        """根据风险等级获取样式"""
        risk_lower = risk_level.lower()
        if "严重" in risk_lower or "critical" in risk_lower:
            return self.custom_styles["risk_CRITICAL"]
        elif "高风险" in risk_lower or "high" in risk_lower:
            return self.custom_styles["risk_HIGH"]
        elif "中风险" in risk_lower or "medium" in risk_lower:
            return self.custom_styles["risk_MEDIUM"]
        else:
            return self.custom_styles["risk_LOW"]

    def _get_risk_color(self, risk_level: str) -> colors.Color:
        """根据风险等级获取颜色"""
        risk_lower = risk_level.lower()
        if "严重" in risk_lower or "critical" in risk_lower:
            return colors.HexColor("#dc2626")
        elif "高风险" in risk_lower or "high" in risk_lower:
            return colors.HexColor("#d97706")
        elif "中风险" in risk_lower or "medium" in risk_lower:
            return colors.HexColor("#2563eb")
        else:
            return colors.HexColor("#059669")

    def _build_question_table(self, question: Question) -> Table:
        """构建问题表格"""
        risk_text = question.risk_level.value if hasattr(question.risk_level, "value") else str(question.risk_level)
        data = [
            [
                Paragraph(f"<b>问题 {question.question_id}</b>", self.custom_styles["heading3"]),
                Paragraph(risk_text, self._get_risk_style(risk_text)),
            ],
            [Paragraph(f"<b>问题内容:</b><br/>{question.question_text}", self.styles["Normal"])],
            [Paragraph(f"<b>问题依据:</b><br/>{question.regulation_basis}", self.styles["Normal"])],
        ]

        if question.context:
            data.append([Paragraph(f"<b>上下文:</b><br/>{question.context}", self.styles["Normal"])])

        if question.category:
            data.append([Paragraph(f"<b>问题类别:</b><br/>{question.category}", self.styles["Normal"])])

        table = Table(data, colWidths=[16 * cm, 4 * cm])
        table.setStyle(TableStyle([
            ("BOX", (0, 0), (-1, -1), 1, colors.grey),
            ("BACKGROUND", (0, 0), (-1, 0), colors.whitesmoke),
            ("PADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 10),
        ]))

        return table

    def generate_pdf(self, report: InspectionReport, output_path: str) -> bool:
        """
        生成 PDF 报告

        Args:
            report: 检查报告对象
            output_path: 输出文件路径

        Returns:
            是否生成成功
        """
        try:
            # 确保目录存在
            output_file = Path(output_path)
            output_file.parent.mkdir(parents=True, exist_ok=True)

            # 创建 PDF 文档
            doc = SimpleDocTemplate(
                output_path,
                pagesize=A4,
                rightMargin=2 * cm,
                leftMargin=2 * cm,
                topMargin=2 * cm,
                bottomMargin=2 * cm,
            )

            elements = []

            # 报告标题
            elements.append(Paragraph("飞行检查报告", self.custom_styles["title"]))
            elements.append(Spacer(1, 0.5 * cm))

            # 报告信息表格
            info_data = [
                ["报告编号", report.report_id, "医院名称", report.hospital_name],
                ["检查日期", report.inspection_date.strftime("%Y-%m-%d %H:%M:%S"), "检查官", report.inspector],
            ]

            info_table = Table(info_data, colWidths=[3 * cm, 5 * cm, 3 * cm, 7 * cm])
            info_table.setStyle(TableStyle([
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]))
            elements.append(info_table)

            elements.append(Spacer(1, 1 * cm))

            # 风险总结
            elements.append(Paragraph("风险总结", self.custom_styles["subtitle"]))
            elements.append(Spacer(1, 0.3 * cm))

            risk_summary_data = [
                ["总体风险评分", f"{report.overall_risk_score}/100", "风险等级", self.report_gen._get_risk_level_desc(report.overall_risk_score)],
            ]

            risk_table = Table(risk_summary_data, colWidths=[4 * cm, 4 * cm, 3 * cm, 5 * cm])
            risk_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (0, 0), colors.whitesmoke),
                ("BACKGROUND", (2, 0), (2, 0), colors.whitesmoke),
            ]))
            elements.append(risk_table)

            elements.append(Spacer(1, 0.5 * cm))

            # 问题列表
            elements.append(Paragraph("问题列表", self.custom_styles["subtitle"]))
            elements.append(Spacer(1, 0.3 * cm))

            for i, q in enumerate(report.questions, 1):
                elements.append(self._build_question_table(q))
                if i < len(report.questions):
                    elements.append(Spacer(1, 0.5 * cm))

            # 整改建议
            if report.recommendations:
                elements.append(PageBreak())
                elements.append(Paragraph("整改建议", self.custom_styles["subtitle"]))
                elements.append(Spacer(1, 0.3 * cm))

                for i, rec in enumerate(report.recommendations, 1):
                    elements.append(Paragraph(f"{i}. {rec}", self.styles["Normal"]))
                    elements.append(Spacer(1, 0.2 * cm))

            # 页脚
            def add_footer(canvas, doc):
                canvas.saveState()
                canvas.setFont("Helvetica", 9)
                canvas.setFillColor(colors.grey)
                canvas.drawString(2 * cm, 1 * cm, f"报告生成时间: {report.generated_at.strftime('%Y-%m-%d %H:%M:%S')} | Regulatory Flight Simulator v0.1.0")
                canvas.restoreState()

            doc.build(elements, onLaterPages=add_footer, onFirstPage=add_footer)

            return True

        except Exception as e:
            print(f"生成 PDF 失败: {e}")
            import traceback
            traceback.print_exc()
            return False


class WordGenerator:
    """Word 报告生成器"""

    def __init__(self):
        self.report_gen = ReportGenerator()

    def generate_word(self, report: InspectionReport, output_path: str) -> bool:
        """
        生成 Word 报告

        Args:
            report: 检查报告对象
            output_path: 输出文件路径

        Returns:
            是否生成成功
        """
        try:
            from docx import Document
            from docx.shared import Inches, Pt, RGBColor
            from docx.enum.text import WD_ALIGN_PARAGRAPH

            # 创建文档
            doc = Document()

            # 设置样式
            style = doc.styles["Normal"]
            style.font.name = "Times New Roman"
            style.font.size = Pt(11)

            # 添加标题
            title = doc.add_heading("飞行检查报告", 0)
            title.alignment = WD_ALIGN_PARAGRAPH.CENTER

            # 添加报告信息
            doc.add_paragraph("")
            info_table = doc.add_table(rows=2, cols=4)
            info_table.style = "Table Grid"

            # 第一行
            cell = info_table.cell(0, 0)
            cell.text = "报告编号"
            cell.paragraphs[0].runs[0].bold = True

            cell = info_table.cell(0, 1)
            cell.text = report.report_id

            cell = info_table.cell(0, 2)
            cell.text = "医院名称"
            cell.paragraphs[0].runs[0].bold = True

            cell = info_table.cell(0, 3)
            cell.text = report.hospital_name

            # 第二行
            info_table.cell(1, 0).text = "检查日期"
            info_table.cell(1, 0).paragraphs[0].runs[0].bold = True

            info_table.cell(1, 1).text = report.inspection_date.strftime("%Y-%m-%d %H:%M:%S")

            info_table.cell(1, 2).text = "检查官"
            info_table.cell(1, 2).paragraphs[0].runs[0].bold = True

            info_table.cell(1, 3).text = report.inspector

            # 添加风险总结
            doc.add_paragraph("")
            doc.add_heading("风险总结", 2)

            risk_summary = doc.add_paragraph()
            risk_level_desc = self.report_gen._get_risk_level_desc(report.overall_risk_score)

            risk_summary.add_run(f"总体风险评分: {report.overall_risk_score}/100\n")
            risk_summary.add_run(f"风险等级: {risk_level_desc}\n")
            risk_summary.add_run(f"问题总数: {len(report.questions)}")

            # 根据风险等级设置颜色（使用粗体表示）
            if report.overall_risk_score >= 80:
                risk_summary.runs[-1].bold = True
                risk_summary.runs[-1].font.color.rgb = RGBColor(220, 38, 38)
            elif report.overall_risk_score >= 60:
                risk_summary.runs[-1].bold = True
                risk_summary.runs[-1].font.color.rgb = RGBColor(217, 119, 6)

            # 添加问题列表
            doc.add_paragraph("")
            doc.add_heading("问题列表", 2)

            for i, q in enumerate(report.questions, 1):
                # 问题标题
                risk_text = q.risk_level.value if hasattr(q.risk_level, "value") else str(q.risk_level)
                heading = doc.add_heading("", 3)
                run = heading.add_run(f"问题 {q.question_id} - {risk_text}")
                run.bold = True

                # 根据风险等级设置颜色
                risk_level_str = risk_text.lower()
                if "严重" in risk_level_str or "critical" in risk_level_str:
                    run.font.color.rgb = RGBColor(220, 38, 38)
                elif "高风险" in risk_level_str or "high" in risk_level_str:
                    run.font.color.rgb = RGBColor(217, 119, 6)
                elif "中风险" in risk_level_str or "medium" in risk_level_str:
                    run.font.color.rgb = RGBColor(37, 99, 235)
                else:
                    run.font.color.rgb = RGBColor(5, 150, 105)

                # 问题内容
                doc.add_paragraph(f"问题内容: {q.question_text}", style="List Bullet")
                doc.add_paragraph(f"问题依据: {q.regulation_basis}", style="List Bullet")

                if q.context:
                    doc.add_paragraph(f"上下文: {q.context}", style="List Bullet")

                if q.category:
                    doc.add_paragraph(f"问题类别: {q.category}", style="List Bullet")

                doc.add_paragraph("")

            # 添加整改建议
            if report.recommendations:
                doc.add_paragraph("")
                doc.add_heading("整改建议", 2)

                for i, rec in enumerate(report.recommendations, 1):
                    doc.add_paragraph(f"{i}. {rec}", style="List Bullet")

            # 添加页脚
            footer_section = doc.sections[0]
            footer = footer_section.footer
            footer_paragraph = footer.paragraphs[0]
            footer_paragraph.text = f"报告生成时间: {report.generated_at.strftime('%Y-%m-%d %H:%M:%S')} | Regulatory Flight Simulator v0.1.0"
            footer_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

            # 保存文档
            output_file = Path(output_path)
            output_file.parent.mkdir(parents=True, exist_ok=True)

            doc.save(output_path)

            return True

        except Exception as e:
            print(f"生成 Word 失败: {e}")
            import traceback
            traceback.print_exc()
            return False


def export_report(report: Union[InspectionReport, dict], output_path: str, format: str = "pdf") -> bool:
    """
    导出报告到指定格式

    Args:
        report: 检查报告对象（InspectionReport 或字典）
        output_path: 输出文件路径
        format: 导出格式（pdf/word）

    Returns:
        是否导出成功
    """
    # 规范化报告对象
    normalized_report = _normalize_report(report)

    output_path = Path(output_path)

    # 根据格式自动添加扩展名
    if format == "pdf" and output_path.suffix.lower() != ".pdf":
        output_path = output_path.with_suffix(".pdf")
    elif format == "word" and output_path.suffix.lower() not in (".docx", ".doc"):
        output_path = output_path.with_suffix(".docx")

    format = format.lower()

    if format == "pdf":
        generator = PDFGenerator()
        return generator.generate_pdf(normalized_report, str(output_path))
    elif format == "word":
        generator = WordGenerator()
        return generator.generate_word(normalized_report, str(output_path))
    else:
        raise ValueError(f"不支持的导出格式: {format}. 支持的格式: pdf, word")


def export_markdown(report: Union[InspectionReport, dict], output_path: str) -> bool:
    """
    导出为 Markdown 格式

    Args:
        report: 检查报告对象（InspectionReport 或字典）
        output_path: 输出文件路径

    Returns:
        是否导出成功
    """
    try:
        # 规范化报告对象
        normalized_report = _normalize_report(report)

        generator = ReportGenerator()
        content = generator.generate_markdown_report(normalized_report)

        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(content)

        return True
    except Exception as e:
        print(f"导出 Markdown 失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def export_html(report: Union[InspectionReport, dict], output_path: str) -> bool:
    """
    导出为 HTML 格式

    Args:
        report: 检查报告对象（InspectionReport 或字典）
        output_path: 输出文件路径

    Returns:
        是否导出成功
    """
    try:
        # 规范化报告对象
        normalized_report = _normalize_report(report)

        generator = ReportGenerator()
        content = generator.generate_html_report(normalized_report)

        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(content)

        return True
    except Exception as e:
        print(f"导出 HTML 失败: {e}")
        import traceback
        traceback.print_exc()
        return False


# 便捷函数
def generate_pdf_report(report: Union[InspectionReport, dict], output_path: str) -> bool:
    """生成 PDF 报告（便捷函数）"""
    return export_report(report, output_path, "pdf")


def generate_word_report(report: Union[InspectionReport, dict], output_path: str) -> bool:
    """生成 Word 报告（便捷函数）"""
    return export_report(report, output_path, "word")


def generate_html_report(report: Union[InspectionReport, dict], output_path: str) -> bool:
    """生成 HTML 报告（便捷函数）"""
    return export_html(report, output_path)


def generate_markdown_report(report: Union[InspectionReport, dict], output_path: str) -> bool:
    """生成 Markdown 报告（便捷函数）"""
    return export_markdown(report, output_path)


if __name__ == "__main__":
    # 测试导出功能
    import json
    from models import InspectionReport, Question, QuestionID, RiskLevel
    from datetime import datetime

    # 加载示例报告
    test_report_path = "data/test_report.json"

    if os.path.exists(test_report_path):
        with open(test_report_path, "r", encoding="utf-8") as f:
            report_data = json.load(f)

        # 转换为 InspectionReport 对象
        questions = []
        for q_data in report_data.get("questions", []):
            q = Question(
                question_id=QuestionID(q_data.get("question_id", "Q001")),
                question_text=q_data.get("question_text", ""),
                regulation_basis=q_data.get("regulation_basis", ""),
                risk_level=RiskLevel(q_data.get("risk_level", "MEDIUM")),
                context=q_data.get("context", ""),
                category=q_data.get("category", ""),
            )
            questions.append(q)

        report = InspectionReport(
            report_id=report_data.get("report_id", "IR-001"),
            hospital_name=report_data.get("hospital_name", "测试医院"),
            inspection_date=datetime.now(),
            inspector="飞行检查官",
            overall_risk_score=report_data.get("overall_risk_score", 0),
            questions=questions,
            recommendations=report_data.get("recommendations", []),
            generated_at=datetime.now(),
        )

        # 测试导出
        print("测试 PDF 导出...")
        if generate_pdf_report(report, "output/test_report.pdf"):
            print("PDF 导出成功!")
        else:
            print("PDF 导出失败!")

        print("\n测试 Word 导出...")
        if generate_word_report(report, "output/test_report.docx"):
            print("Word 导出成功!")
        else:
            print("Word 导出失败!")

    else:
        print(f"测试文件不存在: {test_report_path}")
        print("请先运行检查生成测试报告")
