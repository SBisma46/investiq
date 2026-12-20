# InvestIQ - AI-Powered Smart Investment Advisor

InvestIQ is a Prolog-powered decision support system for investment portfolio selection. It analyzes age, income, savings, risk tolerance, investment horizon, budget, halal preferences, liquidity needs, and market context before ranking portfolio templates.

## Files

- `investiq_app.py`: modern Tkinter dashboard for analysis, comparisons, scenarios, market data, and explanations
- `new_financial_advisor.pl`: InvestIQ Prolog knowledge base and reasoning rules
- `financial_advisor_gui.py`: compatibility wrapper that launches `investiq_app.py`
- `requirements.txt`: Python dependency list

## Features

- Intelligent portfolio recommendation with confidence scoring
- Risk assessment engine that evaluates actual risk capacity
- Portfolio optimization and rebalancing guidance
- Constraint satisfaction for budget, horizon, halal, liquidity, and region preferences
- Reasoning trace that explains the backward chaining path
- Comparison table for top portfolio templates
- Scenario analysis for best, average, and worst cases
- Best-effort live market snapshot for PSX proxies, forex, and gold
- Alerts when the market conditions favor or weaken certain portfolios

## Setup

1. Install SWI-Prolog and make sure `swipl` is available on PATH.
2. Create and activate a Python virtual environment.
3. Install dependencies with `pip install -r requirements.txt`.
4. Run `python financial_advisor_gui.py`.
5. On Windows, you can also double-click `launch_financial_advisor.bat`.

## Notes

- The GUI loads `new_financial_advisor.pl` from the same folder.
- Market data uses best-effort live requests and falls back gracefully when a symbol is unavailable.
- The recommendation logic uses runtime user data and market signals asserted into Prolog.