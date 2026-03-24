"""
Data Loader Module
实现医院数据加载功能，支持多种数据源
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

import pandas as pd


def load_excel(file_path: str) -> dict[str, Any]:
    """
    从 Excel 文件加载医院数据

    Args:
        file_path: Excel 文件路径

    Returns:
        医院数据字典
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"文件不存在: {file_path}")

    if not file_path.endswith((".xlsx", ".xls")):
        raise ValueError("只支持 .xlsx 或 .xls 格式")

    data = {}

    # 读取各个工作表
    excel_file = pd.ExcelFile(file_path)

    # 加载医院基本信息
    if "医院基本信息" in excel_file.sheet_names:
        df = pd.read_excel(file_path, sheet_name="医院基本信息", engine="openpyxl")
        data["basic_info"] = df.to_dict(orient="records")[0] if not df.empty else {}

    # 加载 HIS 数据
    if "HIS数据" in excel_file.sheet_names:
        df = pd.read_excel(file_path, sheet_name="HIS数据", engine="openpyxl")
        data["his_data"] = {
            "department_list": load_sheet_as_list(file_path, "HIS数据_科室"),
            "doctor_list": load_sheet_as_list(file_path, "HIS数据_医生"),
            "prescription_list": load_sheet_as_list(file_path, "HIS数据_处方"),
            "charge_item_list": load_sheet_as_list(file_path, "HIS数据_收费项目"),
        }

    # 加载质控数据
    if "质控数据" in excel_file.sheet_names:
        df = pd.read_excel(file_path, sheet_name="质控数据", engine="openpyxl")
        data["qc_data"] = df.to_dict(orient="records")[0] if not df.empty else {}

    # 加载医保数据
    if "医保数据" in excel_file.sheet_names:
        df = pd.read_excel(file_path, sheet_name="医保数据", engine="openpyxl")
        data["insurance_data"] = df.to_dict(orient="records")[0] if not df.empty else {}

    # 添加元数据
    data["metadata"] = {
        "source_file": file_path,
        "load_time": datetime.now().isoformat(),
        "file_size": os.path.getsize(file_path),
    }

    return data


def load_sheet_as_list(file_path: str, sheet_name: str) -> list[dict]:
    """读取工作表为列表"""
    if not os.path.exists(file_path):
        return []

    try:
        df = pd.read_excel(file_path, sheet_name=sheet_name, engine="openpyxl")
        return df.to_dict(orient="records")
    except Exception:
        return []


