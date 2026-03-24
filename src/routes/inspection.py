"""
Inspection Routes
检查相关的 FastAPI 路由
"""

import sys
from datetime import datetime
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException

# Add src to path for imports
_src_path = Path(__file__).parent.parent
if str(_src_path) not in sys.path:
    sys.path.insert(0, str(_src_path))

from data_loader import generate_hospital_data_summary
from models import HospitalData, InspectionReport, Question
from risk_scoring import risk_scoring_system

router = APIRouter(prefix="/api/inspection", tags=["inspection"])


@router.post("/start")
async def start_inspection(hospital_data: HospitalData):
    """
    开始检查
    传入医院数据，生成初始检查问题
    """
    try:
        # 导入问题生成引擎
        from question_engine import generate_initial_questions

        # 生成数据摘要
        summary = generate_hospital_data_summary(hospital_data.model_dump())

        # 调用问题生成引擎
        questions = await generate_initial_questions(summary)

        # 使用 risk_scoring_system 计算总体风险评分
        overall_risk_score = risk_scoring_system.calculate_overall_risk(questions)

        # 使用 risk_scoring_system 生成整改建议
        recommendations = risk_scoring_system.generate_recommendations(questions)

        # 构建报告
        report = InspectionReport(
            report_id=f"REP{datetime.now().strftime('%Y%m%d%H%M%S')}",
            hospital_name=hospital_data.basic_info.hospital_name,
            inspection_date=datetime.now(),
            questions=questions,
            overall_risk_score=overall_risk_score,
            recommendations=recommendations,
        )

        return {
            "success": True,
            "report_id": report.report_id,
            "hospital_name": report.hospital_name,
            "question_count": len(report.questions),
            "overall_risk_score": report.overall_risk_score,
            "questions": [
                q.model_dump() for q in report.questions[:5]
            ],  # 只返回前5个问题
            "recommendations": report.recommendations,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/answer")
async def answer_question(
    report_id: str, question_id: str, answer: str
) -> dict[str, Any]:
    """
    回答问题
    根据回答生成追问或更新报告
    """
    try:
        from question_engine import generate_followup_questions

        # 模拟原始问题（实际应该从会话中获取）
        from models import Question, RiskLevel

        original_question = Question(
            question_id=question_id,
            question_text="MOCK QUESTION - 原始问题",
            regulation_basis="飞行检查通用标准",
            risk_level=RiskLevel.MEDIUM,
            context="模拟问题",
            category="通用问题",
        )

        # 生成追问
        followups = await generate_followup_questions(
            original_question, answer
        )

        return {
            "success": True,
            "report_id": report_id,
            "original_question_id": question_id,
            "followup_questions": [
                {"question_id": q.question_id, "question_text": q.question_text}
                for q in followups
            ],
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/report")
async def get_report(report_id: str) -> dict[str, Any]:
    """
    获取检查报告
    """
    try:
        # 这里需要从会话或存储中获取完整报告
        # 实际实现时需要结合 session_manager
        return {
            "success": True,
            "report_id": report_id,
            "status": "completed",
            # 返回示例数据
            "sample": True,
            "hospital_name": "示例医院",
            "inspection_date": datetime.now().isoformat(),
            "question_count": 20,
            "overall_risk_score": 65.5,
            "recommendations": [
                "加强医保结算管理",
                "规范药品管理",
            ],
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
