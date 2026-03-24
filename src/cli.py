"""
CLI Module
实现命令行接口，支持交互式检查对话
"""

import argparse
import asyncio
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from data_loader import (
    create_sample_hospital_data,
    generate_hospital_data_summary,
    load_excel,
    load_json,
    validate_hospital_data,
)

from config import app_config, get_logs_dir, get_project_root

# 导出功能
from export_module import (
    export_html,
    export_markdown,
    export_report,
    generate_pdf_report,
    generate_word_report,
)

# 全局变量存储检查会话
current_session: dict[str, Any] = {}


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description="Regulatory Flight Simulator - 卫健委飞行检查模拟器"
    )

    subparsers = parser.add_subparsers(dest="command", help="命令")

    # 检查命令
    check_parser = subparsers.add_parser("check", help="开始检查")
    check_parser.add_argument(
        "-f", "--file", type=str, help="医院数据文件路径（Excel 或 JSON）"
    )
    check_parser.add_argument(
        "-o", "--output", type=str, help="输出报告文件路径"
    )
    check_parser.add_argument(
        "-e", "--export", type=str, nargs="?", const="pdf", help="导出报告格式（pdf/word/html/md）"
    )
    check_parser.add_argument(
        "-s", "--silent", action="store_true", help="静默模式，不显示详细信息"
    )

    # 样本数据命令
    subparsers.add_parser(
        "sample", help="生成示例医院数据并保存到文件"
    )

    # 版本命令
    subparsers.add_parser("version", help="显示版本信息")

    return parser.parse_args()


