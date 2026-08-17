"""
analysis_serviceの単体テスト。

為替レートの変化率計算や分析処理について、
正常系・異常系・データなしの場合の動作を検証する。
"""

import pandas as pd
import pytest

from src.services.analysis_service import (
    calculate_change_rate,
    find_most_changed_currency,
)


def test_change_rate_increase():
    """レートが上昇した場合の変化率を確認する"""

    result = calculate_change_rate(105,100 )

    assert result == 5.0


def test_change_rate_decrease():
    """レートが下落した場合の変化率を確認する"""

    result = calculate_change_rate(90,100)

    assert result == -10.0


def test_change_rate_no_change():
    """レートに変化がない場合を確認する"""

    result = calculate_change_rate(100,100)

    assert result == 0.0


def test_change_rate_zero_error():
    """前回値が0の場合にValueErrorになることを確認する"""

    with pytest.raises(ValueError):
        calculate_change_rate(100,0 )
            

def test_find_most_changed_currency():
    """最も変動率が大きい通貨を取得できることを確認する"""

    dataframe = pd.DataFrame(
        [
            {"currency": "USD",
              "change_rate": 1.2  
            },    
            {"currency": "EUR",
             "change_rate": -2.5  
            },
            {"currency": "GBP",
             "change_rate": 0.8
             } 
        ]        
     )            
           
    result = find_most_changed_currency(dataframe)
        
    assert result["currency"] == "EUR"
    assert result["change_rate"] == -2.5


def test_find_most_changed_currency_empty():
    """データが空の場合にNoneになることを確認する"""

    dataframe = pd.DataFrame()

    result = find_most_changed_currency(dataframe)
    
    assert result is None