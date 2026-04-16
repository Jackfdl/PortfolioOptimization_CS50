
import sys
import pandas as pd
import yfinance as yf
import numpy as np
import matplotlib.pyplot as plt


def main():

    print("Welcome to the Financial Portfolio Optimizer")

    financial_plan = run_financial_planner()

    if financial_plan is None:
        print("\nPlease focus on building your emergency fund. Exiting program.")
        sys.exit()

    run_portfolio_optimization(financial_plan)


"""
FIRST PART - FINANCIAL PLANNER
"""



def run_financial_planner():

    print("\n--- Part 1: Macro Financial Plan ---")

    age, total_wealth, monthly_expenses = get_user_financials()


    emergency_fund = calculate_emergency_fund(monthly_expenses, months=6)
    print("--------------------------------------------------")
    print(f"Based on ${monthly_expenses:,.2f} in monthly expenses...")
    print(f"Your recommended 6-month emergency fund is: ${emergency_fund:,.2f}")

    allocation_plan = calculate_macro_allocation(age, total_wealth, emergency_fund)

    if allocation_plan["investable_cash"] <= 0:
        print(f"Your total wealth (${total_wealth:,.2f}) does not yet cover your emergency fund.")
        return None

    print(f"Your total investable capital (Wealth - Emergency Fund) is: ${allocation_plan['investable_cash']:,.2f}")
    print("---")
    print(f"Based on the '110 - Age' rule ({age} years old):")
    print(f"Recommended Long-Term (Stocks) Allocation: {allocation_plan['percent_stocks']}%")
    print(f"Recommended Medium-Term (Bonds/Cash) Allocation: {allocation_plan['percent_bonds']}%")

    return allocation_plan


def get_user_financials():

    print("To start, I need some information about your financial situation:")
    age = get_positive_int_input("What is your current age? ")
    total_wealth = get_positive_float_input("What is your total liquid wealth? $")
    monthly_expenses = get_positive_float_input("What are your average monthly expenses? $")

    return age, total_wealth, monthly_expenses


def calculate_emergency_fund(monthly_expenses, months=6):

    return monthly_expenses * months


def calculate_macro_allocation(age, total_wealth, emergency_fund):

    investable_cash = total_wealth - emergency_fund

    if investable_cash <= 0:
        return {"investable_cash": 0, "percent_stocks": 0, "percent_bonds": 0}

    percent_stocks = 110 - age

    if percent_stocks > 100:
        percent_stocks = 100
    if percent_stocks < 20:
        percent_stocks = 20

    percent_bonds = 100 - percent_stocks

    return {
        "investable_cash": investable_cash,
        "percent_stocks": percent_stocks,
        "percent_bonds": percent_bonds
    }


def get_positive_int_input(prompt):

    while True:
        try:
            value_str = input(prompt)
            value_int = int(value_str)
            if value_int > 0:
                return value_int
            else:
                print("Input must be a positive number. Please try again.")
        except ValueError:
            print("Invalid input. Please enter a whole number.")


def get_positive_float_input(prompt):

    while True:
        try:
            value_str = input(prompt)
            value_float = float(value_str)
            if value_float >= 0:
                return value_float
            else:
                print("Input cannot be negative. Please try again.")
        except ValueError:
            print("Invalid input. Please enter a number.")


"""
SECOND PART - PORTFOLIO OPTIMIZER
"""


def run_portfolio_optimization(plan):

    print("\n--- Part 2: Micro Portfolio Optimization ---")
    print(f"We will now optimize the allocation for your ${plan['investable_cash']:,.2f}")

    tickers = get_user_tickers()
    prices_df = fetch_historical_data(tickers)

    if prices_df is None or prices_df.empty:
        print("Could not retrieve valid data for the tickers. Exiting.")
        sys.exit()

    print(f"\nSuccessfully downloaded {len(prices_df)} days of data for {tickers}")

    returns_df = calculate_log_returns(prices_df)
    mean_returns, cov_matrix = get_portfolio_inputs(returns_df)

    num_simulations = 10000
    print(f"\nRunning {num_simulations:,} Monte Carlo simulations...")

    optimal_portfolio, all_results = run_monte_carlo_simulation(
        mean_returns, cov_matrix, num_simulations
    )

    print("Simulation complete. Optimal portfolio found.")

    print_optimal_portfolio(optimal_portfolio, tickers, plan['investable_cash'])
    plot_efficient_frontier(all_results, optimal_portfolio)


def get_user_tickers():

    while True:
        tickers_str = input("\nEnter at least 2 stock tickers as AAPL, MSFT, NVDA, GOOGL, AMZN... (comma-separated): ")
        tickers_list = validate_tickers(tickers_str)

        if tickers_list:
            return tickers_list
        else:
            print("Invalid input. Please enter at least two tickers separated by commas.")


