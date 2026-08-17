"""
為替レートAPIとの通信を担当するモジュール。

Frankfurter APIから最新および過去の為替レートを取得し、
取得したデータをService層へ返却する。
"""


from datetime import date, timedelta

import requests

from config import (
    API_BASE_URL,
    BASE_CURRENCY,
    REQUEST_TIMEOUT,
    TARGET_CURRENCIES,
)
from src.utils.logger import get_logger


logger = get_logger(__name__)


class ExchangeApiError(Exception):
    """
    為替API関連の独自例外。
    """
    pass


def _request_rates(params: dict) -> list[dict]:
    """
    Frankfurter APIへリクエストを送る共通処理。
    """

    url = f"{API_BASE_URL}/rates"

    try:
        logger.info(
            "為替APIへのリクエストを開始します params=%s",
            params
        )

        response = requests.get(
            url,
            params=params,
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()

        data = response.json()

        if not isinstance(data, list):
            raise ExchangeApiError(
                "APIレスポンスの形式が不正です"
            )

        logger.info(
            "為替APIから%s件取得しました",
            len(data)
        )

        return data

    except requests.exceptions.Timeout as error:
        logger.exception(
            "為替APIへの接続がタイムアウトしました"
        )

        raise ExchangeApiError(
            "APIへの接続がタイムアウトしました"
        ) from error

    except requests.exceptions.ConnectionError as error:
        logger.exception(
            "為替APIへ接続できませんでした"
        )

        raise ExchangeApiError(
            "インターネット接続を確認してください"
        ) from error

    except requests.exceptions.HTTPError as error:
        logger.exception(
            "為替APIでHTTPエラーが発生しました"
        )

        raise ExchangeApiError(
            "為替APIからエラーが返されました"
        ) from error

    except requests.exceptions.RequestException as error:
        logger.exception(
            "為替APIへの通信でエラーが発生しました"
        )

        raise ExchangeApiError(
            "為替APIとの通信に失敗しました"
        ) from error


def get_latest_rates() -> list[dict]:
    """
    最新の為替レートを取得する。
    """

    params = {
        "base": BASE_CURRENCY,
        "quotes": ",".join(TARGET_CURRENCIES)
    }

    return _request_rates(params)


def get_historical_rates(
    days: int = 30
) -> list[dict]:
    """
    指定日数分の過去為替レートを取得する。
    """

    if days <= 0:
        raise ValueError(
            "daysは1以上を指定してください"
        )

    end_date = date.today()

    start_date = (
        end_date
        - timedelta(days=days)
    )

    params = {
        "from": start_date.isoformat(),
        "to": end_date.isoformat(),
        "base": BASE_CURRENCY,
        "quotes": ",".join(TARGET_CURRENCIES)
    }

    return _request_rates(params)