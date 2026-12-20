%============================================
% InvestIQ Knowledge Base
% AI-powered smart investment advisor using Prolog
%============================================

:- dynamic profile/9.
:- dynamic market_signal/4.
:- dynamic reasoning_trace/1.

% profile(User, Age, Income, Savings, RiskTolerance, Horizon, Budget, Region, Halal, Liquidity)

% ========== ASSET CATALOG ==========

asset_info(stock_index_fund, 'Stock Index Fund', stocks, high, 100000, pakistan, halal, liquid, 12, 18).
asset_info(mutual_fund, 'Mutual Fund', funds, medium, 50000, pakistan, halal, liquid, 10, 15).
asset_info(government_bond, 'Government Bond', bonds, low, 10000, pakistan, halal, medium, 5, 8).
asset_info(islamic_mutual_fund, 'Islamic Mutual Fund', funds, medium, 50000, pakistan, halal, liquid, 9, 14).
asset_info(gold, 'Gold', commodity, medium, 20000, global, halal, liquid, 5, 10).
asset_info(psx_blue_chip, 'PSX Blue Chip', stocks, high, 150000, pakistan, halal, liquid, 13, 21).
asset_info(real_estate_trust, 'REIT', realestate, medium, 250000, pakistan, halal, low, 11, 17).
asset_info(cash_reserve, 'Cash Reserve', cash, low, 0, global, halal, high, 2, 4).

% ========== PORTFOLIO TEMPLATES ==========

portfolio_template(growth_portfolio, 'Growth Portfolio', high, [45, 35, 15, 5], 45, 'Growth-oriented mix for young investors with long horizons.').
portfolio_template(balanced_portfolio, 'Balanced Portfolio', medium, [30, 40, 20, 10], 43, 'Balanced growth with stability for moderate risk profiles.').
portfolio_template(defensive_portfolio, 'Defensive Portfolio', low, [15, 25, 45, 15], 40, 'Capital preservation for conservative investors or short horizons.').
portfolio_template(halal_growth_portfolio, 'Halal Growth Portfolio', high, [40, 40, 15, 5], 46, 'Halal growth mix that favors Islamic funds and PSX equities.').
portfolio_template(liquidity_portfolio, 'Liquidity Portfolio', low, [10, 20, 25, 45], 42, 'Liquidity-first structure for users who need fast access to cash.').
portfolio_template(income_portfolio, 'Income Portfolio', medium, [20, 20, 45, 15], 44, 'Income-focused allocation for stable cash-flow seekers.').
portfolio_template(inflation_hedge_portfolio, 'Inflation Hedge Portfolio', medium, [20, 20, 25, 35], 43, 'Inflation-aware mix with gold and equity exposure.').

portfolio_return_range(growth_portfolio, 12, 18).
portfolio_return_range(balanced_portfolio, 9, 14).
portfolio_return_range(defensive_portfolio, 5, 8).
portfolio_return_range(halal_growth_portfolio, 11, 17).
portfolio_return_range(liquidity_portfolio, 4, 7).
portfolio_return_range(income_portfolio, 8, 13).
portfolio_return_range(inflation_hedge_portfolio, 7, 12).

portfolio_holding(growth_portfolio, stock_index_fund, 45).
portfolio_holding(growth_portfolio, mutual_fund, 35).
portfolio_holding(growth_portfolio, government_bond, 15).
portfolio_holding(growth_portfolio, gold, 5).

portfolio_holding(balanced_portfolio, stock_index_fund, 30).
portfolio_holding(balanced_portfolio, mutual_fund, 40).
portfolio_holding(balanced_portfolio, government_bond, 20).
portfolio_holding(balanced_portfolio, gold, 10).

portfolio_holding(defensive_portfolio, mutual_fund, 25).
portfolio_holding(defensive_portfolio, government_bond, 45).
portfolio_holding(defensive_portfolio, gold, 15).
portfolio_holding(defensive_portfolio, cash_reserve, 15).

portfolio_holding(halal_growth_portfolio, psx_blue_chip, 35).
portfolio_holding(halal_growth_portfolio, islamic_mutual_fund, 40).
portfolio_holding(halal_growth_portfolio, government_bond, 15).
portfolio_holding(halal_growth_portfolio, gold, 10).

