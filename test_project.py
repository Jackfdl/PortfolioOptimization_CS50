# test_project.py

import pytest
import pandas as pd
import numpy as np
from pandas.testing import assert_frame_equal, assert_series_equal
from project import (
    calculate_emergency_fund,
    calculate_macro_allocation,
    validate_tickers,
    calculate_log_returns,
    get_portfolio_inputs,
    calculate_portfolio_performance # <<< NEW IMPORT
)

def test_calculate_emergency_fund():
    assert calculate_emergency_fund(0, 6) == 0

def test_calculate_macro_allocation():
    plan_3 = calculate_macro_allocation(age=40, total_wealth=10000, emergency_fund=12000)
    assert plan_3["investable_cash"] <= 0

def test_validate_tickers():
    assert validate_tickers("") is None

@pytest.fixture
def sample_prices():
    data = {'STOCK_A': [100.0, 101.0], 'STOCK_B': [50.0, 50.5]}
    return pd.DataFrame(data)

@pytest.fixture
def sample_returns(sample_prices):
    data = {'STOCK_A': [0.00995033], 'STOCK_B': [0.00995033]}
    return pd.DataFrame(data)

def test_calculate_log_returns(sample_prices, sample_returns):
    calculated_returns = calculate_log_returns(sample_prices)
    assert_frame_equal(calculated_returns, sample_returns, check_dtype=False, atol=1e-5)

def test_get_portfolio_inputs(sample_returns):
    mean_returns, cov_matrix = get_portfolio_inputs(sample_returns)



def test_calculate_portfolio_performance():
    """
    Tests the portfolio performance math with known values.
    """
    weights = np.array([0.5, 0.5]) # 50/50 split

    # E(R_A) = 10%, E(R_B) = 20%
    mean_returns = pd.Series({'STOCK_A': 0.10, 'STOCK_B': 0.20})

    # Covariance Matrix (Vol(A)=15%, Vol(B)=25%, Corr(A,B)=0.3)
    cov_matrix = pd.DataFrame({
        'STOCK_A': [0.0225, 0.01125], # 0.15*0.15, 0.15*0.25*0.3
        'STOCK_B': [0.01125, 0.0625]  # 0.15*0.25*0.3, 0.25*0.25
    })

    risk_free_rate = 0.02


    port_return, port_vol, sharpe = calculate_portfolio_performance(
        weights, mean_returns, cov_matrix, risk_free_rate
    )

    assert port_return == pytest.approx(0.15)
    assert port_vol == pytest.approx(0.163936)
    assert sharpe == pytest.approx(0.79299)
