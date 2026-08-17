"""
SQLiteデータベースへの接続を管理するモジュール。

データベースファイルの保存先を設定し、
Repository層で使用するDB接続を生成する。
"""

import sqlite3

from config import DATA_DIR, DATABASE_PATH


def get_connection() -> sqlite3.Connection:
    """
    SQLiteデータベースへの接続を取得する。
    """

    DATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(
        DATABASE_PATH
    )

    connection.row_factory = sqlite3.Row

    return connection