def load_json(file_path: str) -> dict[str, Any]:
    """
    从 JSON 文件加载医院数据

    Args:
        file_path: JSON 文件路径

    Returns:
        医院数据字典
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"文件不存在: {file_path}")

    if not file_path.endswith(".json"):
        raise ValueError("只支持 .json 格式")

    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # 添加元数据
    if "metadata" not in data:
        data["metadata"] = {
            "source_file": file_path,
            "load_time": datetime.now().isoformat(),
            "file_size": os.path.getsize(file_path),
        }

    return data


def validate_hospital_data(data: dict[str, Any]) -> tuple[bool, list[str]]:
    """
    验证医院数据的完整性

    Args:
        data: 医院数据字典

    Returns:
        (是否有效, 问题列表)
    """
    errors = []

    # 检查必需字段
    required_fields = ["basic_info", "his_data", "qc_data", "insurance_data"]

    for field in required_fields:
        if field not in data:
            errors.append(f"缺少必需字段: {field}")
        elif not isinstance(data[field], dict):
            errors.append(f"字段 {field} 应该是字典类型")

    # 检查医院基本信息
    if "basic_info" in data and isinstance(data["basic_info"], dict):
        basic_info = data["basic_info"]
        required_basic_fields = ["hospital_name", "hospital_level", "bed_count"]

        for field in required_basic_fields:
            if field not in basic_info or not basic_info[field]:
                errors.append(f"医院基本信息缺少: {field}")

        # 检查数据类型
        if "bed_count" in basic_info and not isinstance(basic_info["bed_count"], (int, float)):
            errors.append("bed_count 应该是数字类型")

    # 检查质控数据
    if "qc_data" in data and isinstance(data["qc_data"], dict):
        qc_data = data["qc_data"]
        required_qc_fields = ["medical_record_quality_score", "core_system_execution_rate"]

        for field in required_qc_fields:
            if field not in qc_data:
                errors.append(f"质控数据缺少: {field}")

    # 检查医保数据
    if "insurance_data" in data and isinstance(data["insurance_data"], dict):
        insurance_data = data["insurance_data"]
        required_insurance_fields = ["total_medical_expenses", "insurance_ratio"]

        for field in required_insurance_fields:
            if field not in insurance_data:
                errors.append(f"医保数据缺少: {field}")

    return len(errors) == 0, errors


def load_hospital_data_from_directory(directory: str) -> list[dict[str, Any]]:
    """
    从目录加载所有医院数据文件

    Args:
        directory: 目录路径

    Returns:
        数据列表
    """
    data_list = []

    if not os.path.exists(directory):
        raise FileNotFoundError(f"目录不存在: {directory}")

    # 查找所有数据文件
    for filename in os.listdir(directory):
        file_path = os.path.join(directory, filename)

        if os.path.isfile(file_path):
            try:
                if filename.endswith(".xlsx") or filename.endswith(".xls"):
                    data = load_excel(file_path)
                    if validate_hospital_data(data)[0]:
                        data_list.append(data)
                elif filename.endswith(".json"):
                    data = load_json(file_path)
                    if validate_hospital_data(data)[0]:
                        data_list.append(data)
            except Exception as e:
                # 记录错误但继续处理其他文件
                print(f"加载文件失败 {filename}: {str(e)}")

    return data_list


def create_sample_hospital_data() -> dict[str, Any]:
    """
    创建示例医院数据

    Returns:
        示例医院数据字典
    """
    return {
        "basic_info": {
            "hospital_name": "示例医院",
            "hospital_level": "三级甲等",
            "hospital_type": "公立",
            "bed_count": 1500,
            "annual_inpatient_days": 500000,
            "annual_outpatient_visits": 800000,
            "annual_inpatient_discharges": 60000,
        },
        "his_data": {
            "department_list": [
                {"department_id": "DEP001", "name": "内科", "bed_count": 100},
                {"department_id": "DEP002", "name": "外科", "bed_count": 80},
                {"department_id": "DEP003", "name": "急诊科", "bed_count": 30},
            ],
            "doctor_list": [
                {"doctor_id": "DOC001", "name": "张医生", "department": "内科", "title": "主任医师"},
                {"doctor_id": "DOC002", "name": "李医生", "department": "外科", "title": "副主任医师"},
            ],
            "charge_item_list": [
                {"item_code": "ITEM001", "name": "挂号费", "price": 10.0},
                {"item_code": "ITEM002", "name": "床位费", "price": 50.0},
            ],
            "prescription_list": [
                {
                    "prescription_id": "RX001",
                    "patient_id": "PAT001",
                    "doctor_id": "DOC001",
                    "items": [
                        {"item_code": "ITEM001", "quantity": 1},
                        {"item_code": "ITEM002", "quantity": 3},
                    ],
                    "total_amount": 160.0,
                },
            ],
            "registration_list": [
                {
                    "registration_id": "REG001",
                    "patient_id": "PAT001",
                    "department": "内科",
                    "doctor": "张医生",
                    "registration_time": "2024-01-15 08:30:00",
                    "registration_type": "普通门诊",
                },
            ],
        },
        "qc_data": {
            "medical_record_quality_score": 92.5,
            "core_system_execution_rate": 95.8,
            "complication_rate": 1.2,
            "mortality_rate": 0.8,
            "qc_indicators": {
                "病历甲级率": 92.5,
                "核心制度落实率": 95.8,
                "手术安全核查率": 98.5,
                "不良事件上报率": 85.0,
            },
        },
        "insurance_data": {
            "total_medical_expenses": 50000000.0,
            "insurance_expenses_by_type": {
                "城镇职工医保": 25000000.0,
                "城乡居民医保": 20000000.0,
                "自费": 5000000.0,
            },
            "drg_dip_cases": [
                {
                    "case_id": "CASE001",
                    "diagnosis": "急性阑尾炎",
                    "drg_group": "NY12",
                    "points": 100,
                    "expense": 15000.0,
                },
                {
                    "case_id": "CASE002",
                    "diagnosis": "肺炎",
                    "drg_group": "NF19",
                    "points": 80,
                    "expense": 10000.0,
                },
            ],
            "insurance_ratio": 0.8,
            "overruns_list": [
                {
                    "case_id": "CASE003",
                    "diagnosis": "复杂手术",
                    "budget": 20000.0,
                    "actual": 28000.0,
                    "overrun_ratio": 0.4,
                },
            ],
        },
        "metadata": {
            "source": "sample",
            "load_time": datetime.now().isoformat(),
            "description": "示例医院数据，用于测试",
        },
    }


def export_to_excel(data: dict[str, Any], output_path: str) -> None:
    """
    将医院数据导出为 Excel 格式

    Args:
        data: 医院数据字典
        output_path: 输出文件路径
    """
    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        # 导出医院基本信息
        if "basic_info" in data:
            df = pd.DataFrame([data["basic_info"]])
            df.to_excel(writer, sheet_name="医院基本信息", index=False)

        # 导出质控数据
        if "qc_data" in data:
            df = pd.DataFrame([data["qc_data"]])
            df.to_excel(writer, sheet_name="质控数据", index=False)

        # 导出医保数据
        if "insurance_data" in data:
            df = pd.DataFrame([data["insurance_data"]])
            df.to_excel(writer, sheet_name="医保数据", index=False)

        # 导出 HIS 数据
        if "his_data" in data:
            his_data = data["his_data"]

            if "department_list" in his_data:
                df = pd.DataFrame(his_data["department_list"])
                df.to_excel(writer, sheet_name="HIS数据_科室", index=False)

            if "doctor_list" in his_data:
                df = pd.DataFrame(his_data["doctor_list"])
                df.to_excel(writer, sheet_name="HIS数据_医生", index=False)

            if "prescription_list" in his_data:
                df = pd.DataFrame(his_data["prescription_list"])
                df.to_excel(writer, sheet_name="HIS数据_处方", index=False)

            if "charge_item_list" in his_data:
                df = pd.DataFrame(his_data["charge_item_list"])
                df.to_excel(writer, sheet_name="HIS数据_收费项目", index=False)

    print(f"数据已导出到: {output_path}")


def generate_hospital_data_summary(data: dict[str, Any]) -> str:
    """
    生成医院数据摘要（用于 LLM 调用）

    Args:
        data: 医院数据字典

    Returns:
        摘要文本
    """
    parts = []

    # 基本信息
    if "basic_info" in data:
        info = data["basic_info"]
        parts.append(f"医院名称: {info.get('hospital_name', '未知')}")
        parts.append(f"医院等级: {info.get('hospital_level', '未知')}")
        parts.append(f"床位数: {info.get('bed_count', 0)} 张")
        parts.append(
            f"年门诊量: {info.get('annual_outpatient_visits', 0)} 人次"
        )
        parts.append(
            f"年出院人数: {info.get('annual_inpatient_discharges', 0)} 人次"
        )

    # 质控数据
    if "qc_data" in data:
        qc = data["qc_data"]
        parts.append(f"病历质控评分: {qc.get('medical_record_quality_score', 0)} 分")
        parts.append(
            f"核心制度执行率: {qc.get('core_system_execution_rate', 0)}%"
        )
        parts.append(f"并发症率: {qc.get('complication_rate', 0)}%")
        parts.append(f"死亡率: {qc.get('mortality_rate', 0)}%")

    # 医保数据
    if "insurance_data" in data:
        insurance = data["insurance_data"]
        parts.append(f"总医疗费用: {insurance.get('total_medical_expenses', 0)} 元")
        parts.append(f"医保结算比例: {insurance.get('insurance_ratio', 0)}%")

        if "drg_dip_cases" in insurance:
            parts.append(
                f"DRG/DIP 病例数: {len(insurance['drg_dip_cases'])} 例"
            )

    return "\n".join(parts)
