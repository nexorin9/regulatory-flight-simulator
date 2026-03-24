"""
Logging Configuration
日志配置模块
"""

import asyncio
import logging
import os
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Any, Optional

from config import get_logs_dir


def setup_logging(log_level: Optional[str] = None) -> logging.Logger:
    """
    设置日志配置

    Args:
        log_level: 日志级别（DEBUG, INFO, WARNING, ERROR, CRITICAL）

    Returns:
        配置好的 logger 实例
    """
    # 获取日志级别
    level = (log_level or os.getenv("LOG_LEVEL", "INFO")) or "INFO"
    level_map = {
        "DEBUG": logging.DEBUG,
        "INFO": logging.INFO,
        "WARNING": logging.WARNING,
        "ERROR": logging.ERROR,
        "CRITICAL": logging.CRITICAL,
    }
    log_level_int = level_map.get(level.upper(), logging.INFO)

    # 创建 logger
    logger = logging.getLogger("regulatory_flight_simulator")
    logger.setLevel(log_level_int)

    # 避免重复添加 handler
    if logger.handlers:
        return logger

    # 确保日志目录存在
    logs_dir = get_logs_dir()
    logs_dir.mkdir(parents=True, exist_ok=True)

    # 文件处理器（INFO 及以上）
    info_file_handler = RotatingFileHandler(
        logs_dir / "app_info.log",
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5,
        encoding="utf-8",
    )
    info_file_handler.setLevel(logging.INFO)
    info_file_formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    info_file_handler.setFormatter(info_file_formatter)

    # 文件处理器（ERROR 及以上）
    error_file_handler = RotatingFileHandler(
        logs_dir / "app_error.log",
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5,
        encoding="utf-8",
    )
    error_file_handler.setLevel(logging.ERROR)
    error_file_handler.setFormatter(info_file_formatter)

    # 控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level_int)
    console_formatter = logging.Formatter(
        "%(asctime)s - %(levelname)s - %(message)s"
    )
    console_handler.setFormatter(console_formatter)

    # 添加 handler
    logger.addHandler(info_file_handler)
    logger.addHandler(error_file_handler)
    logger.addHandler(console_handler)

    return logger


# 全局 logger 实例
logger: logging.Logger = setup_logging()


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """
    获取 logger 实例

    Args:
        name: logger 名称

    Returns:
        logger 实例
    """
    if name:
        return logging.getLogger(f"regulatory_flight_simulator.{name}")
    return logger


def log_inspection_start(hospital_name: str, report_id: str) -> None:
    """记录检查开始日志"""
    logger.info(f"检查开始 - 医院: {hospital_name}, 报告ID: {report_id}")


def log_question_generated(
    question_id: str, category: str, risk_level: str
) -> None:
    """记录问题生成日志"""
    logger.info(f"问题生成 - ID: {question_id}, 类别: {category}, 风险: {risk_level}")


def log_answer_received(question_id: str, answer_length: int) -> None:
    """记录回答接收日志"""
    logger.info(f"回答接收 - 问题ID: {question_id}, 回答长度: {answer_length}")


def log_error(error: Exception, context: Optional[dict[str, Any]] = None) -> None:
    """记录错误日志"""
    logger.error(
        f"错误: {str(error)}, 类型: {type(error).__name__}, 上下文: {context or {}}"
    )


def log_exception(exc: Exception) -> None:
    """记录异常日志"""
    logger.exception(f"未处理的异常: {exc}")


def log_api_request(endpoint: str, method: str, status: int) -> None:
    """记录 API 请求日志"""
    logger.info(f"API 请求 - {method} {endpoint} - 状态: {status}")


# 日志上下文管理器，用于自动处理异常
class LogContext:
    """日志上下文管理器"""

    def __init__(self, operation: str, logger_instance: Optional[logging.Logger] = None):
        self.operation = operation
        self.logger = logger_instance or get_logger()
        self.start_time = None

    def __enter__(self):
        self.start_time = logging.getLogger().getEffectiveLevel()
        self.logger.info(f"开始: {self.operation}")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            self.logger.error(
                f"失败: {self.operation}, 错误: {exc_val}", exc_info=True
            )
        else:
            self.logger.info(f"完成: {self.operation}")
        return False  # 不抑制异常


def with_logging(operation_name: str):
    """
    日志装饰器
    """

    def decorator(func):
        async def async_wrapper(*args, **kwargs):
            logger = get_logger()
            logger.info(f"开始: {operation_name}")
            try:
                result = await func(*args, **kwargs)
                logger.info(f"完成: {operation_name}")
                return result
            except Exception as e:
                logger.error(f"失败: {operation_name}, 错误: {e}", exc_info=True)
                raise

        def sync_wrapper(*args, **kwargs):
            logger = get_logger()
            logger.info(f"开始: {operation_name}")
            try:
                result = func(*args, **kwargs)
                logger.info(f"完成: {operation_name}")
                return result
            except Exception as e:
                logger.error(f"失败: {operation_name}, 错误: {e}", exc_info=True)
                raise

        return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper

    return decorator
