# CS50P Final Project: Portfolio Optimizer by Giacomo Fedeli

Video URL: https://youtu.be/iaomsXWAUeo

This project is a command-line tool for personal financial planning and investment portfolio optimization, (in Python). The main idea is to   guide a user from a high-level macro financial plan to a detailed, micro-level portfolio allocation.

The program runs in 2 main phases:

1.  **Macro Financial Planner:** The script first asks for the user's age, total liquid wealth, and average monthly expenses. Using this data, it calculates their recommended 6-month emergency fund (based on expenses) and their total investable capital. It then applies the "110 - Age" rule to suggest a high-level allocation between long-term (Stocks) and medium-term (Bonds/Cash) assets.

2.  **Micro Portfolio Optimizer:** After the macro plan, the user is prompted to enter a list of stock tickers (e.g., `AAPL,MSFT,GOOG`). The program then:
    * Downloads 5 years of historical price data using the `yfinance` library.
    * Calculates the daily logarithmic returns and the annualized covariance matrix for all assets.
    * Runs a 10,000-iteration Monte Carlo simulation to generate thousands of possible portfolio allocations.
    * Analyzes each portfolio's Expected Return, Volatility (Risk), and Sharpe Ratio (Risk-Adjusted Return), based on Modern Portfolio Theory (MPT).
    * Identifies the single portfolio with the highest Sharpe Ratio as the "Optimal Portfolio".

Finally, the tool prints a clear summary of this optimal portfolio, showing the recommended percentage and dollar-amount allocation for each ticker. It also saves a chart of the "Efficient Frontier" (`efficient_frontier.png`) to visualize the risk vs. return of all simulated portfolios.

## How to Run

1.  Ensure all dependencies are installed from `requirements.txt`:
    ```bash
    pip install -r requirements.txt
    ```
2.  Run the main script from the command line:
    ```bash
    python project.py
    ```
3.  Follow the on-screen prompts to enter your financial details and desired stock tickers.

## Project Structure

The project logic is contained in `project.py` and is organized into several key functions, including:
* `main()`: Orchestrates the entire program flow.
* `run_financial_planner()`: Manages the macro-planning phase.
* `calculate_emergency_fund()`: Calculates the emergency fund.
* `calculate_macro_allocation()`: Calculates the high-level asset split.
* `run_portfolio_optimization()`: Manages the micro-optimization phase.
* `fetch_historical_data()`: Downloads data using `yfinance`.
* `calculate_log_returns()`: Calculates logarithmic returns.
* `get_portfolio_inputs()`: Calculates mean returns and covariance.
* `calculate_portfolio_performance()`: Calculates the stats for a single portfolio.
* `run_monte_carlo_simulation()`: Runs the 10,000 simulations.
* `print_optimal_portfolio()`: Prints the final text output.
* `plot_efficient_frontier()`: Generates and saves the .png chart.

Unit tests for key logical and mathematical functions (like `calculate_emergency_fund`, `validate_tickers`, and `calculate_portfolio_performance`) are included in `test_project.py`.

