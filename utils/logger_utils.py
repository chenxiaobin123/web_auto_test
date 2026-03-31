"""
日志工具类 - 管理日志输出
"""
import logging
import os
from datetime import datetime


class LoggerUtils:
    """日志工具类"""

    @staticmethod
    def get_logger(name='web_auto_test', log_level=logging.INFO):
        """获取日志器"""
        # 创建日志器
        logger = logging.getLogger(name)
        logger.setLevel(log_level)

        # 避免重复添加处理器
        if logger.handlers:
            return logger

        # 创建控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setLevel(log_level)

        # 创建文件处理器
        log_dir = os.path.join(os.path.dirname(__file__), '../logs')
        os.makedirs(log_dir, exist_ok=True)

        log_file = os.path.join(log_dir, f"test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(log_level)

        # 定义日志格式
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(formatter)
        file_handler.setFormatter(formatter)

        # 添加处理器到日志器
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)

        return logger


# 创建全局日志对象
logger = LoggerUtils.get_logger()