def validate_tickers(tickers_str):

    tickers = [ticker.strip().upper() for ticker in tickers_str.split(",")]

    tickers = [t for t in tickers if t]

    if len(tickers) >= 2:
        return tickers
    else:
        return None


def fetch_historical_data(tickers_list, period="5y"):

    print(f"Downloading {period} of historical data for: {', '.join(tickers_list)}...")
    try:
        data = yf.download(tickers_list, period=period)

        prices = data["Close"]

        if len(tickers_list) == 1:
            prices = prices.to_frame(name=tickers_list[0])

        prices = prices.dropna()

        if prices.empty:
            print("No data found after cleaning. Check tickers and period.")
            return None

        return prices

    except KeyError:
        print("An error occurred: Could not find the 'Close' column in downloaded data.")
        return None
    except Exception as e:
        print(f"An error occurred while downloading data: {e}")
        return None


def calculate_log_returns(prices_df):

    log_returns = np.log(prices_df / prices_df.shift(1))

    log_returns = log_returns.dropna()

    return log_returns


def get_portfolio_inputs(returns_df):

    trading_days = 252

    mean_returns = returns_df.mean() * trading_days

    cov_matrix = returns_df.cov() * trading_days

    return mean_returns, cov_matrix


def calculate_portfolio_performance(weights, mean_returns, cov_matrix, risk_free_rate=0.02):


    portfolio_return = np.dot(weights, mean_returns)


    portfolio_volatility = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))


    sharpe_ratio = (portfolio_return - risk_free_rate) / portfolio_volatility

    return portfolio_return, portfolio_volatility, sharpe_ratio


def run_monte_carlo_simulation(mean_returns, cov_matrix, num_simulations=10000):

    num_tickers = len(mean_returns)
    results_list = []

    for _ in range(num_simulations):
        weights = np.random.random(num_tickers)
        weights /= np.sum(weights)

        port_return, port_volatility, sharpe = calculate_portfolio_performance(
            weights, mean_returns, cov_matrix
        )

        results_list.append([port_return, port_volatility, sharpe, weights])


    results_df = pd.DataFrame(
        results_list,
        columns=['return', 'volatility', 'sharpe', 'weights']
    )


    max_sharpe_portfolio = results_df.loc[results_df['sharpe'].idxmax()]

    return max_sharpe_portfolio, results_df


def print_optimal_portfolio(optimal_portfolio, tickers, investable_amount):

    print("\n" + "="*50)
    print("\033[33m--- OPTIMAL PORTFOLIO (MAX SHARPE RATIO) ---\033[0m")
    print("="*50)

    print(f"\nExpected Annual Return: {optimal_portfolio['return']:.2%}")
    print(f"Expected Annual Risk (Volatility): {optimal_portfolio['volatility']:.2%}")
    print(f"Sharpe Ratio: {optimal_portfolio['sharpe']:.2f}")

    print("\n\033[32m--- Recommended Allocation ---\033[0m")
    print(f"Based on your investable amount of ${investable_amount:,.2f}:\n")

    optimal_weights = optimal_portfolio['weights']

    for ticker, weight in zip(tickers, optimal_weights):
        dollar_amount = investable_amount * weight
        print(f"  - {ticker:<10} {weight:>7.2%}  (${dollar_amount:>10,.2f})")

    print("="*50)


def plot_efficient_frontier(all_results_df, optimal_portfolio):

    try:
        plt.figure(figsize=(12, 8))


        plt.scatter(
            all_results_df['volatility'],
            all_results_df['return'],
            c=all_results_df['sharpe'],
            cmap='viridis',
            alpha=0.5
        )

        cbar = plt.colorbar(label='Sharpe Ratio')

        plt.scatter(
            optimal_portfolio['volatility'],
            optimal_portfolio['return'],
            color='red',
            marker='*',
            s=300,
            label='Optimal Portfolio (Max Sharpe)'
        )

        plt.title('Efficient Frontier - Monte Carlo Simulation (10,000 Portfolios)')
        plt.xlabel('Risk (Annualized Volatility)')
        plt.ylabel('Expected Return (Annualized)')
        plt.legend()

        plot_filename = 'efficient_frontier.png'
        plt.savefig(plot_filename)

        print(f"\nChart of the Efficient Frontier saved as '{plot_filename}'")
        plt.close()

    except Exception as e:
        print(f"\nAn error occurred while creating the plot: {e}")
        print("Continuing without the chart.")




if __name__ == "__main__":
    main()
