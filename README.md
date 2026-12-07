# Probability and Payoff Tracker

MSF 8615 Derivatives, Villanova University · Group 3: Dylan Kim, Bright Li, Sal Talwar

**Live app:** [Probability and Payoff Tracker](https://nfmqw3igrs2hpkambghq9x.streamlit.app/)
(Streamlit Community Cloud, branch `main`, entry point `group3_tracker/app.py`, Python 3.12).
**Backup:** screenshots of the four demo steps and the 1,000-contract case, taken on the live app on
December 7, 2026 at commit `0ae1c14`, are in [`group3_tracker/screenshots/`](group3_tracker/screenshots/).

The team's app lives in [`group3_tracker/`](group3_tracker/). The root `app.py`, `pricing.py` and
`tests/test_pricing.py` are the instructor's Black-Scholes starter example, left unchanged.

## The question
A prediction-market contract is a cash-or-nothing binary option: YES pays \$1 if the event happens
and \$0 if not, and NO is the mirror image. Our class deck asked whether apparent mispricings
between such contracts actually pay. The app answers Group 3's question for one pair of orders,
**buy YES on contract A and NO on contract B**:

1. What probabilities do the quoted prices imply?
2. Does the YES/NO price gap survive fees?
3. Does at least one position pay under every allowed settlement decision, including the case
   where the two contracts resolve differently?

## Inputs and outputs
**Inputs** (sidebar, all typed by the user; defaults are the illustrative example in [Data](#data)):

| Input | Unit | Default | Allowed values |
|---|---|---|---|
| YES ask on A | cents per contract | 12.50 | 0 to 100 |
| NO ask on B | cents per contract | 87.00 | 0 to 100 |
| Contracts on each leg | contracts, same number on both legs | 100 | whole number, 1 to 1,000,000 |
| Fees | choice | Fee rule | or "Enter each order's total fee" |
| Fee rate on YES order, Fee rate on NO order (fee rule) | percent | 7.00 and 7.00 (Kalshi taker) | 0 to 100 |
| Total fee on YES order, Total fee on NO order (entered fees) | USD for the whole order | 0.77 and 0.80 | 0 or more |
| Settlement assumptions | choice | Same decision on both contracts | or "Contracts may resolve differently" |

Typed values are rounded to two decimals the same way the sidebar displays them.

**Outputs** (all in USD unless stated):

| Output | How it is computed | What it means |
|---|---|---|
| Implied chance (each leg), % | ask ÷ 100 | The price of a \$1 claim read as a probability. Ask-based, so it includes the spread; not a forecast |
| At asking prices | contracts × (YES ask + NO ask) ÷ 100 | Cash paid for both legs before fees |
| Order fees and the fee line | fee rule for each order (below), or the fees you enter | What it costs to trade both legs |
| Total paid | purchase + both fees | Full cost of entering the pair |
| Fee budget line | contracts × \$1 − purchase | Largest total fee at which matched settlement still breaks even |
| Settlement outcomes table | for each allowed (A, B) decision: YES on A pays contracts × \$1 if A resolves YES; NO on B pays contracts × \$1 if B resolves NO; net profit = total payout − total paid | Cash at settlement for every permitted state |
| Lowest net outcome and verdict | minimum net profit over the displayed rows | Green: profit in every displayed row. Blue: the worst row breaks even. Yellow: a loss is possible |
| Coverage line | whether some leg pays in every displayed row | "Covered" means a payout, not a profit |
| Break-even NO ask, ¢ | see Method | The highest NO ask such that neither it nor any lower NO ask (0.01¢ steps) loses money when one leg pays |

## Data
The app reads no data files: `data/` holds only the template's `.gitkeep`, and every number is a
user input.

| File in `data/` | Source | Date and time saved | Terms of use: can it be public? |
|---|---|---|---|
| none | n/a | n/a | n/a |

The default inputs are the illustrative example from our class deck, *Prediction Markets: Do the
Prices Add Up?* (Dylan Kim, Bright Li, Sal Talwar), Worked Example 1 on the slide numbered 8 (the
ninth page of the file). The app shows this source and date under its title.

| Default | Value | Where it comes from | Observed, derived or assumed |
|---|---|---|---|
| YES ask on A | 12.5¢ | Kalshi "Fed hikes on Oct 28" price in a DeFi Rate snapshot, Oct 21, 2026, as quoted on slide 8 | A displayed snapshot price treated as an executable ask; the slide notes real asks were a little higher. The event has since settled. Illustrative |
| NO ask on B | 87.0¢ | The second contract on slide 8 showed 13.0¢ YES, so its NO is 100 − 13.0 = 87.0¢ | Derived from the same snapshot. Two contracts on one venue settling on the same outcome at 12.5¢ and 13.0¢ is the slide's teaching scenario |
| Fee rate | 7% per leg | Kalshi taker rate used on deck slides 7 and 8 | Published fee formula |
| Polymarket rate (deck) | 4% | The deck's slide 7 figure for Polymarket politics (Fee Structure V2, Mar 30, 2026), used in the tests for slides 9 and 11. Polymarket's [current fee page](https://docs.polymarket.com/trading/fees) (checked December 7, 2026) uses the same C × rate × p × (1 − p) form with 5% for election markets and 1% for other politics, rounded to 5 decimals rather than up to the cent | The deck's figure, now out of date; type the current rate into the NO rate box for a Polymarket leg |
| Resulting fees | \$0.77 and \$0.80 | round up(0.07 × 100 × P × (1 − P)): 0.765625 at P = 0.125 and 0.7917 at P = 0.87, rounded up to the cent, exactly as on slide 8 | Computed |
| Mismatched settlements | (A YES, B NO) and (A NO, B YES) | Real cases of venues settling the "same" headline differently are on deck slide 10 | Hypothetical scenarios. The app assigns them no probability |

Kalshi's current [fee schedule](https://kalshi.com/docs/kalshi-fee-schedule.pdf) (effective July 7,
2026) uses the same 0.07 × C × P × (1 − P) taker formula, but Kalshi
[rounds fees per fill](https://docs.kalshi.com/getting_started/fee_rounding) to the account's
balance precision (both checked December 7, 2026). A real order can therefore be charged a
fraction of a cent more or less than the app's whole-cent fee. For other fee schedules, choose
"Enter each order's total fee".

**Publication, privacy and AI tools.** The only numbers in the repository and on the public app are
a few prices quoted in our own class slides and fees computed from a public formula. There is no
licensed data, no personal information and no API key or password anywhere in the repository; the
app needs no secrets. We gave AI tools the repository, the slide-8 numbers and fee rule from our own
deck, and the public fee documents above; no licensed data or credentials.

## Method
Units: asks in cents per contract, converted to dollars by dividing by 100; fee rates as decimals in
the code (the sidebar shows percent); fees in USD per whole order; quantity in contracts per leg;
every result in USD. The code uses Python's `Decimal`, so cent amounts such as 12.5¢ × 100 are exact
and nothing is rounded on the way except the fee itself, which is rounded up to the cent.

- **Implied chance.** A contract that pays \$1 and costs p dollars has a price-implied probability
  of about p. This is the textbook link: Hull, *Options, Futures, and Other Derivatives* (11th ed.),
  Section 26.10 *Binary options*, values a cash-or-nothing call paying Q as Q e^(−rT) N(d₂), where
  N(d₂) is the risk-neutral probability that it pays (Sections 15.7 and 15.8). The app ignores the
  e^(−rT) discount and reads the **ask**, so its "implied chance" is a rough, risk-neutral,
  spread-inclusive reading, not a forecast. "NO on B · implied chance" is the chance that B resolves
  NO.
- **Parity.** A YES and a NO on the same event together pay exactly \$1 whatever happens, the
  binary version of put–call parity (Hull Section 11.4). So paying less than \$1 for YES + NO looks
  like arbitrage, and paying more than \$1 is a sure loss when both contracts settle alike.
- **Fees.** Each order's fee = rate × contracts × P × (1 − P), with P the price in dollars, rounded
  up to the next cent (deck slides 7–8). The fee is largest at 50¢ and zero at 0¢ or 100¢, and it
  changes whenever a price or the quantity changes.
- **Cash flows.** Cost = contracts × (YES ask + NO ask) ÷ 100 + YES fee + NO fee. YES on A pays
  contracts × \$1 if A resolves YES; NO on B pays contracts × \$1 if B resolves NO. Net profit =
  payout − cost, computed for each allowed pair of settlement decisions. With the same decision on
  both contracts exactly one leg pays, so net profit = contracts − cost in both rows. If the
  contracts may resolve differently, (A YES, B NO) pays both legs and (A NO, B YES) pays neither.
- **Break-even NO ask.** With fees held fixed, matched settlement breaks even at
  NO ask = 100 × (1 − YES ask ÷ 100 − fees ÷ contracts) cents: \$100 payout − \$12.50 for 100 YES −
  \$1.57 of fees leaves \$85.93 for 100 NO, or 85.93¢ each. Under the fee rule, a lower NO price
  (closer to 50¢) carries a larger fee (\$0.85 at 85.93¢), so the app recomputes both fees at every
  NO ask on a 0.01¢ grid and reports the highest NO ask at which neither it nor any lower price
  loses money: **85.88¢** (12.50 + 85.88 + 0.77 + 0.85 = \$100.00 exactly).

Why this method fits: once the settlement decisions are fixed, each leg's payoff is known exactly,
so listing every permitted pair of decisions gives the complete profit and loss of the trade. No
probability model is needed for questions 2 and 3; question 1 is answered directly from prices.

## Demo: four steps on the live app
| Step | What to do | What the app shows |
|---|---|---|
| 1 | Open the app with its defaults | 12.50% and 87.00%; \$99.50 + \$1.57 of fees = \$101.07; one \$100 payout; −\$1.07 in both rows |
| 2 | Set both fee rates to 0 | +\$0.50 and the green message: the half-cent gap pays only before fees |
| 3 | Rates back to 7; NO ask 85.88 | \$0.00 and the blue "breaks even" message (fees \$0.77 + \$0.85; `verification.xlsx` rows 36–41). At 85.93¢ the rule's NO fee is \$0.85, so it loses \$0.05 (hand calculation); 85.93¢ breaks even only if fees stay fixed (`verification.xlsx` B21) |
| 4 | NO ask back to 87; "Contracts may resolve differently" | Four rows: −\$1.07, −\$1.07, +\$98.93 (both legs pay \$200) and −\$101.07 (neither pays) |

Changed input to try: set contracts to 1,000. The fees grow to \$7.66 + \$7.92 and the loss to
−\$10.58. With fees typed in and left at \$0.77 + \$0.80, the same trade would wrongly look like a
+\$3.43 profit, which is why the fee rule is the default; if you do enter fees, the page warns when they differ
from the 7% rule for the current trade.

## Tests
Run `pytest` from `group3_tracker/` (commands below): **51 tests**, all passing on Python 3.12.3
with Streamlit 1.68.0 and pytest 9.2.0 (December 7, 2026). GitHub Actions runs the starter tests from
the repository root and the tracker tests from `group3_tracker/` on every push
([`.github/workflows/tests.yml`](.github/workflows/tests.yml)); a green check next to a commit means
both passed. Each test has a comment naming its source.

| Test (`group3_tracker/tests/`) | What it checks | Independent reference |
|---|---|---|
| `test_tracker.py::test_slide_example` | \$99.50 purchase, \$1.57 fees, \$101.07 cost, \$0.50 fee budget, −\$1.07 in both matched rows; payouts \$100, \$100, \$200, \$0 and profits −1.07, −1.07, +98.93, −101.07 when the contracts resolve differently | Deck slide 8 (worked by hand for the presentation) and `verification.xlsx` cells B7, B8, B20 and rows 12–15 |
| `test_fee_rule_matches_deck` (10 cases) | The fee rule gives \$0.77 and \$0.80 (slide 8), \$1.75 and \$1.00 at 50¢ (slide 7), \$1.70 and \$0.93 (slide 11), \$7.66 for 1,000 contracts, \$0.01 for one, and \$0 at 0¢ and 100¢ | Deck slides 7, 8 and 11; hand calculations; limiting cases |
| `test_four_leg_example_slide_9` | Four legs at 40, 30, 20 and 7¢: fees \$4.73 (7%) and \$2.71 (4%) from `order_fee`; the slide's profits (−\$1.73, +\$0.29) then follow by subtraction | Deck slide 9 |
| `test_unequal_fee_rates_slide_11`, `test_rule_break_even_unequal_rates` | 59¢ at 7% and 36.5¢ at 4%: fees \$1.70 + \$0.93, cost \$95.50, profit +\$1.87; swapping the rates changes the fees; break-even 38.35¢ | Deck slide 11; hand calculations |
| `test_each_leg_pays_by_its_own_contract` | YES on A pays only when A resolves YES, NO on B only when B resolves NO, row by row | Contract definitions |
| `test_small_order_break_even` | One contract: break-even 82.00¢, a loss at 82.01¢, yet \$0 at 83¢ (fees round up to a cent) | Hand calculations |
| `test_rule_fees_scale_with_quantity` | 1,000 contracts: fees \$15.58, net −\$10.58; one contract: −\$0.015 | Hand calculations |
| `test_rule_break_even_no_ask`, `test_rule_break_even_definition` (4 cases) | 85.88¢ gives \$0.00 and 85.89¢ gives −\$0.01; no fees give 87.50¢; a 99.999¢ YES has no break-even; the search returns what its definition says (this last check reuses `order_fee`, so it is a consistency check, not an independent number) | Hand calculation; identity (fee budget); limiting case |
| `test_fee_threshold` (3 cases) | Matched profit is +\$0.50 with no fees, \$0 with \$0.50 of fees, −\$0.01 with \$0.51 | Identity: matched profit = fee budget (\$0.50) − total fees |
| `test_second_leg_break_even` | With fees fixed, 85.93¢ gives exactly \$0; a 100¢ YES with a \$1 fee gives −100¢ | Deck's budget argument and `verification.xlsx` cell B21; limiting case |
| `test_cash_flows_by_another_method` (5 cases) | Cost, payouts and profits for prices from 0¢ to 100¢ and 1 to 1,000,000 contracts | Another method: exact fractions, coded separately from `tracker.py` |
| `test_invalid` (8), `test_invalid_fee_rate` (3) | Negative or above-100¢ asks, zero or fractional quantity, negative fees, NaN, and fee rates below 0% or above 100% are rejected (the page then shows the error message instead of numbers) | Contract rules |
| `test_endpoint_scaling_and_subcent` | 0¢ and 100¢ endpoints with 7 contracts cost \$10; one contract keeps a half-cent profit of \$0.005 | Hand calculation |
| `test_screen.py` (8 tests) | Runs the real page with Streamlit's `AppTest`: the six metrics, fee line, fee budget, table columns, coverage and break-even text at the defaults; the four demo steps; 1,000 contracts (−\$10.58, no green message); slide 11 with unequal rates; typed-in fees and their warning; rounding as the sidebar shows it; the break-even notes | The same deck, workbook and hand-calculated numbers, read off the screen |

**Tolerances.** Prices and fees are exact decimals, so the tests compare exact values with `==`
(no tolerance); a one-cent error fails. The Excel workbook uses floating point and its own
`ROUNDUP`, so it agrees to the cent.

**What the tests cannot establish.** They confirm the arithmetic and the screen for the stated
model. They cannot show that a real order would fill at these asks, what a venue would actually
charge after its own per-fill rounding, or how likely two contracts are to resolve differently.
The Excel workbook applies the same formulas in a different tool, so it catches coding mistakes,
not a wrong model; the deck's worked examples and the hand calculations are the independent
numbers.

## How to run
In a GitHub Codespace, or in VS Code on your laptop (first follow
[`docs/local-setup.md`](docs/local-setup.md)). Run these from the repository root.

**Windows (PowerShell)**
```
cd group3_tracker
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app.py
```
**Mac, Linux or Codespace**
```
cd group3_tracker
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pytest -q
.venv/bin/python -m streamlit run app.py
```
Expect `51 passed`. If you see only 4 tests, you are in the repository root (those are the
starter tests). The app opens at http://localhost:8501; Ctrl+C stops it. `.gitignore` already keeps
`group3_tracker/.venv/` out of git.

To check a result by hand, open `group3_tracker/verification.xlsx`, change the blue input cells and
compare with the app in fee-rule mode (B5 and B6 take the rule's fees from B30 and B31; type over them for
another schedule; rows 28–43 hold the fee-rule check and the break-even table). New to
Streamlit? [`docs/streamlit.md`](docs/streamlit.md) explains how an app works.

## Limitations
- **Implied chance is not a forecast.** It is the ask divided by 100: it includes the bid-ask
  spread, ignores discounting (Kalshi also pays interest on positions) and reflects risk-neutral
  pricing and the longshot bias, not real-world odds.
- **The default prices are not executable asks.** They are displayed prices from a dated snapshot,
  so the default example understates what the trade would really cost.
- **Full fills at the stated asks.** No order-book depth, slippage or partial fills, and the same
  number of contracts on both legs.
- **Fees.** The rule is the deck's whole-cent version of Kalshi's taker formula; real charges can
  differ by fractions of a cent, makers may pay less, and other venues use other schedules (enter
  those fees by hand; Polymarket's current rates are in the Data section). Entered fees stay fixed when
  you change a price or the quantity, and the page warns when they differ from the 7% rule.
- **Small orders.** With a few contracts, rounding each fee up to the cent makes profit jump near the
  break-even, so a NO ask above the reported threshold can still break even.
- **Binary settlement only.** No voids, refunds or settlement at a last traded price, which some
  rulebooks allow (deck slide 10). The mismatch rows show what *could* happen and assign it no
  likelihood.
- **No time value.** Money is tied up until settlement; for long-dated contracts a small gain can
  be worse than holding cash (deck Worked Example 3).
- **0¢ and 100¢ are limiting cases.** Real venues quote between 1¢ and 99¢; the endpoints are
  allowed so the tests can check limits.
- **Illustrative inputs.** The defaults are a teaching example from a dated snapshot, not live
  quotes, and access to some venues is restricted for US users.

## AI use
AI wrote most of the code and tests: Sal assembled the tracker from an AI-generated team build
guide, and the Excel workbook was generated from the guide's formulas and committed by Dylan with
Claude. On December 7, Bright used Claude to review the project against `RUBRIC.md`, run the critic
and examiner in fresh sessions, fix what the critic found in two reviews (the fee rule, labels, warnings, tests and CI), and
draft this README, `PLAN.md` and the AI log. The team's own checks, every critic finding with our
response, and the examiner practice are in [`AI_LOG.md`](AI_LOG.md).

## Team contributions
| Name | GitHub username | Main contributions | Own-account commit |
|---|---|---|---|
| Dylan Kim | [dkim09villanova](https://github.com/dkim09villanova) | Created the repository; committed the Excel benchmark (`verification.xlsx`); deployed the app on Streamlit Community Cloud (Python 3.12) and added the live link | [c6e4ff3](https://github.com/dkim09villanova/predictions-markets-app/commit/c6e4ff359121aed0b148441235c80db45e43c2d6) |
| Sal Talwar | [stalwar5399](https://github.com/stalwar5399) | Assembled, ran and committed the tracker (`tracker.py`, `app.py` and its first 15 tests); sent the team the commit and deployment steps | [8f0bff9](https://github.com/dkim09villanova/predictions-markets-app/commit/8f0bff92800292dbaffece9f096ff68b312b1b8d) |
| Bright Li | [lightyearahead](https://github.com/lightyearahead) | Rubric review; critic and examiner reviews and the fixes they led to (fee rule, labels, 36 new tests, workbook fee check, CI for the tracker tests, a live-app import fix); README, AI log and PLAN; demo screenshots | [a53076e](https://github.com/dkim09villanova/predictions-markets-app/commit/a53076e9711c74b3c3614f64207df642640ffcc9) ([all his commits](https://github.com/dkim09villanova/predictions-markets-app/commits/main/?author=lightyearahead)) |

All three of us built the class deck the example comes from. Bright's test commits from his laptop
on November 28 appear in the history under his second GitHub account, `1ightyears`, which holds the
email his laptop's git uses.

---

## Project objective: explain and verify
The team can explain what the app computes, why the method fits the question, and how each
displayed number was verified, and every member presents part of the group demo. The team is
responsible for the output, whoever or whatever wrote the code. The evidence: tests against
independent numbers (`tests/`) and `AI_LOG.md` (AI use, the critic's review, examiner practice),
scored against [`RUBRIC.md`](RUBRIC.md). Every member also makes at least one commit under their
own GitHub account (criterion 7).

## Files in this repository
| File | Who uses it | What it is for |
|---|---|---|
| `README.md` | You | This page: the question, data, method, checks, limitations and team |
| `AI_LOG.md` | You | How you used AI, the critic's findings and your fixes, and examiner practice |
| `RUBRIC.md` | You read it | How the app is graded |
| `AGENTS.md` | The agent | Standing rules it reads every session. Add a rule when it repeats a mistake |
| `PLAN.md` | The agent | Notes on the current task, so a new session can pick up where the last one stopped |
| `group3_tracker/tracker.py`, `app.py`, `tests/` | Code | Group 3's formulas, Streamlit page and checks (the deployed app) |
| `group3_tracker/verification.xlsx` | You | Excel benchmark for the default trade, the fee rule and the break-even NO ask |
| `group3_tracker/screenshots/` | You | Backup screenshots of the four demo steps and 1,000 contracts on the live app |
| `app.py`, `pricing.py`, `tests/`, `data/` | Code | The instructor's starter example and the (empty) data folder |
| `docs/` | You, when needed | Guides: [laptop setup](docs/local-setup.md), [coding agents](docs/agent-setup.md), [Streamlit](docs/streamlit.md), [git as a team](docs/git-and-teamwork.md) |

To read a `.md` file with its formatting: on github.com, click it. In a Codespace, right-click it
and choose **Open Preview** (Ctrl+Shift+V).

## Working with agents
Set up the agent you want with [`docs/agent-setup.md`](docs/agent-setup.md): GitHub Copilot (free
for students), Antigravity CLI, Codex or Claude Code. All of them read `AGENTS.md`. Use each tool's
built-in plan mode to plan a step. Two review helpers live in `.github/agents/`:
- `critic`: adversarial review in a new session; cannot edit files; findings go in `AI_LOG.md`
- `examiner`: asks practice questions for the group demo and scores them against `RUBRIC.md`

In Copilot, pick them from the agent menu. In other tools, start a new session and ask the agent
to read the file and follow it (`docs/agent-setup.md` has the prompt).

## Working as a team
See [`docs/git-and-teamwork.md`](docs/git-and-teamwork.md): pull before you start, one owner per
file, push when a piece of work is done, and what to do when git reports a merge conflict.
