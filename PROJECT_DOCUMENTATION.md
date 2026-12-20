# InvestIQ Project Documentation

## 1. What This Project Does

InvestIQ is an AI-powered smart investment advisor built around a Prolog reasoning engine and a Python Tkinter dashboard. The project takes a user financial profile, evaluates investment suitability, ranks portfolio templates, shows a live market snapshot, explains its reasoning, and provides scenario-based outcome estimates.

The project is designed as a decision-support tool, not an automatic trading bot. It helps a user understand which portfolio style fits them best, why the recommendation was chosen, and how current market conditions may affect the result.

## 2. Main Goal And Benefit

The main goal of the project is to recommend a portfolio strategy that matches a person’s financial profile, risk tolerance, investment horizon, liquidity needs, region preference, and halal preference.

The main benefit is that it turns a set of rules and financial inputs into a clearer, explainable investment recommendation. Instead of giving a generic answer, InvestIQ:

- Scores risk capacity from the profile data
- Compares several portfolio templates
- Explains the recommendation path
- Adds market context when available
- Shows possible best, average, and worst case scenarios
- Helps with rebalancing guidance based on current holdings

In short, it is meant to help a user make more informed and more explainable portfolio decisions.

## 3. Core Features

### 3.1 Portfolio Recommendation

The app collects the following user inputs:

- Age
- Annual income
- Savings
- Risk tolerance
- Investment horizon
- Monthly budget
- Region
- Halal preference
- Liquidity need

It then sends these values into the Prolog knowledge base, which checks portfolio templates and ranks the strongest match.

### 3.2 Risk Assessment

The project does not just use the user’s declared risk tolerance. It also calculates a risk capacity score from age, income, savings, investment horizon, and stated risk appetite. This gives the recommendation more structure than a simple form-based filter.

### 3.3 Portfolio Comparison

The dashboard includes a comparison table that lists the top portfolio templates side by side. It shows:

- Portfolio name
- Risk level
- Confidence
- Expected return range
- Reason for ranking

### 3.4 Scenario Analysis

The scenario panel estimates what the chosen portfolio could look like over time for:

- Best case
- Average case
- Worst case

It uses the selected portfolio’s expected return range and applies a compound-growth calculation to the amount and years entered by the user.

### 3.5 Rebalance Guidance

The app can compare the user’s current stock, bond, and cash percentages against the recommended allocation. It then suggests how the portfolio should shift.

### 3.6 Live Market Snapshot

The project fetches best-effort market data for a small watchlist that includes:

- PSX proxy stocks
- Gold
- USD/PKR

This snapshot is used to add market-aware signals to the recommendation logic.

### 3.7 Reasoning Trace

One of the main strengths of the project is explainability. The app shows a reasoning trace from Prolog so the user can see why a portfolio was selected instead of only seeing the final answer.

### 3.8 Reset And Refresh Actions

The interface also includes utility actions to:

- Refresh market data
- Compare ranked options again
- Recalculate scenarios
- Show a rebalance guide
- Reset the form

## 4. File-By-File Breakdown

### 4.1 `investiq_app.py`

This is the main application file and the heart of the project.

What it does:

- Creates the Tkinter window
- Loads the Prolog knowledge base
- Stores all user input state
- Builds the dashboard-style UI
- Fetches market data
- Sends profile data into Prolog
- Queries recommendations and traces
- Builds comparison, scenario, market, and explanation tabs
- Updates the UI after each action

Important components inside this file:

- `PortfolioRecommendation`: a dataclass used to store recommendation results
- `MarketService`: the data fetch layer for live market snapshot values
- `InvestIQApp`: the main GUI and reasoning coordinator

Important behavior in the app:

- Consults `new_financial_advisor.pl` on startup
- Uses `requests` to reach Yahoo Finance endpoints
- Uses `pyswip` to communicate with SWI-Prolog
- Uses Tkinter and `ttk` for the full interface
- Maintains scrollable left and right sections in the dashboard
- Keeps recommendation, comparison, scenario, and explanation content synchronized

How the file works internally:

- `__init__` creates the root window, loads the knowledge base, initializes state, builds the UI, and refreshes the first market snapshot
- `_init_styles` sets the visual theme for notebooks, tables, and comboboxes
- `_init_state` defines all profile, scenario, and display variables used across the GUI
- `_build_ui`, `_build_header`, `_build_body`, and `_build_footer` assemble the visible application shell
- `_build_profile_card`, `_build_action_card`, and `_build_notes_card` create the left-side input and action panels
- `_build_dashboard` creates the right-side notebook with recommendation, comparison, scenario, market, and explanation tabs
- `_load_profile` validates and converts form values into safe Python types
- `_assert_profile` and `_assert_market_snapshot` convert the current Python state into Prolog facts
- `_query_portfolios`, `_query_risk`, and `_query_trace` pull recommendation results back out of Prolog
- `analyze_portfolio` runs the full recommendation workflow and updates the visible outputs
- `refresh_market` and `_refresh_market_snapshot` update the live quote data
- `run_scenario_analysis`, `compare_options`, and `show_rebalance_guide` trigger focused secondary views
- `reset_form` clears the dashboard and restores the default input state

