"""
アプリケーション共通のログ設定を管理するモジュール。

コンソールおよびログファイルへの出力形式を設定し、
各モジュールで利用するLoggerを生成する。
"""

import logging

from config import LOG_DIR, LOG_FILE_PATH


def get_logger(name: str) -> logging.Logger:
    """
    アプリケーション共通のLoggerを取得する。
    """

    LOG_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    logger = logging.getLogger(name)

    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)

    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s - %(message)s"
    )

    file_handler = logging.FileHandler(
        LOG_FILE_PATH,
        encoding="utf-8"
    )

    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger