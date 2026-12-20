% Original financial advisor knowledge base.
% Kept as a reference implementation.

income_stability(steady).
income_stability(unsteady).

savings(X) :-
    X >= 5000.

can_invest :-
    amount_saved(X),
    X >= 5000,
    earnings(Y, steady),
    Y >= 15000.

investment(stock) :-
    amount_saved(X),
    X >= 20000,
    earnings(Y, steady),
    Y >= 15000,
    numDependents(N),
    Y >= 4000 * N.

investment(savings) :-
    amount_saved(X),
    X < 20000.

investment(combo) :-
    amount_saved(X),
    X >= 20000,
    earnings(Y, steady),
    Y < 15000.