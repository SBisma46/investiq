import os
import math
import statistics
import tkinter as tk
from dataclasses import dataclass, field
from tkinter import messagebox, ttk
from urllib.parse import quote

import requests
from pyswip import Prolog


@dataclass
class PortfolioRecommendation:
    key: str
    label: str
    risk_label: str
    confidence: float
    reason: str
    allocation: list[int]
    low_return: float
    high_return: float
    holdings: list[tuple[str, int]] = field(default_factory=list)


class MarketService:
    WATCHLIST = [
        ("HBL.KS", "HBL", "stock"),
        ("MCB.KS", "MCB", "stock"),
        ("OGDC.KS", "OGDC", "stock"),
        ("PSO.KS", "PSO", "stock"),
        ("GC=F", "Gold Futures", "gold"),
        ("USDPKR=X", "USD/PKR", "forex"),
    ]

    def fetch_snapshot(self):
        snapshot = []
        for symbol, label, category in self.WATCHLIST:
            item = self._fetch_yahoo_chart(symbol, label, category)
            if item is not None:
                snapshot.append(item)
        return snapshot

    def _fetch_yahoo_chart(self, symbol, label, category):
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(symbol)}?interval=1d&range=1mo"
        headers = {"User-Agent": "Mozilla/5.0"}
        try:
            response = requests.get(url, headers=headers, timeout=6)
            response.raise_for_status()
            payload = response.json()
            result = payload.get("chart", {}).get("result", [])
            if not result:
                return None

            block = result[0]
            meta = block.get("meta", {})
            close_values = block.get("indicators", {}).get("quote", [{}])[0].get("close", [])
            valid = [value for value in close_values if value is not None]
            if not valid:
                return None

            last_price = float(valid[-1])
            prev_price = float(valid[-2]) if len(valid) > 1 else last_price
            change_pct = ((last_price - prev_price) / prev_price * 100) if prev_price else 0.0
            volatility = statistics.pstdev(valid) / last_price * 100 if len(valid) > 2 and last_price else 0.0
            trend = "bullish" if change_pct >= 1.5 else "bearish" if change_pct <= -1.5 else "neutral"

            return {
                "symbol": symbol,
                "label": label,
                "category": category,
                "price": round(last_price, 2),
                "change_pct": round(change_pct, 2),
                "volatility": round(volatility, 2),
                "trend": trend,
                "source": meta.get("exchangeName", "Yahoo Finance"),
            }
        except Exception:
            return None


