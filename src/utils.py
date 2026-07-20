"""
通用工具函数模块

提供文件读取、日志格式化等通用函数，供其他模块调用。
"""

import os
import logging
from pathlib import Path
from typing import List, Optional

# 配置日志格式
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)

logger = logging.getLogger(__name__)

# 项目根目录（自动检测）
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# 敏感路径列表（禁止读取）
SENSITIVE_PATHS = [
    ".env",
    ".git",
    "/etc/",
    "/etc/passwd",
    "~/.ssh/",
    ".ssh/",
    "id_rsa",
    "id_ed25519",
    "known_hosts",
]

# 项目内允许访问的目录
ALLOWED_DIRS = [
    PROJECT_ROOT / "data",
    PROJECT_ROOT / "src",
    PROJECT_ROOT / "tests",
    PROJECT_ROOT / "examples",
]


def is_safe_path(file_path: str) -> bool:
    """
    检查文件路径是否安全（禁止访问敏感目录）

    Args:
        file_path: 要检查的文件路径

    Returns:
        True 表示安全，False 表示路径敏感不允许访问

    Example:
        >>> is_safe_path("data/sample_logs.txt")
        True
        >>> is_safe_path(".env")
        False
    """
    path = Path(file_path).resolve()

    # 检查是否为敏感文件名
    for sensitive in SENSITIVE_PATHS:
        if sensitive in str(path) or path.name == sensitive:
            logger.warning("阻止访问敏感路径: %s", file_path)
            return False

    # 检查是否在允许的目录内（data/, src/, tests/, examples/）
    # 如果是绝对路径且不在项目内，拒绝
    if path.is_absolute():
        for allowed in ALLOWED_DIRS:
            try:
                path.relative_to(allowed)
                return True
            except ValueError:
                continue
        # 允许项目根目录下的文件（如 README.md）
        try:
            path.relative_to(PROJECT_ROOT)
            return True
        except ValueError:
            logger.warning("路径不在项目目录内: %s", file_path)
            return False

    return True


def read_file(file_path: str, encoding: str = "utf-8") -> str:
    """
    安全地读取文件内容

    Args:
        file_path: 文件路径（相对或绝对路径）
        encoding: 文件编码，默认 utf-8

    Returns:
        文件内容的字符串

    Raises:
        FileNotFoundError: 文件不存在
        PermissionError: 无权限读取
        ValueError: 路径不安全

    Example:
        >>> content = read_file("data/sample_logs.txt")
    """
    if not is_safe_path(file_path):
        raise ValueError(f"禁止访问敏感路径: {file_path}")

    # 尝试相对路径（相对项目根目录）
    full_path = Path(file_path)
    if not full_path.is_absolute():
        full_path = PROJECT_ROOT / file_path

    if not full_path.exists():
        raise FileNotFoundError(f"文件不存在: {full_path}")

    logger.info("读取文件: %s", full_path)
    try:
        content = full_path.read_text(encoding=encoding)
        logger.debug("文件大小: %d 字符", len(content))
        return content
    except PermissionError:
        logger.error("无权限读取文件: %s", full_path)
        raise


def safe_truncate(text: str, max_length: int = 2000) -> str:
    """
    安全截断文本，避免输出过长

    Args:
        text: 原始文本
        max_length: 最大长度，默认 2000

    Returns:
        截断后的文本（末尾添加 …）
    """
    if len(text) <= max_length:
        return text
    return text[:max_length] + "…"


def format_log_line(line: str) -> str:
    """
    格式化单行日志，去除多余空白

    Args:
        line: 原始日志行

    Returns:
        格式化后的日志行
    """
    return line.strip()


def extract_log_sections(log_text: str, max_lines: int = 200) -> List[str]:
    """
    将日志文本按行切分，并限制行数

    Args:
        log_text: 原始日志文本
        max_lines: 最大行数，默认 200

    Returns:
        日志行列表
    """
    lines = [format_log_line(line) for line in log_text.split("\n") if line.strip()]
    if len(lines) > max_lines:
        logger.warning("日志行数(%d)超过限制(%d)，已截断", len(lines), max_lines)
        lines = lines[:max_lines]
    return lines


def get_project_root() -> Path:
    """返回项目根目录"""
    return PROJECT_ROOT