portfolio_holding(liquidity_portfolio, islamic_mutual_fund, 30).
portfolio_holding(liquidity_portfolio, government_bond, 25).
portfolio_holding(liquidity_portfolio, cash_reserve, 45).

portfolio_holding(income_portfolio, psx_blue_chip, 20).
portfolio_holding(income_portfolio, mutual_fund, 20).
portfolio_holding(income_portfolio, government_bond, 45).
portfolio_holding(income_portfolio, gold, 15).

portfolio_holding(inflation_hedge_portfolio, stock_index_fund, 20).
portfolio_holding(inflation_hedge_portfolio, mutual_fund, 20).
portfolio_holding(inflation_hedge_portfolio, government_bond, 25).
portfolio_holding(inflation_hedge_portfolio, gold, 35).

% ========== BASIC HELPERS ==========

clear_trace :- retractall(reasoning_trace(_)).
add_trace_step(Step) :- assertz(reasoning_trace(Step)).
get_trace(Trace) :- findall(S, reasoning_trace(S), Trace).

savings_ratio(Savings, Income, Ratio) :-
    Income > 0,
    Ratio is (Savings / Income) * 100.

risk_label_score(conservative, low, 10).
risk_label_score(moderate, medium, 10).
risk_label_score(aggressive, high, 10).
risk_label_score(conservative, medium, 7).
risk_label_score(moderate, high, 7).
risk_label_score(moderate, low, 7).
risk_label_score(aggressive, medium, 7).
risk_label_score(_, _, 3).

age_score(Age, Score) :-
    ( Age < 25 -> Score = 8
    ; Age =< 35 -> Score = 10
    ; Age =< 45 -> Score = 8
    ; Age =< 55 -> Score = 6
    ; Score = 4
    ).

income_score(Income, Score) :-
    ( Income >= 1500000 -> Score = 10
    ; Income >= 900000 -> Score = 9
    ; Income >= 600000 -> Score = 8
    ; Income >= 300000 -> Score = 6
    ; Score = 4
    ).

savings_score(Savings, Income, Score) :-
    savings_ratio(Savings, Income, Ratio),
    ( Ratio >= 40 -> Score = 10
    ; Ratio >= 25 -> Score = 9
    ; Ratio >= 15 -> Score = 8
    ; Ratio >= 8 -> Score = 6
    ; Score = 4
    ).

horizon_score(Horizon, Score) :-
    ( Horizon >= 15 -> Score = 10
    ; Horizon >= 10 -> Score = 9
    ; Horizon >= 7 -> Score = 8
    ; Horizon >= 3 -> Score = 6
    ; Score = 4
    ).

liquidity_score(LiquidityMonths, Score) :-
    ( LiquidityMonths =< 3 -> Score = 10
    ; LiquidityMonths =< 6 -> Score = 8
    ; LiquidityMonths =< 12 -> Score = 6
    ; Score = 4
    ).

classify_risk_score(Score, aggressive) :- Score >= 8.
classify_risk_score(Score, moderate) :- Score >= 5, Score < 8.
classify_risk_score(_, conservative).

risk_capacity(Age, Income, Savings, Horizon, RiskTolerance, Score, Label, Detail) :-
    age_score(Age, AgeScore),
    income_score(Income, IncomeScore),
    savings_score(Savings, Income, SavingsScore),
    horizon_score(Horizon, HorizonScore),
    ( RiskTolerance = aggressive -> ToleranceScore = 10
    ; RiskTolerance = moderate -> ToleranceScore = 7
    ; ToleranceScore = 4
    ),
    Raw is (AgeScore + IncomeScore + SavingsScore + HorizonScore + ToleranceScore) / 5,
    Score is round(Raw * 10) / 10,
    classify_risk_score(Score, Label),
    format(atom(Detail),
           'Age factor ~w/10, income factor ~w/10, savings factor ~w/10, horizon factor ~w/10, stated risk factor ~w/10.',
           [AgeScore, IncomeScore, SavingsScore, HorizonScore, ToleranceScore]).

market_bonus(growth_portfolio, Bonus, Note) :-
    ( market_signal(stock, bullish, Change, _), Change >= 1.0 -> Bonus = 5, Note = 'Equity market is supportive.'
    ; market_signal(stock, bearish, Change, _), Change =< -1.0 -> Bonus = -5, Note = 'Equity market is weak.'
    ; Bonus = 0, Note = 'No strong stock signal.'
    ).