def load_data_from_file(file_path: str) -> dict[str, Any]:
    """
    从文件加载医院数据

    Args:
        file_path: 文件路径

    Returns:
        医院数据字典
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"文件不存在: {file_path}")

    if file_path.endswith(".xlsx") or file_path.endswith(".xls"):
        data = load_excel(file_path)
    elif file_path.endswith(".json"):
        data = load_json(file_path)
    else:
        raise ValueError("只支持 .xlsx、.xls 或 .json 格式")

    return data


def validate_data(data: dict[str, Any]) -> tuple[bool, list[str]]:
    """
    验证医院数据

    Args:
        data: 医院数据字典

    Returns:
        (是否有效, 错误列表)
    """
    return validate_hospital_data(data)


def display_report(report: dict[str, Any], silent: bool = False) -> None:
    """
    在 CLI 中显示检查报告

    Args:
        report: 检查报告字典
        silent: 是否静默模式
    """
    if silent:
        # 简单输出
        print(f"\n检查完成")
        print(f"医院: {report.get('hospital_name', '未知')}")
        print(f"问题总数: {len(report.get('questions', []))}")
        print(f"总体风险评分: {report.get('overall_risk_score', 0)}")
        return

    # 详细输出
    print("\n" + "=" * 60)
    print("检查报告")
    print("=" * 60)

    print(f"\n医院名称: {report.get('hospital_name', '未知')}")
    print(f"检查日期: {report.get('inspection_date', '未知')}")

    # 风险总结
    print("\n" + "-" * 40)
    print("风险总结")
    print("-" * 40)
    print(f"总体风险评分: {report.get('overall_risk_score', 0)}/100")
    print(f"风险等级: {get_risk_level_desc(report.get('overall_risk_score', 0))}")
    print(f"问题总数: {len(report.get('questions', []))}")

    # 生成建议
    if report.get("recommendations"):
        print("\n整改建议:")
        for i, rec in enumerate(report["recommendations"], 1):
            print(f"{i}. {rec}")

    # 详细问题列表
    if report.get("questions"):
        print("\n" + "-" * 40)
        print("问题列表")
        print("-" * 40)

        for i, q in enumerate(report["questions"], 1):
            print(f"\n【问题 {i}】{q.get('question_id', '')}")
            print(f"风险等级: {q.get('risk_level', '未知')}")
            print(f"问题内容: {q.get('question_text', '无')}")
            print(f"问题依据: {q.get('regulation_basis', '无')}")
            if q.get("context"):
                print(f"上下文: {q.get('context')}")


def get_risk_level_desc(score: float) -> str:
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


def run_cli() -> None:
    """
    CLI 主函数
    """
    args = parse_args()

    if args.command == "version":
        print("Regulatory Flight Simulator v0.1.0")
        return

    if args.command == "sample":
        # 生成示例数据
        data = create_sample_hospital_data()
        output_path = "data/sample_data.json"
        os.makedirs("data", exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        print(f"示例数据已保存到: {output_path}")
        return

    if args.command == "check":
        # 开始检查
        try:
            # 加载数据
            if args.file:
                data = load_data_from_file(args.file)
                is_valid, errors = validate_data(data)

                if not is_valid:
                    print("数据验证失败:")
                    for error in errors:
                        print(f"  - {error}")
                    return
            else:
                print("使用示例数据进行检查...")
                data = create_sample_hospital_data()

            # 生成摘要
            summary = generate_hospital_data_summary(data)
            print(f"已加载医院数据: {summary[:200]}...")

            # 调用 LLM 生成问题（使用 asyncio.run 包装异步调用）
            print("\n正在生成检查问题...")

            # 导入问题引擎
            from question_engine import generate_initial_questions

            # 使用 asyncio.run 来运行异步函数
            questions = asyncio.run(generate_initial_questions(summary))

            # 构建报告
            report = {
                "hospital_name": data.get("basic_info", {}).get(
                    "hospital_name", "未知"
                ),
                "inspection_date": datetime.now().isoformat(),
                "questions": questions,
                "overall_risk_score": calculate_overall_risk(questions),
                "recommendations": generate_recommendations(questions),
            }

            # 显示报告
            display_report(report, args.silent)

            # 导出报告
            if args.export:
                export_format = args.export.lower()
                if args.output:
                    output_path = args.output
                else:
                    # 默认输出路径
                    default_dir = "output"
                    os.makedirs(default_dir, exist_ok=True)
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    output_path = f"{default_dir}/inspection_report_{timestamp}.{export_format}"

                # 根据格式导出
                if export_format == "pdf":
                    success = export_report(report, output_path, "pdf")
                elif export_format == "word":
                    success = export_report(report, output_path, "word")
                elif export_format == "html":
                    success = export_html(report, output_path)
                elif export_format == "md" or export_format == "markdown":
                    success = export_markdown(report, output_path)
                else:
                    print(f"不支持的导出格式: {export_format}")
                    print("支持的格式: pdf, word, html, markdown")
                    return

                if success:
                    print(f"\n报告已导出到: {output_path}")
                else:
                    print(f"导出报告失败: {output_path}")

            # 保存报告（JSON 格式）
            if args.output and not args.export:
                save_report(report, args.output)

        except FileNotFoundError as e:
            print(f"错误: {e}")
            sys.exit(1)
        except ValueError as e:
            print(f"错误: {e}")
            sys.exit(1)
        except Exception as e:
            print(f"未预期的错误: {e}")
            sys.exit(1)
    else:
        # 显示帮助
        parse_args()


def calculate_overall_risk(questions: list[dict]) -> float:
    """
    计算总体风险评分

    Args:
        questions: 问题列表

    Returns:
        风险评分（0-100）
    """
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


def generate_recommendations(questions: list[dict]) -> list[str]:
    """
    生成整改建议

    Args:
        questions: 问题列表

    Returns:
        建议列表
    """
    recommendations: list[str] = []

    # 根据问题类别生成建议
    categories: dict[str, list[dict[str, Any]]] = {}
    for q in questions:
        category = q.get("category", "未知")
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

    # 通用建议
    if len(questions) >= 5:
        recommendations.append(
            "建立定期自查机制，及时发现并整改潜在问题"
        )

    return recommendations


def save_report(report: dict[str, Any], output_path: str) -> None:
    """
    保存报告到文件

    Args:
        report: 检查报告字典
        output_path: 输出文件路径
    """
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"\n报告已保存到: {output_path}")


if __name__ == "__main__":
    run_cli()
