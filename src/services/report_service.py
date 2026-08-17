"""
為替レートのレポート生成を担当するServiceモジュール。

為替履歴・分析結果のCSVおよびExcel出力と、
matplotlibを使用した為替推移グラフの生成を行う。
"""

import matplotlib.pyplot as plt
import pandas as pd

from config import (
    CHART_OUTPUT_PATH,
    CSV_OUTPUT_PATH,
    EXCEL_OUTPUT_PATH,
    OUTPUT_DIR,
)
from src.database.repository import get_all_rates
from src.services.analysis_service import (
    create_analysis_dataframe,
    rows_to_dataframe,
)
from src.utils.logger import get_logger


logger = get_logger(__name__)


def export_csv() -> bool:
    """為替履歴をCSVへ出力する。"""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    rows = get_all_rates()
    dataframe = rows_to_dataframe(rows)

    if dataframe.empty:
        logger.warning("CSV出力対象のデータがありません")
        return False

    dataframe.to_csv(
        CSV_OUTPUT_PATH,
        index=False,
        encoding="utf-8-sig",
    )

    logger.info("CSV出力完了 path=%s", CSV_OUTPUT_PATH)

    return True


def export_excel() -> bool:
    """為替履歴と分析結果をExcelへ出力する。"""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    rows = get_all_rates()
    history_dataframe = rows_to_dataframe(rows)

    if history_dataframe.empty:
        logger.warning("Excel出力対象のデータがありません")
        return False

    analysis_dataframe = create_analysis_dataframe()

    with pd.ExcelWriter(EXCEL_OUTPUT_PATH, engine="openpyxl") as writer:
        history_dataframe.to_excel(
            writer,
            sheet_name="為替履歴",
            index=False,
        )
        analysis_dataframe.to_excel(
            writer,
            sheet_name="分析結果",
            index=False,
        )

    logger.info("Excel出力完了 path=%s", EXCEL_OUTPUT_PATH)

    return True


def create_chart() -> bool:
    """通貨ごとの為替推移グラフを作成する。"""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    rows = get_all_rates()
    dataframe = rows_to_dataframe(rows)

    if dataframe.empty:
        logger.warning("グラフ出力対象のデータがありません")
        return False

    dataframe["rate_date"] = pd.to_datetime(dataframe["rate_date"])

    plt.figure(figsize=(10, 6))

    for currency in sorted(dataframe["target_currency"].unique()):
        currency_data = dataframe[
            dataframe["target_currency"] == currency
        ]

        plt.plot(
            currency_data["rate_date"],
            currency_data["rate"],
            marker="o",
            label=currency,
        )

    plt.title("Exchange Rate Trend")
    plt.xlabel("Date")
    plt.ylabel("Rate")
    plt.legend()
    plt.grid()
    plt.tight_layout()
    plt.savefig(CHART_OUTPUT_PATH)
    plt.close()

    logger.info("グラフ出力完了 path=%s", CHART_OUTPUT_PATH)

    return True