market_bonus(balanced_portfolio, Bonus, Note) :-
    ( market_signal(stock, bullish, Change, _), Change >= 0.5 -> Bonus = 4, Note = 'Stocks are supportive for balanced growth.'
    ; market_signal(stock, bearish, Change, _), Change =< -0.5 -> Bonus = -3, Note = 'Stocks are under pressure.'
    ; Bonus = 1, Note = 'Balanced exposure remains suitable.'
    ).
market_bonus(defensive_portfolio, Bonus, Note) :-
    ( market_signal(stock, bearish, Change, _), Change =< -1.0 -> Bonus = 5, Note = 'Defensive mix is favored by risk-off conditions.'
    ; Bonus = 2, Note = 'Defensive mix remains stable.'
    ).
market_bonus(halal_growth_portfolio, Bonus, Note) :-
    ( market_signal(stock, bullish, Change, _), Change >= 0.5 -> Bonus = 5, Note = 'PSX equities are supportive.'
    ; Bonus = 1, Note = 'Halal growth remains viable.'
    ).
market_bonus(liquidity_portfolio, Bonus, Note) :-
    ( market_signal(forex, bearish, Change, _), abs(Change) >= 0.5 -> Bonus = 4, Note = 'Forex volatility increases the value of cash buffers.'
    ; Bonus = 2, Note = 'Liquidity first remains sensible.'
    ).
market_bonus(income_portfolio, Bonus, Note) :-
    ( market_signal(stock, bullish, Change, _), Change >= 0.5 -> Bonus = 4, Note = 'Income portfolio benefits from stronger equities.'
    ; Bonus = 1, Note = 'Income portfolio stays diversified.'
    ).
market_bonus(inflation_hedge_portfolio, Bonus, Note) :-
    ( market_signal(gold, bullish, Change, _), Change >= 0.5 -> Bonus = 5, Note = 'Gold is supporting inflation protection.'
    ; Bonus = 2, Note = 'Inflation hedge remains diversified.'
    ).
market_bonus(_, 0, 'No live market signal available.').

portfolio_suitable(growth_portfolio, Age, Income, _Savings, RiskTolerance, Horizon, Budget, _Region, _Halal, Liquidity) :-
    Age < 35,
    Income >= 900000,
    Horizon >= 10,
    Budget >= 30000,
    Liquidity >= 3,
    member(RiskTolerance, [moderate, aggressive]).

portfolio_suitable(balanced_portfolio, Age, Income, _Savings, _RiskTolerance, Horizon, Budget, _Region, _Halal, Liquidity) :-
    Age =< 55,
    Income >= 600000,
    Horizon >= 7,
    Budget >= 25000,
    Liquidity >= 3.

portfolio_suitable(defensive_portfolio, _Age, Income, _Savings, RiskTolerance, Horizon, Budget, _Region, _Halal, Liquidity) :-
    Income >= 300000,
    Budget >= 10000,
    (RiskTolerance = conservative ; Horizon < 7 ; Liquidity =< 6).

portfolio_suitable(halal_growth_portfolio, Age, Income, _Savings, RiskTolerance, Horizon, Budget, _Region, yes, Liquidity) :-
    Age < 40,
    Income >= 900000,
    Horizon >= 10,
    Budget >= 30000,
    Liquidity >= 3,
    member(RiskTolerance, [moderate, aggressive]).

portfolio_suitable(liquidity_portfolio, _Age, Income, _Savings, _RiskTolerance, _Horizon, Budget, _Region, _Halal, Liquidity) :-
    Income >= 300000,
    Budget >= 10000,
    Liquidity =< 3.

portfolio_suitable(income_portfolio, _Age, Income, Savings, RiskTolerance, Horizon, Budget, _Region, _Halal, Liquidity) :-
    Income >= 1500000,
    Savings >= 300000,
    Horizon >= 5,
    Budget >= 40000,
    Liquidity >= 3,
    member(RiskTolerance, [moderate, aggressive]).

portfolio_suitable(inflation_hedge_portfolio, Age, Income, Savings, RiskTolerance, Horizon, Budget, _Region, _Halal, Liquidity) :-
    Age >= 22,
    Income >= 600000,
    savings_ratio(Savings, Income, Ratio),
    Ratio >= 20,
    Horizon >= 5,
    Budget >= 20000,
    Liquidity >= 3,
    member(RiskTolerance, [moderate, aggressive]).

