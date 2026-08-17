# Exchange Rate Tool

外部APIから為替レートを取得し、SQLiteへの履歴保存・データ分析・レポート出力までを行うPython製の為替レート収集／分析ツールです。

単純にAPIの取得結果を表示するだけではなく、

**API取得 → DB保存 → データ分析 → CSV / Excel / グラフ出力**

までを一連の処理として実装しています。

また、API通信・データアクセス・業務処理を分離し、保守やテストを行いやすい構成を意識しています。


## 主な機能

- 最新為替レートの取得
- 指定日数分の過去為替レート取得
- SQLiteへの為替履歴保存
- 同一日・同一通貨ペアの重複登録防止
- 通貨別の統計分析
  - 最新レート
  - 前回レート
  - 変化率
  - 平均値
  - 最高値
  - 最低値
  - 標準偏差
- 全通貨の比較分析
- CSV出力
- Excel出力
- 為替推移グラフ生成
- ログ出力
- API通信時の例外処理
- pytestによる単体テスト


## 使用技術

- Python
- requests
- SQLite / SQL
- pandas
- matplotlib
- openpyxl
- pytest
- logging


## プロジェクト構成

```text
exchange-rate-tool/
├── src/
│   ├── api/
│   │   └── exchange_client.py
│   ├── database/
│   │   ├── connection.py
│   │   └── repository.py
│   ├── services/
│   │   ├── exchange_service.py
│   │   ├── analysis_service.py
│   │   └── report_service.py
│   ├── utils/
│   │   └── logger.py
│   └── main.py
│
├── tests/
│   ├── test_analysis_service.py
│   └── test_repository.py
│
├── data/
├── logs/
├── output/
├── config.py
├── pytest.ini
├── requirements.txt
├── .gitignore
└── README.md
```


## 設計

処理の責務ごとにモジュールを分離しています。

```text
main.py
   │
   ▼
Service
   │
   ├── API Client
   │
   ├── Repository
   │
   └── Analysis / Report
            │
            ▼
          SQLite
```

### main.py

CLIメニュー、ユーザー入力、各処理の呼び出しを担当します。

### api

外部為替APIとの通信を担当します。

タイムアウト・接続エラー・HTTPエラーなどを処理し、API関連のエラーを独自例外として上位層へ通知します。

### database

SQLiteへの接続とデータアクセス処理を担当します。

日付・基準通貨・対象通貨の組み合わせにUNIQUE制約を設定し、同一データの重複登録を防止しています。

### services

為替レート取得、データ分析、レポート生成などの処理を担当します。

### utils

アプリケーション共通のログ設定を管理します。


## セットアップ

### 1. リポジトリを取得

```bash
git clone https://github.com/kh74123/exchange-rate-tool.git
cd exchange-rate-tool
```

### 2. 仮想環境を作成

```bash
python -m venv .venv
```

Windows PowerShellの場合：

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. ライブラリをインストール

```bash
pip install -r requirements.txt
```


## 実行方法

```bash
python -m src.main
```

起動すると以下のメニューが表示されます。

```text
1. 最新為替レート取得
2. 過去データ取得
3. 通貨別分析
4. 全通貨分析
5. CSV出力
6. Excel出力
7. グラフ出力
8. 終了
```


## 出力ファイル

生成されたファイルは `output` ディレクトリへ保存されます。

```text
output/
├── exchange_report.csv
├── exchange_report.xlsx
└── exchange_chart.png
```

Excelには以下のシートを出力します。

- 為替履歴
- 分析結果


## データベース

SQLiteを使用して為替レートの履歴を保存します。

主な保存項目：

| 項目 | 内容 |
|---|---|
| rate_date | レートの日付 |
| base_currency | 基準通貨 |
| target_currency | 対象通貨 |
| rate | 為替レート |
| created_at | 登録日時 |

`rate_date`、`base_currency`、`target_currency` の組み合わせにUNIQUE制約を設定し、重複登録を防止しています。


## エラーハンドリング

外部APIとの通信では以下のエラーを考慮しています。

- タイムアウト
- 接続エラー
- HTTPエラー
- その他の通信エラー
- APIレスポンス形式異常

API通信で発生したエラーは独自例外へ変換し、呼び出し元で適切に処理します。


## テスト

pytestを使用しています。

```bash
pytest
```

主なテスト内容：

- レート上昇時の変化率計算
- レート下落時の変化率計算
- 変化なしの場合
- 0除算の異常系
- 最大変動通貨の判定
- 空データの場合
- DBへの登録・取得
- DBの重複登録防止
- 前回レート取得

Repositoryのテストではpytestの一時ディレクトリにテスト専用SQLite DBを作成するため、実際のデータベースを汚さずにテストできます。


## テスト結果

```text
collected 9 items

tests/test_analysis_service.py ......    [ 66%]
tests/test_repository.py ...             [100%]

9 passed
```


## 開発目的

外部APIから取得したデータを扱う一連の処理を題材として、以下を組み合わせたアプリケーションを作成しました。

- REST APIからのデータ取得
- SQLite / SQLによるデータ永続化
- pandasによるデータ処理
- CSV / Excelによるレポート生成
- matplotlibによる可視化
- loggingによる処理記録
- pytestによる単体テスト
- 処理ごとの責務分離

機能を1ファイルへ集約せず、API通信・データアクセス・業務処理・分析処理を分離することで、変更やテストを行いやすい構成を意識しています。