In practice, this means the Python file is both the user interface layer and the orchestration layer between the form, the Prolog engine, and the market snapshot.

### 4.2 `new_financial_advisor.pl`

This is the active Prolog knowledge base used by the application.

What it does:

- Declares the dynamic facts used at runtime
- Defines asset information such as risk, region, liquidity, and return bands
- Defines portfolio templates with allocation mixes and explanations
- Calculates scoring helpers for age, income, savings, horizon, and liquidity
- Classifies risk capacity
- Applies market bonuses and penalties using asserted market signals
- Generates recommendation logic
- Builds reasoning traces so the app can explain the decision path

In simple terms, this file is the rule engine that decides which portfolio fits best.

More detail on the Prolog side:

- `profile/9` holds the runtime user profile asserted from Python
- `market_signal/4` holds live market conditions fetched by the app
- `reasoning_trace/1` stores explanation steps that can be displayed later
- `asset_info/10` captures asset class attributes such as region, risk, liquidity, halal status, and expected return band
- `portfolio_template/6` defines each portfolio strategy, its risk label, allocation structure, confidence base, and explanation text
- `portfolio_holding/3` defines the asset mix for each template
- scoring predicates like `age_score/2`, `income_score/2`, `savings_score/2`, `horizon_score/2`, and `liquidity_score/2` turn raw inputs into comparable factors
- `risk_capacity/8` combines those factors into a single risk-capacity result and a readable detail string
- `market_bonus/3` adjusts ranking when stock, gold, or forex signals support one strategy more than another
- recommendation rules combine user profile, constraints, and market signals to rank the portfolios and produce the final explanation

So the Prolog file is the reasoning core, not just a static lookup table.

### 4.3 `financial_advisor_gui.py`

This is a small compatibility wrapper.

What it does:

- Imports `main` from `investiq_app.py`
- Runs the app when the file is executed directly

This file exists so the project can still be launched through the older name while the actual UI logic lives in `investiq_app.py`.

### 4.4 `launch_financial_advisor.bat`

This is a Windows launcher script.

What it does:

- Switches to the project folder
- Activates the local `.venv` if available
- Runs `python financial_advisor_gui.py`
- Shows an error message if the app exits with a failure

This is useful for users on Windows who want a one-click style launch method.

### 4.5 `requirements.txt`

This file lists the Python dependencies required by the project.

Current packages:

- `pyswip==0.2.10`
- `matplotlib==3.9.0`
- `requests>=2.31.0`

### 4.6 `README.md`

This is the short project overview and setup guide.

What it does:

- Gives a quick summary of the project
- Lists the core files
- Shows the main features
- Explains basic setup and run steps

### 4.7 `financial_advisor.pl`

This appears to be a legacy or older Prolog file from the earlier version of the project.

Based on the runtime code, it is not the file currently loaded by the app. The active app consults `new_financial_advisor.pl` instead.

### 4.8 `.venv/` and `.venv-1/`

These are local Python virtual environments.

What they do:

- Store installed Python packages
- Keep dependencies isolated from the system Python installation

They are local development artifacts, not source logic.

### 4.9 `__pycache__/`

This folder stores compiled Python bytecode caches.

It is created automatically by Python and is not part of the authored application logic.

### 4.10 `.vscode/`

This folder contains VS Code workspace or editor settings if present.

It affects local editor behavior, not the runtime logic of the advisor itself.

## 5. Technologies Used

### 5.1 Programming Languages

- Python
- Prolog
- Batch script for Windows launcher

### 5.2 Python Libraries And Tools

- `tkinter` for the desktop GUI
- `ttk` for styled widgets
- `pyswip` for Python-to-Prolog integration
- `requests` for HTTP data fetching
- `statistics` and `math` from the Python standard library for calculations
- `dataclasses` for structured recommendation data

### 5.3 External Software Required

To run the project on another PC, you need:

- Python 3.14 or a compatible Python 3 version
- SWI-Prolog installed locally
- A working internet connection for live market snapshots
- The Python packages in `requirements.txt`
- Windows if you want to use the `.bat` launcher, though the Python app itself is not conceptually limited to Windows

### 5.4 Development Environment

- Visual Studio Code or another Python editor
- A Python virtual environment such as `.venv`
- The workspace folder containing the project files

### 5.5 API And Network Details

The project uses one external market data source:

- Yahoo Finance chart endpoint, queried through `requests`

The app builds a URL like a one-month daily chart request and fetches it in `MarketService._fetch_yahoo_chart()`.

What the code extracts from each response:

- Latest close price
- Previous close price
- Percentage change
- Volatility based on the standard deviation of closes
- A simple trend label such as bullish, bearish, or neutral
- Exchange or source name when available

Important behavior:

- No API key is used in the current code
- The request is read-only and used only for market context
- If a symbol fails, the app skips it instead of crashing
- The recommendation engine still works even when market data is unavailable

