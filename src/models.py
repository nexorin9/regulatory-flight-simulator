"""
Data Models Definition
定义医院数据输入和检查报告输出的 Pydantic 模型
"""

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class RiskLevel(str, Enum):
    """风险等级枚举"""

    LOW = "低风险"
    MEDIUM = "中风险"
    HIGH = "高风险"
    CRITICAL = "严重风险"


class HospitalBasicInfo(BaseModel):
    """医院基本信息"""

    hospital_name: str = Field(..., description="医院名称")
    hospital_level: str = Field(..., description="医院等级（如：三级甲等）")
    hospital_type: str = Field(..., description="医院类型（如：公立/私立）")
    bed_count: int = Field(..., description="开放床位数")
    annual_inpatient_days: int = Field(..., description="年住院床日数")
    annual_outpatient_visits: int = Field(..., description="年门诊人次")
    annual_inpatient_discharges: int = Field(..., description="年出院人次")


class HISData(BaseModel):
    """HIS 系统数据"""

    department_list: list[dict[str, Any]] = Field(default_factory=list, description="科室列表")
    doctor_list: list[dict[str, Any]] = Field(default_factory=list, description="医生列表")
    charge_item_list: list[dict[str, Any]] = Field(default_factory=list, description="收费项目列表")
    prescription_list: list[dict[str, Any]] = Field(default_factory=list, description="处方列表")
    registration_list: list[dict[str, Any]] = Field(default_factory=list, description="挂号数据")


class QualityControlData(BaseModel):
    """质控数据"""

    medical_record_quality_score: float = Field(
        ..., description="病历质控评分（0-100）"
    )
    core_system_execution_rate: float = Field(
        ..., description="核心制度执行率（%）"
    )
    complication_rate: float = Field(..., description="并发症发生率（%）")
    mortality_rate: float = Field(..., description="死亡率（%）")
    qc_indicators: dict[str, Any] = Field(default_factory=dict, description="质控指标")


class InsuranceData(BaseModel):
    """医保数据"""

    total_medical_expenses: float = Field(..., description="总医疗费用")
    insurance_expenses_by_type: dict[str, float] = Field(
        default_factory=dict, description="按医保类型分类的费用"
    )
    drg_dip_cases: list[dict[str, Any]] = Field(
        default_factory=list, description="DRG/DIP 病例列表"
    )
    insurance_ratio: float = Field(..., description="医保结算比例")
    overruns_list: list[dict[str, Any]] = Field(
        default_factory=list, description="超支病例列表"
    )


class HospitalData(BaseModel):
    """完整医院数据模型"""

    basic_info: HospitalBasicInfo = Field(..., description="医院基本信息")
    his_data: HISData = Field(..., description="HIS 系统数据")
    qc_data: QualityControlData = Field(..., description="质控数据")
    insurance_data: InsuranceData = Field(..., description="医保数据")
    metadata: dict[str, Any] = Field(
        default_factory=dict, description="元数据（数据时间、来源等）"
    )


class Question(BaseModel):
    """检查问题模型"""

    question_id: str = Field(..., description="问题编号")
    question_text: str = Field(..., description="问题内容")
    regulation_basis: str = Field(..., description="问题依据（法规/条款）")
    risk_level: RiskLevel = Field(..., description="风险等级")
    context: str = Field(default="", description="问题上下文（如何发现的）")
    category: str = Field(default="", description="问题类别（如：药品管理、医保结算）")


class Answer(BaseModel):
    """回答模型"""

    question_id: str = Field(..., description="对应问题编号")
    answer_text: str = Field(..., description="回答内容")
    provided_documents: list[str] = Field(
        default_factory=list, description="提供的证明材料"
    )
    timestamp: datetime = Field(default_factory=datetime.now, description="回答时间")


class InspectionReport(BaseModel):
    """检查报告模型"""

    report_id: str = Field(..., description="报告编号")
    hospital_name: str = Field(..., description="医院名称")
    inspection_date: datetime = Field(..., description="检查日期")
    inspector: str = Field(default="Regulatory Inspector", description="检查官名称")

    questions: list[Question] = Field(default_factory=list, description="问题列表")
    answers: list[Answer] = Field(default_factory=list, description="回答列表")

    overall_risk_score: float = Field(
        ..., description="总体风险评分（0-100）"
    )
    risk_summary: str = Field(default="", description="风险总结")

    recommendations: list[str] = Field(
        default_factory=list, description="整改建议"
    )

    generated_at: datetime = Field(default_factory=datetime.now, description="报告生成时间")


class FollowupQuestion(BaseModel):
    """追问问题模型"""

    source_question_id: str = Field(..., description="来源问题编号")
    followup_question_text: str = Field(..., description="追问问题内容")
    followup_reason: str = Field(..., description="追问原因")
    regulation_basis: str = Field(..., description="依据条款")


class InspectionSession(BaseModel):
    """检查会话模型"""

    session_id: str = Field(..., description="会话编号")
    hospital_data: HospitalData = Field(..., description="医院数据")
    current_question_index: int = Field(default=0, description="当前问题索引")
    questions: list[Question] = Field(default_factory=list, description="问题列表")
    answers: list[Answer] = Field(default_factory=list, description="回答列表")
    followup_questions: list[FollowupQuestion] = Field(
        default_factory=list, description="追问列表"
    )
    created_at: datetime = Field(default_factory=datetime.now, description="创建时间")
    last_updated: datetime = Field(default_factory=datetime.now, description="最后更新时间")
