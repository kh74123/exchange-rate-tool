"""
為替レート取得に関する業務処理を担当するServiceモジュール。

外部APIから為替レートを取得してデータベースへ保存し、
取得件数・新規登録件数などの処理結果を管理する。
"""

from dataclasses import dataclass

from src.api.exchange_client import (
    get_historical_rates,
    get_latest_rates,
)
from src.database.repository import save_rates
from src.utils.logger import get_logger


logger = get_logger(__name__)


@dataclass(frozen=True)
class FetchResult:
    fetched_count: int
    inserted_count: int


def update_latest_rates() -> FetchResult:
    """最新の為替レートを取得し、DBへ保存する。"""

    logger.info("最新為替レート取得開始")

    rates = get_latest_rates()
    inserted_count = save_rates(rates)

    result = FetchResult(
        fetched_count=len(rates),
        inserted_count=inserted_count,
    )

    logger.info(
        "最新為替レート取得完了 fetched=%d inserted=%d",
        result.fetched_count,
        result.inserted_count,
    )

    return result


def update_historical_rates(days: int) -> FetchResult:
    """指定日数分の過去為替レートを取得し、DBへ保存する。"""

    if days < 1:
        raise ValueError("days must be greater than 0")

    logger.info(
        "過去為替レート取得開始 days=%d",
        days,
    )

    rates = get_historical_rates(days)
    inserted_count = save_rates(rates)

    result = FetchResult(
        fetched_count=len(rates),
        inserted_count=inserted_count,
    )

    logger.info(
        "過去為替レート取得完了 days=%d fetched=%d inserted=%d",
        days,
        result.fetched_count,
        result.inserted_count,
    )

    return result