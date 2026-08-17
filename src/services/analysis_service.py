"""
為替レートの分析処理を担当するServiceモジュール。

SQLiteに保存された為替履歴をpandasで処理し、
変化率、平均値、最高値、最低値、標準偏差などを算出する。
"""

import pandas as pd

from src.database.repository import (
    get_all_rates,
    get_rates_by_currency,
)
from src.utils.logger import get_logger


logger = get_logger(__name__)


def rows_to_dataframe(rows: list) -> pd.DataFrame:
    """
    SQLiteの検索結果をDataFrameへ変換する。
    """

    if not rows:
        return pd.DataFrame()

    data = [
        dict(row)
        for row in rows
    ]

    dataframe = pd.DataFrame(data)

    return dataframe


def calculate_change_rate(
    current_rate: float,
    previous_rate: float
) -> float:
    """
    前回値から現在値への変化率を算出する。
    """

    if previous_rate == 0:
        raise ValueError(
            "previous_rateは0にできません"
        )

    change_rate = (
        (current_rate - previous_rate)
        / previous_rate
        * 100
    )

    return round(change_rate, 2)


def analyze_currency(
    target_currency: str
) -> dict | None:
    """
    指定通貨について統計分析する。
    """

    rows = get_rates_by_currency(
        target_currency
    )

    dataframe = rows_to_dataframe(rows)

    if dataframe.empty:
        return None

    rates = dataframe["rate"]

    latest_rate = float(
        rates.iloc[-1]
    )

    previous_rate = None
    change_rate = None

    if len(rates) >= 2:

        previous_rate = float(
            rates.iloc[-2]
        )

        change_rate = calculate_change_rate(
            latest_rate,
            previous_rate
        )

    result = {
        "currency": target_currency,
        "count": int(len(rates)),
        "latest": latest_rate,
        "previous": previous_rate,
        "change_rate": change_rate,
        "average": round(
            float(rates.mean()),
            6
        ),
        "maximum": float(
            rates.max()
        ),
        "minimum": float(
            rates.min()
        ),
        "standard_deviation": round(
            float(rates.std(ddof=0)),
            6
        )
    }

    logger.info(
        "%sの分析を実行しました",
        target_currency
    )

    return result


def create_analysis_dataframe() -> pd.DataFrame:
    """
    全通貨の分析結果をDataFrameとして作成する。
    """

    rows = get_all_rates()

    dataframe = rows_to_dataframe(rows)

    if dataframe.empty:
        return pd.DataFrame()

    results = []

    currencies = sorted(
        dataframe[
            "target_currency"
        ].unique()
    )

    for currency in currencies:

        result = analyze_currency(
            currency
        )

        if result:
            results.append(result)

    return pd.DataFrame(results)


def find_most_changed_currency(
    analysis_dataframe: pd.DataFrame
) -> dict | None:
    """
    変化率の絶対値が最も大きい通貨を取得する。
    """

    if analysis_dataframe.empty:
        return None

    valid_dataframe = (
        analysis_dataframe
        .dropna(
            subset=["change_rate"]
        )
        .copy()
    )

    if valid_dataframe.empty:
        return None

    valid_dataframe[
        "absolute_change"
    ] = (
        valid_dataframe[
            "change_rate"
        ].abs()
    )

    index = (
        valid_dataframe[
            "absolute_change"
        ].idxmax()
    )

    row = valid_dataframe.loc[index]

    return {
        "currency": row["currency"],
        "change_rate": float(
            row["change_rate"]
        )
    }