compose_reason(TemplateReason, RiskTol, Horizon, Halal, Region, MarketNote, Reason) :-
    format(atom(Reason),
           '~w User risk: ~w, horizon: ~w years, halal: ~w, region: ~w. Market note: ~w',
           [TemplateReason, RiskTol, Horizon, Halal, Region, MarketNote]).

% ========== CORE RECOMMENDATION RULE ==========

recommend_portfolio(User, Key, Confidence, Reason, Allocation, RiskLabel, LowReturn, HighReturn) :-
    profile(User, Age, Income, Savings, RiskTolerance, Horizon, Budget, Region, Halal, Liquidity),
    portfolio_template(Key, _Label, RiskLabel, Allocation, BaseConfidence, TemplateReason),
    portfolio_return_range(Key, LowReturn, HighReturn),
    portfolio_suitable(Key, Age, Income, Savings, RiskTolerance, Horizon, Budget, Region, Halal, Liquidity),
    age_score(Age, AgeScore),
    income_score(Income, IncomeScore),
    savings_score(Savings, Income, SavingsScore),
    horizon_score(Horizon, HorizonScore),
    risk_label_score(RiskTolerance, RiskLabel, RiskScore),
    market_bonus(Key, MarketScore, MarketNote),
    RawConfidence is BaseConfidence + AgeScore + IncomeScore + SavingsScore + HorizonScore + RiskScore + MarketScore,
    Confidence is max(50, min(99, RawConfidence)),
    compose_reason(TemplateReason, RiskTolerance, Horizon, Halal, Region, MarketNote, Reason).

% ========== RISK ASSESSMENT ==========

risk_assessment(User, Score, Label, Detail) :-
    profile(User, Age, Income, Savings, RiskTolerance, Horizon, _Budget, _Region, _Halal, Liquidity),
    risk_capacity(Age, Income, Savings, Horizon, RiskTolerance, Score, Label, BaseDetail),
    liquidity_score(Liquidity, LiquidityScore),
    format(atom(Detail), '~w Liquidity buffer score: ~w/10.', [BaseDetail, LiquidityScore]).

% ========== REASONING TRACE ==========

generate_trace(User, Key, TraceText) :-
    clear_trace,
    profile(User, Age, Income, Savings, RiskTolerance, Horizon, Budget, Region, Halal, Liquidity),
    add_trace_step('GOAL: recommend_portfolio(user1, Key, Confidence, Reason, Allocation)'),
    format(atom(Step1), 'Profile loaded -> age=~w income=~w savings=~w risk=~w horizon=~w budget=~w region=~w halal=~w liquidity=~w', [Age, Income, Savings, RiskTolerance, Horizon, Budget, Region, Halal, Liquidity]),
    add_trace_step(Step1),
    risk_capacity(Age, Income, Savings, Horizon, RiskTolerance, RiskScore, RiskLabel, RiskDetail),
    format(atom(Step2), 'Risk capacity -> score=~w/10 label=~w. ~w', [RiskScore, RiskLabel, RiskDetail]),
    add_trace_step(Step2),
    portfolio_template(Key, Label, Band, Allocation, BaseConfidence, _TemplateReason),
    format(atom(Step3), 'Template matched -> ~w (~w). Base confidence ~w. Allocation ~w.', [Label, Band, BaseConfidence, Allocation]),
    add_trace_step(Step3),
    market_bonus(Key, MarketScore, MarketNote),
    format(atom(Step4), 'Market adjustment -> ~w points. ~w', [MarketScore, MarketNote]),
    add_trace_step(Step4),
    portfolio_suitable(Key, Age, Income, Savings, RiskTolerance, Horizon, Budget, Region, Halal, Liquidity),
    add_trace_step('Constraint check -> passed all suitability rules.'),
    Raw is BaseConfidence + MarketScore,
    format(atom(Step5), 'Conclusion -> raw confidence anchor ~w before profile bonuses.', [Raw]),
    add_trace_step(Step5),
    add_trace_step('Backward chaining complete.'),
    get_trace(Steps),
    atomic_list_concat(Steps, '\n', TraceText).
