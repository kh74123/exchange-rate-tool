"""
為替レートデータの永続化を担当するRepositoryモジュール。

SQLiteを使用して、為替レートの登録・検索・履歴取得などの
データアクセス処理を提供する。
"""

from typing import Optional

from src.database.connection import get_connection
from src.utils.logger import get_logger


logger = get_logger(__name__)


def create_table() -> None:
    """
    為替レートを保存するテーブルを作成する。
    """

    sql = """
        CREATE TABLE IF NOT EXISTS exchange_rates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rate_date TEXT NOT NULL,
            base_currency TEXT NOT NULL,
            target_currency TEXT NOT NULL,
            rate REAL NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            UNIQUE (
                rate_date,
                base_currency,
                target_currency
            )
        )
    """

    with get_connection() as connection:
        connection.execute(sql)
        connection.commit()

    logger.info(
        "exchange_ratesテーブルを確認しました"
    )


def save_rate(
    rate_date: str,
    base_currency: str,
    target_currency: str,
    rate: float
) -> None:
    """
    為替レートを1件保存する。
    同じ日付・通貨のデータは重複登録しない。
    """

    sql = """
        INSERT OR IGNORE INTO exchange_rates (
            rate_date,
            base_currency,
            target_currency,
            rate
        )
        VALUES (?, ?, ?, ?)
    """

    with get_connection() as connection:

        connection.execute(
            sql,
            (
                rate_date,
                base_currency,
                target_currency,
                rate,
            )
        )

        connection.commit()


def save_rates(rates: list[dict]) -> int:
    """
    為替レートを複数件保存する。
    実際に新規登録された件数を返す。
    """

    inserted_count = 0

    sql = """
        INSERT OR IGNORE INTO exchange_rates (
            rate_date,
            base_currency,
            target_currency,
            rate
        )
        VALUES (?, ?, ?, ?)
    """

    with get_connection() as connection:

        for item in rates:

            cursor = connection.execute(
                sql,
                (
                    item["date"],
                    item["base"],
                    item["quote"],
                    item["rate"],
                )
            )

            inserted_count += cursor.rowcount

        connection.commit()

    logger.info(
        "%s件の為替レートを新規保存しました",
        inserted_count
    )

    return inserted_count


def get_all_rates() -> list:
    """
    保存済みの全為替レートを取得する。
    """

    sql = """
        SELECT
            id,
            rate_date,
            base_currency,
            target_currency,
            rate,
            created_at
        FROM exchange_rates
        ORDER BY
            rate_date ASC,
            target_currency ASC
    """

    with get_connection() as connection:

        rows = connection.execute(
            sql
        ).fetchall()

    return rows


def get_rates_by_currency(
    target_currency: str
) -> list:
    """
    指定通貨の履歴を取得する。
    """

    sql = """
        SELECT
            rate_date,
            base_currency,
            target_currency,
            rate
        FROM exchange_rates
        WHERE target_currency = ?
        ORDER BY rate_date ASC
    """

    with get_connection() as connection:

        rows = connection.execute(
            sql,
            (target_currency,)
        ).fetchall()

    return rows


def get_latest_rate(
    target_currency: str
) -> Optional[object]:
    """
    指定通貨の最新レートを1件取得する。
    """

    sql = """
        SELECT
            rate_date,
            base_currency,
            target_currency,
            rate
        FROM exchange_rates
        WHERE target_currency = ?
        ORDER BY rate_date DESC
        LIMIT 1
    """

    with get_connection() as connection:

        row = connection.execute(
            sql,
            (target_currency,)
        ).fetchone()

    return row


def get_previous_rate(
    target_currency: str
) -> Optional[object]:
    """
    指定通貨の1つ前のレートを取得する。
    """

    sql = """
        SELECT
            rate_date,
            base_currency,
            target_currency,
            rate
        FROM exchange_rates
        WHERE target_currency = ?
        ORDER BY rate_date DESC
        LIMIT 1 OFFSET 1
    """

    with get_connection() as connection:

        row = connection.execute(
            sql,
            (target_currency,)
        ).fetchone()

    return row