class InvestIQApp:
    def __init__(self, root):
        self.root = root
        self.root.title("InvestIQ - AI-Powered Smart Investment Advisor")
        self.root.geometry("1420x920")
        self.root.minsize(1260, 840)
        self.root.configure(bg="#e9eef5")

        self.prolog = Prolog()
        knowledge_base = os.path.join(os.path.dirname(__file__), "new_financial_advisor.pl")
        self.prolog.consult(knowledge_base)

        self.market_service = MarketService()
        self.market_snapshot = []
        self.recommendations = []
        self.top_recommendation = None

        self._init_styles()
        self._init_state()
        self._build_ui()
        self._refresh_market_snapshot(silent=True)

    def _init_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("TNotebook", background="#e9eef5", borderwidth=0)
        style.configure("TNotebook.Tab", padding=(16, 10), font=("Segoe UI", 10, "bold"))
        style.map("TNotebook.Tab", background=[("selected", "#ffffff")])

        style.configure("Treeview", font=("Segoe UI", 9), rowheight=27)
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))

        style.configure("InvestIQ.TCombobox", padding=6)
        style.map("InvestIQ.TCombobox", fieldbackground=[("readonly", "white")])

    def _init_state(self):
        self.age_var = tk.StringVar(value="28")
        self.income_var = tk.StringVar(value="1200000")
        self.savings_var = tk.StringVar(value="450000")
        self.risk_var = tk.StringVar(value="moderate")
        self.horizon_var = tk.StringVar(value="15")
        self.budget_var = tk.StringVar(value="50000")
        self.region_var = tk.StringVar(value="Pakistan")
        self.halal_var = tk.BooleanVar(value=True)
        self.liquidity_var = tk.StringVar(value="6")
        self.current_stocks_var = tk.StringVar(value="45")
        self.current_bonds_var = tk.StringVar(value="35")
        self.current_cash_var = tk.StringVar(value="20")
        self.scenario_amount_var = tk.StringVar(value="100000")
        self.scenario_years_var = tk.StringVar(value="5")

        self.metric_vars = {
            "risk": tk.StringVar(value="-"),
            "score": tk.StringVar(value="-"),
            "confidence": tk.StringVar(value="-"),
            "portfolio": tk.StringVar(value="-"),
        }

        self.summary_text = tk.StringVar(value="Enter your profile and analyze your portfolio.")

    def _build_ui(self):
        self._build_header()
        self._build_body()
        self._build_footer()

    def _build_header(self):
        header = tk.Frame(self.root, bg="#111827", height=124)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        inner = tk.Frame(header, bg="#111827")
        inner.pack(fill=tk.BOTH, expand=True, padx=26, pady=18)

        tk.Label(
            inner,
            text="InvestIQ",
            font=("Segoe UI", 24, "bold"),
            bg="#111827",
            fg="white",
        ).pack(anchor=tk.W)

        tk.Label(
            inner,
            text="AI-powered smart investment advisor driven by Prolog reasoning",
            font=("Segoe UI", 10),
            bg="#111827",
            fg="#cbd5e1",
        ).pack(anchor=tk.W, pady=(2, 0))

        badge_row = tk.Frame(inner, bg="#111827")
        badge_row.pack(anchor=tk.W, pady=(12, 0))
        for text, color in [
            ("Portfolio Optimization", "#2563eb"),
            ("Risk Assessment", "#0f766e"),
            ("Market Intelligence", "#b45309"),
        ]:
            tk.Label(
                badge_row,
                text=text,
                font=("Segoe UI", 9, "bold"),
                bg=color,
                fg="white",
                padx=12,
                pady=4,
            ).pack(side=tk.LEFT, padx=(0, 8))

    def _build_body(self):
        container = tk.Frame(self.root, bg="#e9eef5")
        container.pack(fill=tk.BOTH, expand=True, padx=20, pady=18)

        canvas = tk.Canvas(container, bg="#e9eef5", highlightthickness=0)
        v_scroll = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=v_scroll.set)

        v_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        content = tk.Frame(canvas, bg="#e9eef5")
        content_id = canvas.create_window((0, 0), window=content, anchor="nw")

        def refresh_scrollregion(_event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def sync_width(_event):
            canvas.itemconfigure(content_id, width=_event.width)

        content.bind("<Configure>", refresh_scrollregion)
        canvas.bind("<Configure>", sync_width)

        self._active_scroll_canvas = canvas

        def on_mousewheel(event):
            target = getattr(self, "_active_scroll_canvas", canvas)
            target.yview_scroll(int(-1 * (event.delta / 120)), "units")

        def activate_main_scroll(_event):
            self._active_scroll_canvas = canvas

        canvas.bind("<Enter>", activate_main_scroll)

        content.grid_columnconfigure(0, weight=0)
        content.grid_columnconfigure(1, weight=1)
        content.grid_rowconfigure(0, weight=1)

        left_shell = tk.Frame(content, bg="#e9eef5", width=390)
        left_shell.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        left_shell.grid_propagate(False)

        left_canvas = tk.Canvas(left_shell, bg="#e9eef5", highlightthickness=0)
        left_scroll = ttk.Scrollbar(left_shell, orient="vertical", command=left_canvas.yview)
        left_canvas.configure(yscrollcommand=left_scroll.set)
        left_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        left_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        left = tk.Frame(left_canvas, bg="#e9eef5")
        left_window = left_canvas.create_window((0, 0), window=left, anchor="nw")

        def refresh_left_scrollregion(_event=None):
            left_canvas.configure(scrollregion=left_canvas.bbox("all"))

        def sync_left_width(event):
            left_canvas.itemconfigure(left_window, width=event.width)

        left.bind("<Configure>", refresh_left_scrollregion)
        left_canvas.bind("<Configure>", sync_left_width)

        def activate_left_scroll(_event):
            self._active_scroll_canvas = left_canvas

        left_canvas.bind("<Enter>", activate_left_scroll)
        self.root.bind_all("<MouseWheel>", on_mousewheel)

        right = tk.Frame(content, bg="#e9eef5")
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_rowconfigure(1, weight=1)
        right.grid_columnconfigure(0, weight=1)

        self._build_profile_card(left)
        self._build_action_card(left)
        self._build_notes_card(left)
        self._build_dashboard(right)

    def _card(self, parent, title, subtitle=None, fill=tk.X, pady=0):
        frame = tk.Frame(parent, bg="white", highlightthickness=1, highlightbackground="#d8e0ea")
        frame.pack(fill=fill, pady=pady)
        header = tk.Frame(frame, bg="white")
        header.pack(fill=tk.X, padx=18, pady=(16, 8))
        tk.Label(header, text=title, font=("Segoe UI", 12, "bold"), bg="white", fg="#17324d").pack(anchor=tk.W)
        if subtitle:
            tk.Label(header, text=subtitle, font=("Segoe UI", 9), bg="white", fg="#5f6f82").pack(anchor=tk.W, pady=(2, 0))
        body = tk.Frame(frame, bg="white")
        body.pack(fill=tk.BOTH, expand=True, padx=18, pady=(0, 18))
        return frame, body

    def _metric(self, parent, title, value_var, accent):
        frame = tk.Frame(parent, bg="#f8fbff", highlightthickness=1, highlightbackground="#d7e1ec")
        frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=6)
        tk.Frame(frame, bg=accent, height=4).pack(fill=tk.X)
        tk.Label(frame, text=title, font=("Segoe UI", 9, "bold"), bg="#f8fbff", fg="#5a6b7d").pack(anchor=tk.W, padx=14, pady=(10, 2))
        tk.Label(frame, textvariable=value_var, font=("Segoe UI", 12, "bold"), bg="#f8fbff", fg="#102334", wraplength=220, justify=tk.LEFT).pack(anchor=tk.W, padx=14, pady=(0, 12))

    def _build_profile_card(self, parent):
        _, body = self._card(
            parent,
            "Your Financial Profile",
            "Enter the inputs used by the Prolog engine.",
            pady=(0, 14),
        )

        rows = [
            ("Age", tk.Entry(body, textvariable=self.age_var, width=14)),
            ("Annual Income (PKR)", tk.Entry(body, textvariable=self.income_var, width=14)),
            ("Savings (PKR)", tk.Entry(body, textvariable=self.savings_var, width=14)),
            (
                "Risk Tolerance",
                ttk.Combobox(
                    body,
                    textvariable=self.risk_var,
                    values=["conservative", "moderate", "aggressive"],
                    state="readonly",
                    width=13,
                    style="InvestIQ.TCombobox",
                ),
            ),
            ("Investment Horizon (years)", tk.Entry(body, textvariable=self.horizon_var, width=14)),
            ("Monthly Budget (PKR)", tk.Entry(body, textvariable=self.budget_var, width=14)),
            (
                "Region",
                ttk.Combobox(
                    body,
                    textvariable=self.region_var,
                    values=["Pakistan", "Global"],
                    state="readonly",
                    width=13,
                    style="InvestIQ.TCombobox",
                ),
            ),
            ("Liquidity Need (months)", tk.Entry(body, textvariable=self.liquidity_var, width=14)),
        ]

        for index, (label, widget) in enumerate(rows):
            tk.Label(body, text=label, font=("Segoe UI", 10), bg="white", fg="#17324d").grid(row=index, column=0, sticky=tk.W, pady=8, padx=(0, 14))
            if isinstance(widget, ttk.Combobox):
                widget.configure(style="InvestIQ.TCombobox")
            else:
                widget.configure(font=("Segoe UI", 10))
            widget.grid(row=index, column=1, sticky=tk.EW, pady=8)

        body.grid_columnconfigure(1, weight=1)

        current_portfolio = tk.LabelFrame(body, text="Current Portfolio (optional)", font=("Segoe UI", 10, "bold"), bg="white", fg="#17324d")
        current_portfolio.grid(row=len(rows), column=0, columnspan=2, sticky=tk.EW, pady=(14, 0))

        current_rows = [
            ("Stocks %", self.current_stocks_var),
            ("Bonds %", self.current_bonds_var),
            ("Cash %", self.current_cash_var),
        ]
        for idx, (label, variable) in enumerate(current_rows):
            tk.Label(current_portfolio, text=label, bg="white").grid(row=0, column=idx * 2, sticky=tk.W, padx=(12, 4), pady=10)
            tk.Entry(current_portfolio, textvariable=variable, width=8).grid(row=0, column=idx * 2 + 1, sticky=tk.W, padx=(0, 12), pady=10)

    def _build_action_card(self, parent):
        _, body = self._card(parent, "Actions", "Analyze, refresh market data, compare options, or reset.", pady=(0, 14))
        body.grid_columnconfigure(0, weight=1)
        body.grid_columnconfigure(1, weight=1)

        actions = [
            ("Analyze Portfolio", self.analyze_portfolio, "#2563eb", 0, 0, 2),
            ("Refresh Market", self.refresh_market, "#0f766e", 1, 0, 1),
            ("Compare Options", self.compare_options, "#7c3aed", 1, 1, 1),
            ("Scenario Analysis", self.run_scenario_analysis, "#db8f00", 2, 0, 1),
            ("Rebalance Guide", self.show_rebalance_guide, "#be5c16", 2, 1, 1),
            ("Reset", self.reset_form, "#64748b", 3, 0, 2),
        ]

        for text, command, color, row, column, colspan in actions:
            tk.Button(
                body,
                text=text,
                command=command,
                bg=color,
                fg="white",
                activebackground=color,
                activeforeground="white",
                font=("Segoe UI", 10, "bold"),
                relief=tk.FLAT,
                bd=0,
                padx=12,
                pady=12,
                cursor="hand2",
            ).grid(row=row, column=column, columnspan=colspan, sticky=tk.EW, padx=6, pady=6)

    def _build_notes_card(self, parent):
        _, body = self._card(
            parent,
            "Quick Notes",
            "The advisor combines Prolog rules, live market signals, and portfolio templates.",
            pady=(0, 0),
        )
        notes = (
            "InvestIQ evaluates age, income, savings, horizon, risk tolerance, halal preferences, liquidity, "
            "and region. It then ranks portfolio templates, builds an explanation trace, and compares the top options."
        )
        tk.Label(body, text=notes, wraplength=340, justify=tk.LEFT, bg="white", fg="#425466", font=("Segoe UI", 10)).pack(anchor=tk.W)

    def _build_dashboard(self, parent):
        overview_card, overview_body = self._card(
            parent,
            "InvestIQ Dashboard",
            "Top recommendation, comparison, scenarios, market data, and explanations.",
            pady=(0, 14),
        )

        metrics_row = tk.Frame(overview_body, bg="white")
        metrics_row.pack(fill=tk.X, pady=(0, 12))
        self._metric(metrics_row, "Best Match", self.metric_vars["portfolio"], "#2563eb")
        self._metric(metrics_row, "Risk Profile", self.metric_vars["risk"], "#0f766e")
        self._metric(metrics_row, "Risk Score", self.metric_vars["score"], "#7c3aed")
        self._metric(metrics_row, "Confidence", self.metric_vars["confidence"], "#be5c16")

        notebook = ttk.Notebook(overview_body)
        notebook.pack(fill=tk.BOTH, expand=True)
        self.dashboard_notebook = notebook

        self.overview_tab = ttk.Frame(notebook)
        self.compare_tab = ttk.Frame(notebook)
        self.scenario_tab = ttk.Frame(notebook)
        self.market_tab = ttk.Frame(notebook)
        self.explain_tab = ttk.Frame(notebook)

        notebook.add(self.overview_tab, text="Recommendation")
        notebook.add(self.compare_tab, text="Comparison")
        notebook.add(self.scenario_tab, text="Scenarios")
        notebook.add(self.market_tab, text="Market Data")
        notebook.add(self.explain_tab, text="Why This?")

        self._build_overview_tab(self.overview_tab)
        self._build_compare_tab(self.compare_tab)
        self._build_scenario_tab(self.scenario_tab)
        self._build_market_tab(self.market_tab)
        self._build_explain_tab(self.explain_tab)

    def _build_overview_tab(self, parent):
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(1, weight=1)

        summary = tk.Frame(parent, bg="white", highlightthickness=1, highlightbackground="#d8e0ea")
        summary.grid(row=0, column=0, sticky=tk.EW, pady=(0, 12))
        self.summary_text_widget = tk.Label(
            summary,
            textvariable=self.summary_text,
            wraplength=760,
            justify=tk.LEFT,
            bg="white",
            fg="#17324d",
            font=("Segoe UI", 10),
            padx=16,
            pady=12,
        )
        self.summary_text_widget.pack(fill=tk.X)

        result_card = tk.Frame(parent, bg="white", highlightthickness=1, highlightbackground="#d8e0ea")
        result_card.grid(row=1, column=0, sticky="nsew")
        result_header = tk.Frame(result_card, bg="white")
        result_header.pack(fill=tk.X, padx=16, pady=(14, 8))
        tk.Label(result_header, text="Recommendation Output", bg="white", fg="#17324d", font=("Segoe UI", 12, "bold")).pack(anchor=tk.W)
        tk.Label(result_header, text="Detailed analysis and reasoning trace", bg="white", fg="#5f6f82", font=("Segoe UI", 9)).pack(anchor=tk.W, pady=(2, 0))

        text_frame = tk.Frame(result_card, bg="white")
        text_frame.pack(fill=tk.BOTH, expand=True, padx=16, pady=(0, 16))
        self.output_text = tk.Text(text_frame, font=("Consolas", 10), bg="#f8fbff", fg="#102334", wrap=tk.WORD, relief=tk.FLAT)
        self.output_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        output_scroll = tk.Scrollbar(text_frame, command=self.output_text.yview)
        output_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.output_text.config(yscrollcommand=output_scroll.set)

    def _build_compare_tab(self, parent):
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(1, weight=1)
        top = tk.Frame(parent, bg="white", highlightthickness=1, highlightbackground="#d8e0ea")
        top.grid(row=0, column=0, sticky=tk.EW, pady=(0, 12))
        tk.Label(top, text="Portfolio Comparison", bg="white", fg="#17324d", font=("Segoe UI", 12, "bold")).pack(anchor=tk.W, padx=16, pady=(14, 4))
        tk.Label(top, text="Side-by-side ranking of the strongest portfolio templates.", bg="white", fg="#5f6f82", font=("Segoe UI", 9)).pack(anchor=tk.W, padx=16, pady=(0, 12))

        columns = ("portfolio", "risk", "confidence", "return", "reason")
        self.compare_tree = ttk.Treeview(parent, columns=columns, show="headings", height=12)
        headings = {
            "portfolio": "Portfolio",
            "risk": "Risk",
            "confidence": "Confidence",
            "return": "Expected Return",
            "reason": "Reason",
        }
        widths = {"portfolio": 180, "risk": 110, "confidence": 90, "return": 120, "reason": 380}
        for col in columns:
            self.compare_tree.heading(col, text=headings[col])
            self.compare_tree.column(col, width=widths[col], anchor=tk.W)
        self.compare_tree.grid(row=1, column=0, sticky="nsew")
        compare_scroll = ttk.Scrollbar(parent, orient="vertical", command=self.compare_tree.yview)
        compare_scroll.grid(row=1, column=1, sticky="ns")
        self.compare_tree.config(yscrollcommand=compare_scroll.set)

    def _build_scenario_tab(self, parent):
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_columnconfigure(1, weight=1)
        left = tk.Frame(parent, bg="white", highlightthickness=1, highlightbackground="#d8e0ea")
        right = tk.Frame(parent, bg="white", highlightthickness=1, highlightbackground="#d8e0ea")
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        right.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        tk.Label(left, text="Scenario Inputs", bg="white", fg="#17324d", font=("Segoe UI", 12, "bold")).pack(anchor=tk.W, padx=16, pady=(14, 8))
        form = tk.Frame(left, bg="white")
        form.pack(fill=tk.X, padx=16, pady=(0, 14))
        for row, (label, var) in enumerate([
            ("Invest amount (PKR)", self.scenario_amount_var),
            ("Years", self.scenario_years_var),
        ]):
            tk.Label(form, text=label, bg="white").grid(row=row, column=0, sticky=tk.W, pady=8)
            tk.Entry(form, textvariable=var, width=18).grid(row=row, column=1, sticky=tk.W, padx=(12, 0), pady=8)

        tk.Button(left, text="Calculate Scenarios", command=self.run_scenario_analysis, bg="#2563eb", fg="white", relief=tk.FLAT, padx=14, pady=10).pack(anchor=tk.W, padx=16, pady=(0, 16))
        self.scenario_output = tk.Text(right, font=("Consolas", 10), bg="#f8fbff", fg="#102334", wrap=tk.WORD, relief=tk.FLAT)
        self.scenario_output.pack(fill=tk.BOTH, expand=True, padx=16, pady=16)

    def _build_market_tab(self, parent):
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(1, weight=1)
        top = tk.Frame(parent, bg="white", highlightthickness=1, highlightbackground="#d8e0ea")
        top.grid(row=0, column=0, sticky=tk.EW, pady=(0, 12))
        tk.Label(top, text="Live Market Snapshot", bg="white", fg="#17324d", font=("Segoe UI", 12, "bold")).pack(anchor=tk.W, padx=16, pady=(14, 4))
        tk.Label(top, text="Best-effort quote feed for PSX proxies, forex, and gold.", bg="white", fg="#5f6f82", font=("Segoe UI", 9)).pack(anchor=tk.W, padx=16, pady=(0, 12))

        columns = ("symbol", "price", "change", "volatility", "trend")
        self.market_tree = ttk.Treeview(parent, columns=columns, show="headings", height=10)
        for col, heading, width in [
            ("symbol", "Symbol", 180),
            ("price", "Price", 120),
            ("change", "Change %", 120),
            ("volatility", "Volatility", 120),
            ("trend", "Trend", 120),
        ]:
            self.market_tree.heading(col, text=heading)
            self.market_tree.column(col, width=width, anchor=tk.W)
        self.market_tree.grid(row=1, column=0, sticky="nsew")
        market_scroll = ttk.Scrollbar(parent, orient="vertical", command=self.market_tree.yview)
        market_scroll.grid(row=1, column=1, sticky="ns")
        self.market_tree.config(yscrollcommand=market_scroll.set)

        bottom = tk.Frame(parent, bg="white", highlightthickness=1, highlightbackground="#d8e0ea")
        bottom.grid(row=2, column=0, sticky=tk.EW, pady=(12, 0))
        tk.Label(bottom, text="Alerts", bg="white", fg="#17324d", font=("Segoe UI", 12, "bold")).pack(anchor=tk.W, padx=16, pady=(14, 4))
        self.alerts_box = tk.Listbox(bottom, height=6, bg="#f8fbff", fg="#102334", relief=tk.FLAT)
        self.alerts_box.pack(fill=tk.BOTH, expand=True, padx=16, pady=(0, 16))

    def _build_explain_tab(self, parent):
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(0, weight=1)
        self.trace_text = tk.Text(parent, font=("Consolas", 10), bg="#f8fbff", fg="#102334", wrap=tk.WORD, relief=tk.FLAT)
        self.trace_text.grid(row=0, column=0, sticky="nsew", padx=12, pady=12)
        trace_scroll = ttk.Scrollbar(parent, orient="vertical", command=self.trace_text.yview)
        trace_scroll.grid(row=0, column=1, sticky="ns")
        self.trace_text.config(yscrollcommand=trace_scroll.set)

    def _build_footer(self):
        footer = tk.Frame(self.root, bg="#111827", height=42)
        footer.pack(fill=tk.X)
        footer.pack_propagate(False)
        tk.Label(footer, text="Prolog-powered investment reasoning with live market context", bg="#111827", fg="#cbd5e1", font=("Segoe UI", 9)).pack(pady=9)

    def _safe_int(self, value, field_name, minimum=None, maximum=None):
        try:
            parsed = int(str(value).strip())
        except ValueError as exc:
            raise ValueError(f"{field_name} must be a whole number") from exc
        if minimum is not None and parsed < minimum:
            raise ValueError(f"{field_name} must be at least {minimum}")
        if maximum is not None and parsed > maximum:
            raise ValueError(f"{field_name} must be at most {maximum}")
        return parsed

    def _safe_float(self, value, field_name, minimum=None, maximum=None):
        try:
            parsed = float(str(value).strip())
        except ValueError as exc:
            raise ValueError(f"{field_name} must be a number") from exc
        if minimum is not None and parsed < minimum:
            raise ValueError(f"{field_name} must be at least {minimum}")
        if maximum is not None and parsed > maximum:
            raise ValueError(f"{field_name} must be at most {maximum}")
        return parsed

    def _load_profile(self):
        age = self._safe_int(self.age_var.get(), "Age", 18, 100)
        income = self._safe_float(self.income_var.get(), "Annual income", 0)
        savings = self._safe_float(self.savings_var.get(), "Savings", 0)
        horizon = self._safe_int(self.horizon_var.get(), "Investment horizon", 1, 50)
        budget = self._safe_float(self.budget_var.get(), "Monthly budget", 0)
        liquidity = self._safe_int(self.liquidity_var.get(), "Liquidity need", 0, 24)
        risk = self.risk_var.get().strip().lower()
        if risk not in {"conservative", "moderate", "aggressive"}:
            raise ValueError("Risk tolerance must be conservative, moderate, or aggressive")
        region = self.region_var.get().strip().lower()
        if region not in {"pakistan", "global"}:
            raise ValueError("Region must be Pakistan or Global")
        halal = "yes" if self.halal_var.get() else "no"
        return {
            "age": age,
            "income": income,
            "savings": savings,
            "risk": risk,
            "horizon": horizon,
            "budget": budget,
            "region": region,
            "halal": halal,
            "liquidity": liquidity,
        }

    def _clear_dynamic_facts(self):
        list(self.prolog.query("retractall(profile(_,_,_,_,_,_,_,_,_))"))
        list(self.prolog.query("retractall(market_signal(_,_,_,_))"))
        list(self.prolog.query("retractall(reasoning_trace(_))"))

    def _assert_profile(self, profile):
        self._clear_dynamic_facts()
        fact = (
            f"profile(user1, {profile['age']}, {int(profile['income'])}, {int(profile['savings'])}, "
            f"{profile['risk']}, {profile['horizon']}, {int(profile['budget'])}, {profile['region']}, {profile['halal']}, {profile['liquidity']})"
        )
        self.prolog.assertz(fact)

    def _assert_market_snapshot(self):
        for item in self.market_snapshot:
            trend = item["trend"]
            self.prolog.assertz(
                f"market_signal({item['category']}, {trend}, {item['change_pct']}, {item['volatility']})"
            )

    def _query_portfolios(self):
        query = (
            "recommend_portfolio(user1, Key, Confidence, Reason, Allocation, RiskLabel, LowReturn, HighReturn)"
        )
        results = []
        for result in list(self.prolog.query(query)):
            holdings = []
            holding_query = f"portfolio_holding({result['Key']}, Asset, Percent)"
            for holding in list(self.prolog.query(holding_query)):
                holdings.append((str(holding["Asset"]).replace("_", " ").title(), int(holding["Percent"])))
            results.append(
                PortfolioRecommendation(
                    key=str(result["Key"]),
                    label=str(result["Key"]).replace("_", " ").title(),
                    risk_label=str(result["RiskLabel"]),
                    confidence=float(result["Confidence"]),
                    reason=str(result["Reason"]),
                    allocation=[int(item) for item in result["Allocation"]],
                    low_return=float(result["LowReturn"]),
                    high_return=float(result["HighReturn"]),
                    holdings=holdings,
                )
            )
        return sorted(results, key=lambda item: item.confidence, reverse=True)

    def _query_risk(self):
        result = self._first_result("risk_assessment(user1, Score, Label, Detail)")
        if not result:
            return None
        return {
            "score": float(result["Score"]),
            "label": str(result["Label"]),
            "detail": str(result["Detail"]),
        }

    def _query_trace(self, portfolio_key):
        result = self._first_result(f"generate_trace(user1, {portfolio_key}, TraceText)")
        return str(result["TraceText"]) if result else "No reasoning trace available."

    def _first_result(self, goal):
        results = list(self.prolog.query(goal))
        return results[0] if results else None

    def _update_text_widget(self, widget, text):
        widget.config(state=tk.NORMAL)
        widget.delete(1.0, tk.END)
        widget.insert(1.0, text)
        widget.config(state=tk.NORMAL)

    def _update_market_widgets(self):
        for row in self.market_tree.get_children():
            self.market_tree.delete(row)
        for item in self.market_snapshot:
            self.market_tree.insert(
                "",
                tk.END,
                values=(
                    item["label"],
                    f"{item['price']:.2f}",
                    f"{item['change_pct']:+.2f}%",
                    f"{item['volatility']:.2f}%",
                    item["trend"],
                ),
            )

        self.alerts_box.delete(0, tk.END)
        alerts = self._build_alerts()
        for alert in alerts:
            self.alerts_box.insert(tk.END, alert)

    def _build_alerts(self):
        alerts = []
        for item in self.market_snapshot:
            if item["trend"] == "bullish" and item["category"] == "stock":
                alerts.append(f"{item['label']}: bullish stock signal, growth portfolios get a boost.")
            elif item["trend"] == "bearish" and item["category"] == "stock":
                alerts.append(f"{item['label']}: stock weakness detected, defensive allocation may be safer.")
            elif item["category"] == "gold" and item["trend"] == "bullish":
                alerts.append("Gold is strengthening, which supports inflation-hedge portfolios.")
            elif item["category"] == "forex" and abs(item["change_pct"]) >= 1.0:
                alerts.append("Forex volatility is elevated, so liquidity reserves matter more.")
        if not alerts:
            alerts.append("No strong alerts from the current market snapshot.")
        return alerts[:6]

    def refresh_market(self):
        self._refresh_market_snapshot(silent=False)

    def _refresh_market_snapshot(self, silent=False):
        self.market_snapshot = self.market_service.fetch_snapshot()
        self._update_market_widgets()
        if not silent:
            messagebox.showinfo("Market Snapshot", "Market data refreshed. If some symbols were unavailable, the app used the ones it could fetch.")

    def analyze_portfolio(self):
        try:
            profile = self._load_profile()
            self._assert_profile(profile)
            self._assert_market_snapshot()
            self.recommendations = self._query_portfolios()
            if not self.recommendations:
                raise RuntimeError("No portfolio recommendation matched your profile.")

            self.top_recommendation = self.recommendations[0]
            risk = self._query_risk()
            trace = self._query_trace(self.top_recommendation.key)

            self.metric_vars["portfolio"].set(self.top_recommendation.label)
            self.metric_vars["risk"].set(risk["label"].upper() if risk else self.top_recommendation.risk_label.upper())
            self.metric_vars["score"].set(f"{risk['score']:.1f}/10" if risk else "-")
            self.metric_vars["confidence"].set(f"{self.top_recommendation.confidence:.0f}%")

            summary = (
                f"Top match: {self.top_recommendation.label}\n"
                f"Confidence: {self.top_recommendation.confidence:.0f}%\n"
                f"Risk label: {self.top_recommendation.risk_label}\n"
                f"Expected return range: {self.top_recommendation.low_return:.1f}% to {self.top_recommendation.high_return:.1f}%\n\n"
                f"Reason: {self.top_recommendation.reason}"
            )
            self.summary_text.set(summary)

            output = (
                "INVESTIQ PORTFOLIO RECOMMENDATION\n"
                "=================================\n\n"
                f"Profile: age {profile['age']}, income PKR {int(profile['income']):,}, savings PKR {int(profile['savings']):,}, "
                f"risk {profile['risk']}, horizon {profile['horizon']} years, halal {profile['halal']}, region {profile['region'].title()}\n\n"
                f"Risk Analysis: {risk['detail'] if risk else 'No risk breakdown available.'}\n\n"
                f"Recommended Portfolio: {self.top_recommendation.label}\n"
                f"Confidence: {self.top_recommendation.confidence:.0f}%\n"
                f"Expected Return: {self.top_recommendation.low_return:.1f}% to {self.top_recommendation.high_return:.1f}%\n\n"
                f"Allocation:\n{self._format_holdings(self.top_recommendation.holdings)}\n\n"
                f"Why this fits you:\n{self.top_recommendation.reason}\n\n"
                f"Reasoning Trace:\n{trace}"
            )
            self._update_text_widget(self.output_text, output)
            self._update_text_widget(self.trace_text, trace)
            self._populate_compare_tree()
            self._populate_recommendation_holdings()
            self._populate_rebalance_text(profile)
            self._populate_scenario_preview()
        except Exception as exc:
            messagebox.showerror("InvestIQ Error", str(exc))

    def _populate_compare_tree(self):
        for row in self.compare_tree.get_children():
            self.compare_tree.delete(row)
        for item in self.recommendations[:6]:
            self.compare_tree.insert(
                "",
                tk.END,
                values=(
                    item.label,
                    item.risk_label.title(),
                    f"{item.confidence:.0f}%",
                    f"{item.low_return:.1f}-{item.high_return:.1f}%",
                    item.reason,
                ),
            )

    def _populate_recommendation_holdings(self):
        if self.top_recommendation is None:
            return
        holdings_text = self._format_holdings(self.top_recommendation.holdings)
        self.summary_text.set(
            f"Top match: {self.top_recommendation.label}\nConfidence: {self.top_recommendation.confidence:.0f}%\n"
            f"Risk label: {self.top_recommendation.risk_label}\nExpected return: {self.top_recommendation.low_return:.1f}% to {self.top_recommendation.high_return:.1f}%\n\n"
            f"Allocation:\n{holdings_text}"
        )

    def _populate_rebalance_text(self, profile):
        if self.top_recommendation is None:
            return
        try:
            current_stocks = self._safe_float(self.current_stocks_var.get(), "Current stocks")
            current_bonds = self._safe_float(self.current_bonds_var.get(), "Current bonds")
            current_cash = self._safe_float(self.current_cash_var.get(), "Current cash")
            recommended = {
                "stocks": self._allocation_percent("stock_index_fund") + self._allocation_percent("psx_blue_chip"),
                "bonds": self._allocation_percent("government_bond"),
                "cash": self._allocation_percent("cash_reserve"),
            }
            current = {"stocks": current_stocks, "bonds": current_bonds, "cash": current_cash}
            deltas = {key: recommended[key] - current[key] for key in current}
            text = (
                "Rebalance guide based on your entered current portfolio:\n\n"
                f"Current: stocks {current_stocks:.0f}%, bonds {current_bonds:.0f}%, cash {current_cash:.0f}%\n"
                f"Recommended: stocks {recommended['stocks']:.0f}%, bonds {recommended['bonds']:.0f}%, cash {recommended['cash']:.0f}%\n\n"
                f"Suggested shift: stocks {deltas['stocks']:+.0f}%, bonds {deltas['bonds']:+.0f}%, cash {deltas['cash']:+.0f}%\n"
                f"Reason: {self.top_recommendation.reason}"
            )
        except Exception:
            text = (
                "Rebalance guide:\n\n"
                "Enter your current portfolio percentages to see a shift recommendation.\n"
                f"Suggested direction: {self.top_recommendation.reason}"
            )
        self._update_text_widget(self.trace_text, self._get_trace_with_rebalance(text))

    def _get_trace_with_rebalance(self, rebalance_text):
        if self.top_recommendation is None:
            return rebalance_text
        trace = self._query_trace(self.top_recommendation.key)
        return f"{trace}\n\n{rebalance_text}"

    def _allocation_percent(self, asset_key):
        if self.top_recommendation is None:
            return 0.0
        result = self._first_result(f"portfolio_holding({self.top_recommendation.key}, {asset_key}, Percent)")
        if result:
            return float(result["Percent"])
        return 0.0

    def _format_holdings(self, holdings):
        if not holdings:
            return "No holdings available."
        return "\n".join(f"- {asset}: {percent}%" for asset, percent in holdings)

    def _populate_scenario_preview(self):
        if self.top_recommendation is None:
            return
        amount = self._safe_float(self.scenario_amount_var.get(), "Invest amount", 0)
        years = self._safe_int(self.scenario_years_var.get(), "Years", 1, 50)
        low = self.top_recommendation.low_return / 100.0
        mid = ((self.top_recommendation.low_return + self.top_recommendation.high_return) / 2.0) / 100.0
        high = self.top_recommendation.high_return / 100.0

        def future_value(rate):
            return amount * ((1 + rate) ** years)

        best = future_value(high)
        average = future_value(mid)
        worst = future_value(low)
        text = (
            f"Scenario: Invest PKR {amount:,.0f} for {years} years in {self.top_recommendation.label}\n\n"
            f"Best case:   annual return {high*100:.1f}% -> end value PKR {best:,.0f}\n"
            f"Average case: annual return {mid*100:.1f}% -> end value PKR {average:,.0f}\n"
            f"Worst case:   annual return {low*100:.1f}% -> end value PKR {worst:,.0f}\n\n"
            "This uses the expected return range from the selected portfolio template."
        )
        self._update_text_widget(self.scenario_output, text)

    def compare_options(self):
        if self.recommendations:
            self._populate_compare_tree()
            messagebox.showinfo("Comparison Ready", "Comparison table refreshed with the latest portfolio ranking.")
        else:
            messagebox.showwarning("Comparison", "Run Analyze Portfolio first so the comparison table can be ranked.")

    def run_scenario_analysis(self):
        try:
            if self.top_recommendation is None:
                self.analyze_portfolio()
            if self.top_recommendation is None:
                messagebox.showwarning("Scenarios", "Analyze your portfolio first so the scenario model has a baseline.")
                return
            self._populate_scenario_preview()
            if hasattr(self, "dashboard_notebook"):
                self.dashboard_notebook.select(self.scenario_tab)
        except Exception as exc:
            messagebox.showerror("Scenario Error", str(exc))

    def show_rebalance_guide(self):
        if self.top_recommendation is None:
            messagebox.showwarning("Rebalance Guide", "Analyze your portfolio first.")
            return
        self._populate_rebalance_text(self._load_profile())
        messagebox.showinfo("Rebalance Guide", "The reasoning panel now includes a rebalance suggestion based on your current allocation.")

    def reset_form(self):
        self.age_var.set("28")
        self.income_var.set("1200000")
        self.savings_var.set("450000")
        self.risk_var.set("moderate")
        self.horizon_var.set("15")
        self.budget_var.set("50000")
        self.region_var.set("Pakistan")
        self.halal_var.set(True)
        self.liquidity_var.set("6")
        self.current_stocks_var.set("45")
        self.current_bonds_var.set("35")
        self.current_cash_var.set("20")
        self.scenario_amount_var.set("100000")
        self.scenario_years_var.set("5")
        self.metric_vars["risk"].set("-")
        self.metric_vars["score"].set("-")
        self.metric_vars["confidence"].set("-")
        self.metric_vars["portfolio"].set("-")
        self.summary_text.set("Enter your profile and analyze your portfolio.")
        self._update_text_widget(self.output_text, "")
        self._update_text_widget(self.trace_text, "")
        self._update_text_widget(self.scenario_output, "")
        for tree in (self.compare_tree, self.market_tree):
            for row in tree.get_children():
                tree.delete(row)
        self.alerts_box.delete(0, tk.END)
        self.alerts_box.insert(tk.END, "Reset complete. Load market data and analyze again.")
        self.top_recommendation = None
        self.recommendations = []


def main():
    root = tk.Tk()
    InvestIQApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
