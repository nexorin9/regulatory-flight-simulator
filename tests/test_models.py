"""
Unit Tests for Data Models
测试数据模型
"""

import pytest
import sys
from datetime import datetime
from pathlib import Path

# Add src directory to path for imports
_src_path = Path(__file__).parent.parent / "src"
if str(_src_path) not in sys.path:
    sys.path.insert(0, str(_src_path))

from models import (
    HospitalBasicInfo,
    HISData,
    QualityControlData,
    InsuranceData,
    HospitalData,
    Question,
    Answer,
    InspectionReport,
    RiskLevel,
)


class TestHospitalBasicInfo:
    """测试医院基本信息模型"""

    def test_valid_basic_info(self):
        """测试有效的医院基本信息"""
        info = HospitalBasicInfo(
            hospital_name="示例医院",
            hospital_level="三级甲等",
            hospital_type="公立",
            bed_count=1000,
            annual_inpatient_days=300000,
            annual_outpatient_visits=1000000,
            annual_inpatient_discharges=50000,
        )

        assert info.hospital_name == "示例医院"
        assert info.bed_count == 1000
        assert info.hospital_level == "三级甲等"

    def test_basic_info_required_fields(self):
        """测试必需字段"""
        with pytest.raises(ValueError):
            HospitalBasicInfo(
                hospital_name="示例医院",
                hospital_level="三级甲等",
                bed_count=1000,
            )


class TestQuestion:
    """测试问题模型"""

    def test_valid_question(self):
        """测试有效问题"""
        question = Question(
            question_id="Q001",
            question_text="是否存在未按照处方管理办法开具处方的情况？",
            regulation_basis="《处方管理办法》第X条",
            risk_level=RiskLevel.MEDIUM,
            context="在抽查近一个月的处方时发现",
            category="药品管理",
        )

        assert question.question_id == "Q001"
        assert question.risk_level == RiskLevel.MEDIUM
        assert "药品管理" in question.category

    def test_question_optional_fields(self):
        """测试可选字段"""
        question = Question(
            question_id="Q002",
            question_text="抗菌药物使用是否规范？",
            regulation_basis="《抗菌药物临床应用管理办法》第X条",
            risk_level=RiskLevel.HIGH,
        )

        assert question.context == ""
        assert question.category == ""


class TestInspectionReport:
    """测试检查报告模型"""

    def test_valid_report(self):
        """测试有效报告"""
        report = InspectionReport(
            report_id="REP20240115001",
            hospital_name="示例医院",
            inspection_date=datetime.now(),
            questions=[
                Question(
                    question_id="Q001",
                    question_text="问题1",
                    regulation_basis="依据1",
                    risk_level=RiskLevel.LOW,
                )
            ],
            recommendations=["建议1"],
            overall_risk_score=45.5,
        )

        assert report.report_id == "REP20240115001"
        assert len(report.questions) == 1
        assert report.overall_risk_score == 45.5

    def test_report_empty_questions(self):
        """测试空问题列表"""
        report = InspectionReport(
            report_id="REP001",
            hospital_name="示例医院",
            inspection_date=datetime.now(),
            questions=[],
            recommendations=[],
            overall_risk_score=0.0,
        )

        assert len(report.questions) == 0
        assert report.overall_risk_score == 0.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
