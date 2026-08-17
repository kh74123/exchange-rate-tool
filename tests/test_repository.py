"""
repositoryの単体テスト。

テスト専用の一時SQLiteデータベースを使用し、
為替レートの登録・取得・重複防止を検証する。
"""

import sqlite3

import pytest

import src.database.repository as repository


@pytest.fixture
def test_database(tmp_path, monkeypatch):
    """
    テストごとに一時データベースを作成する。
    """

    database_path = tmp_path / "test_exchange_rates.db"

    def get_test_connection():
        connection = sqlite3.connect(database_path)
        connection.row_factory = sqlite3.Row
        return connection

    monkeypatch.setattr(repository, "get_connection", get_test_connection)

    repository.create_table()

    return database_path


def test_save_and_get_latest_rate(test_database):
    """為替レートを保存し、最新データを取得できることを確認する。"""

    repository.save_rate(
        "2026-08-17",
        "JPY",
        "USD",
        0.0067,
    )

    row = repository.get_latest_rate("USD")

    assert row is not None
    assert row["rate_date"] == "2026-08-17"
    assert row["base_currency"] == "JPY"
    assert row["target_currency"] == "USD"
    assert row["rate"] == 0.0067


def test_duplicate_rate_is_not_inserted(test_database):
    """同一日・同一通貨ペアが重複登録されないことを確認する。"""

    repository.save_rate(
        "2026-08-17",
        "JPY",
        "USD",
        0.0067,
    )

    repository.save_rate(
        "2026-08-17",
        "JPY",
        "USD",
        0.0067,
    )

    rows = repository.get_all_rates()

    assert len(rows) == 1


def test_get_previous_rate(test_database):
    """1つ前の為替レートを取得できることを確認する。"""

    repository.save_rate(
        "2026-08-16",
        "JPY",
        "USD",
        0.0066,
    )

    repository.save_rate(
        "2026-08-17",
        "JPY",
        "USD",
        0.0067,
    )

    row = repository.get_previous_rate("USD")

    assert row is not None
    assert row["rate_date"] == "2026-08-16"
    assert row["rate"] == 0.0066