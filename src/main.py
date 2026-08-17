"""
為替レート収集・分析ツールのエントリーポイント。

CLIメニューを提供し、ユーザーの選択に応じて
為替レート取得、分析、レポート出力などの処理を呼び出す。
"""


from config import TARGET_CURRENCIES
from src.database.repository import create_table

from src.api.exchange_client import ExchangeApiError

from src.services.analysis_service import (
    analyze_currency,
    create_analysis_dataframe,
    find_most_changed_currency,
)

from src.services.exchange_service import (
    update_historical_rates,
    update_latest_rates,
)

from src.services.report_service import (
    create_chart,
    export_csv,
    export_excel,
)

from src.utils.logger import get_logger


logger = get_logger(__name__)


def show_menu() -> None:
    """
    メインメニューを表示する。
    """
    print(
        """
========================================
       為替レート収集・分析ツール
========================================

1. 最新為替レート取得
2. 過去データ取得
3. 通貨別分析
4. 全通貨分析
5. CSV出力
6. Excel出力
7. グラフ出力
8. 終了
"""
    )


def handle_latest_rates() -> None:
    """
    最新為替レート取得メニューの処理。
    """

    try:
        result = update_latest_rates()

        print("\n最新為替レートを取得しました。")
        print(f"取得件数     : {result.fetched_count}")
        print(f"新規登録件数 : {result.inserted_count}")

    except ExchangeApiError as error:
        logger.error("最新為替レート取得に失敗しました: %s", error)
        print(f"\n為替レートの取得に失敗しました: {error}")


def handle_historical_rates() -> None:
    """
    過去為替レート取得メニューの処理。
    """

    days_text = input("取得する日数を入力してください（例: 30）: ")

    try:
        days = int(days_text)
        result = update_historical_rates(days)

        print(f"\n過去{days}日分の為替レートを取得しました。")
        print(f"取得件数     : {result.fetched_count}")
        print(f"新規登録件数 : {result.inserted_count}")

    except ValueError:
        logger.warning("不正な日数が入力されました: %s", days_text)
        print("1以上の整数を入力してください。")

    except ExchangeApiError as error:
        logger.error("過去為替レート取得に失敗しました: %s", error)
        print(f"\n為替レートの取得に失敗しました: {error}")

def select_currency() -> str | None:
    """
    分析対象の通貨をユーザーに選択させる。
    """

    print("\n分析対象通貨")

    for index, currency in enumerate(TARGET_CURRENCIES,start=1):
        print(f"{index}. {currency}")

    choice_text = input("番号を選択してください: ")
    try:
        choice = int(choice_text)

        if not 1 <= choice <= len(TARGET_CURRENCIES):
            raise ValueError

        return TARGET_CURRENCIES[choice - 1]
    except ValueError:
        logger.warning("不正な通貨選択が入力されました: %s",choice_text)
        print("正しい番号を入力してください。")
            
        return None


def show_currency_analysis() -> None:
    """
    選択された通貨の分析結果を表示する。
    """

    currency = select_currency()

    if currency is None:
        return

    result = analyze_currency(currency)
        
    if result is None:
        print("分析対象データがありません。")
            
        return

    print(f"\n=== {currency} 分析結果 ===")
    print(f"データ件数 : {result['count']}")
    print(f"最新レート : {result['latest']}")
    print(f"前回レート : {result['previous']}")
    print(f"変化率     : {result['change_rate']} %")
    print(f"平均値     : {result['average']}")  
    print(f"最高値     : {result['maximum']}")
    print(f"最低値     : {result['minimum']}")    
    print(f"標準偏差   : {result['standard_deviation']}")
        

def show_all_analysis() -> None:
    """
    全通貨の分析結果を表示する。
    """

    dataframe = (create_analysis_dataframe())

    if dataframe.empty:
        print("分析対象データがありません。")

        return

    print("\n=== 全通貨分析 ===")
    print(dataframe.to_string(index=False))
        
    most_changed = (find_most_changed_currency(dataframe))
    if most_changed is None:
        return

    print(f"\n最も変動した通貨: {most_changed['currency']}")
    print(f"変化率: {most_changed['change_rate']:+.2f}%")  
          
def main() -> None:
    """
    アプリケーションのエントリーポイント。
    """

    logger.info("為替レート分析ツールを起動しました")
        
    create_table()

    while True:
        show_menu()

        choice = input("選択してください: ")

        if choice == "1":
            handle_latest_rates()

        elif choice == "2":
            handle_historical_rates()

        elif choice == "3":
            show_currency_analysis()

        elif choice == "4":
            show_all_analysis()

        elif choice == "5":
            export_csv()

        elif choice == "6":
            export_excel()

        elif choice == "7":
            create_chart()

        elif choice == "8":
            logger.info("為替レート分析ツールを終了しました")
            print("終了します。")
            
            break

        else:
            logger.warning("不正なメニュー番号が入力されました: %s",choice)
            print("1～8を入力してください。")
                

if __name__ == "__main__":
    main()