That means the project is not dependent on a custom backend API. The market layer only enriches the local Prolog decision engine.

## 6. Does It Use Any API

Yes.

The project uses a best-effort web request to Yahoo Finance’s chart endpoint through `requests` in `MarketService`. It does not appear to use a custom service, authentication token, or paid API key.

What that means:

- It does not appear to use a formal paid API key
- It queries Yahoo Finance chart data directly over HTTP
- It uses the response only for market awareness, not trade execution
- If the request fails or a symbol is unavailable, the app falls back gracefully instead of crashing

So the project has both local reasoning and external data usage:

- Local reasoning: Prolog knowledge base
- External data: Yahoo Finance market snapshot requests

## 7. How The Code Works Step By Step

1. `financial_advisor_gui.py` imports `main` from `investiq_app.py`.
2. `main()` creates the Tk root window.
3. `InvestIQApp` starts up and consults `new_financial_advisor.pl` with `pyswip`.
4. The app fetches a first market snapshot using the Yahoo Finance chart endpoint.
5. The user fills in the financial profile on the left side.
6. `_load_profile()` validates the values and converts them into safe numbers or normalized choices.
7. `_assert_profile()` and `_assert_market_snapshot()` push the current state into Prolog.
8. `analyze_portfolio()` queries the Prolog engine for ranked recommendations, risk details, and trace output.
9. The app writes the result into the recommendation panel, comparison table, scenario tab, and reasoning trace.
10. Additional actions such as refresh, comparison, scenario analysis, and rebalance guidance reuse the same recommendation state.

## 8. Code Parts That Do The Main Work

The most important Python pieces are:

- `MarketService._fetch_yahoo_chart()` for live market fetches
- `InvestIQApp._load_profile()` for input validation
- `InvestIQApp._assert_profile()` for sending user facts to Prolog
- `InvestIQApp._assert_market_snapshot()` for sending market facts to Prolog
- `InvestIQApp._query_portfolios()` for getting ranked recommendations
- `InvestIQApp._query_risk()` for getting the risk explanation
- `InvestIQApp._query_trace()` for getting the human-readable reasoning path
- `InvestIQApp.analyze_portfolio()` for orchestrating the full recommendation flow
- `InvestIQApp._populate_compare_tree()` for filling the comparison table
- `InvestIQApp._populate_scenario_preview()` for calculating scenario values
- `InvestIQApp._populate_rebalance_text()` for building rebalance advice
- `InvestIQApp.run_scenario_analysis()` for generating and revealing the scenario tab output

The most important Prolog pieces are:

- `risk_capacity/8` for the risk-capacity score
- `portfolio_suitable/10` for portfolio matching
- `recommend_portfolio/8` for ranking the final results
- `generate_trace/3` for the explanation output

## 9. How The Project Works End To End

1. The user opens the app through `financial_advisor_gui.py` or `launch_financial_advisor.bat`.
2. `investiq_app.py` creates the InvestIQ dashboard.
3. The app loads `new_financial_advisor.pl` with `pyswip`.
4. The user enters profile and allocation details.
5. The app fetches market context from Yahoo Finance when available.
6. The Python layer asserts profile and market facts into Prolog.
7. Prolog evaluates the rules and ranks portfolio templates.
8. The app displays the best match, confidence, explanation trace, comparison table, market snapshot, and scenario analysis.

## 10. Key Data Flow

The data flow is simple:

- UI input enters Python
- Python validates and normalizes the values
- Python asserts facts into Prolog
- Prolog evaluates rules and returns matches
- Python formats the results for the dashboard

This separation is important because it keeps the reasoning logic in Prolog and the presentation logic in Python.

## 11. Why The Project Is Useful

The project is useful because it combines decision rules, financial profile analysis, and readable explanations in one place.

It is especially helpful for:

- Showing how rule-based AI can be used in finance
- Demonstrating Prolog knowledge base reasoning
- Providing a user-friendly investment recommendation interface
- Explaining recommendations instead of hiding the logic
- Adding lightweight market awareness without building a full trading system

## 12. Limitations

This project is a decision-support advisor, not a guarantee of returns.

Important limitations:

- Market data is best-effort and may be unavailable for some symbols
- Yahoo Finance access can change over time
- Recommendations depend on the current rule base and the inputs supplied
- It does not execute trades
- It is not a substitute for professional financial advice

## 13. Setup Checklist For Another PC

To run the project on a different computer, install or provide:

1. Python 3.14 or compatible Python 3
2. SWI-Prolog
3. `pip install -r requirements.txt`
4. The project files in the same folder structure
5. Internet access for live market snapshots

Then run either:

- `python financial_advisor_gui.py`
- or `launch_financial_advisor.bat` on Windows

## 14. Summary

InvestIQ is a Prolog-backed investment advisor with a modern Python dashboard. Its main value is explainable portfolio recommendation: it takes real user inputs, applies rule-based reasoning, optionally blends in live market signals, and presents the result in a readable way.

If you want this project in one sentence: it is a smart, explainable portfolio recommendation system that uses Python for the interface and Prolog for the reasoning.