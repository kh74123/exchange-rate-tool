from pathlib import Path


# プロジェクトのルートディレクトリ
BASE_DIR = Path(__file__).resolve().parent


# API設定
API_BASE_URL = "https://api.frankfurter.dev/v2"

BASE_CURRENCY = "JPY"

TARGET_CURRENCIES = [
    "USD",
    "EUR",
    "GBP",
    "AUD",
]


# 各種ディレクトリ
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
LOG_DIR = BASE_DIR / "logs"


# DB
DATABASE_PATH = DATA_DIR / "exchange_rates.db"


# 出力ファイル
CSV_OUTPUT_PATH = OUTPUT_DIR / "exchange_report.csv"
EXCEL_OUTPUT_PATH = OUTPUT_DIR / "exchange_report.xlsx"
CHART_OUTPUT_PATH = OUTPUT_DIR / "exchange_chart.png"


# ログ
LOG_FILE_PATH = LOG_DIR / "exchange_rate.log"


# API通信設定
REQUEST_TIMEOUT = 20