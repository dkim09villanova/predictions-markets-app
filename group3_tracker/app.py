from decimal import Decimal, ROUND_HALF_UP
import importlib
import streamlit as st
import tracker

# Streamlit Community Cloud keeps imported modules between reruns, so after a push the page could
# run the new app.py with the old tracker.py (an ImportError on December 7). Reloading reads the
# current tracker.py on every run.
importlib.reload(tracker)
from tracker import break_even_no_ask_rule, order_fee, trade


def usd(value):
    # Preserve sub-cent hypothetical results while showing at least two decimals.
    digits = max(2, -value.normalize().as_tuple().exponent)
    sign = "−" if value < 0 else ""
    return f"{sign}${abs(value):,.{digits}f}"


def shown(value):
    # Use the number exactly as the sidebar displays it. The browser rounds the stored binary value
    # to two decimals, so round that exact value (Decimal(value), not its text) the same way.
    return Decimal(value).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def md(text):
    # Escape dollar signs in text that Streamlit renders as Markdown, so amounts are not read as math.
    return text.replace("$", "\\$")


RULE = "Fee rule: rate × contracts × P × (1 − P)"
MANUAL = "Enter each order's total fee"
MISMATCH = "Contracts may resolve differently"

st.set_page_config(page_title="Probability and Payoff Tracker", layout="wide")
st.title("Probability and Payoff Tracker")
st.write("Buy YES on contract A and NO on contract B. Does a price gap survive fees, and which settlement decisions leave you covered?")
st.caption("Equal quantities • Each winning contract pays one dollar • Default example (illustrative): Kalshi “Fed hikes on Oct 28”, prices from a DeFi Rate snapshot on Oct 21, 2026 (Group 3 deck, slide 8). One contract showed 12.5¢ YES and the other 13.0¢ YES, so 87¢ NO. These are displayed prices used as if they were asks; real asks were a little higher, and the event has since settled.")
with st.sidebar:
    st.header("Trade inputs")
    a = st.number_input("YES ask on A (¢ per contract)", 0.0, 100.0, 12.5, 0.1, format="%.2f", key="yes_ask")
    b = st.number_input("NO ask on B (¢ per contract)", 0.0, 100.0, 87.0, 0.1, format="%.2f", key="no_ask")
    q = st.number_input("Contracts on each leg", 1, 1000000, 100, key="contracts")
    fee_mode = st.radio("Fees", [RULE, MANUAL], key="fee_mode")
    if fee_mode == RULE:
        ra = st.number_input("Fee rate on YES order (%)", 0.0, 100.0, 7.0, 0.5, format="%.2f", key="yes_rate")
        rb = st.number_input("Fee rate on NO order (%)", 0.0, 100.0, 7.0, 0.5, format="%.2f", key="no_rate")
        st.caption("Each order's fee = rate × contracts × P × (1 − P), with P the price in dollars, rounded up to the cent (deck slides 7–8). Kalshi taker: 7%. Polymarket uses the same form with its own rates by market type (the deck used 4%; see the README). Fees are recomputed whenever a price or the quantity changes.")
    else:
        fa = st.number_input("Total fee on YES order (USD)", 0.0, 1000000.0, 0.77, 0.01, key="yes_fee")
        fb = st.number_input("Total fee on NO order (USD)", 0.0, 1000000.0, 0.80, 0.01, key="no_fee")
        st.caption("Fees apply once per order and stay fixed. Update them when you change a price or the trade size.")
mode = st.radio("Settlement assumptions", ["Same decision on both contracts", MISMATCH], horizontal=True, key="settlement")
try:
    a, b = shown(a), shown(b)
    if fee_mode == RULE:
        ra, rb = shown(ra) / 100, shown(rb) / 100
        fa, fb = order_fee(q, a, ra), order_fee(q, b, rb)
    else:
        fa, fb = shown(fa), shown(fb)
    order = trade(a,b,q,fa,fb)
except ValueError as exc:
    st.error(str(exc))
    st.stop()
rows = order.outcomes(mode == MISMATCH)
worst = min(r.profit for r in rows)
cols = st.columns(3)
cols[0].metric("YES on A · implied chance", f"{order.yes_price:.2%}")
cols[1].metric("NO on B · implied chance", f"{order.no_price:.2%}")
cols[2].metric("Lowest net outcome", usd(worst))
st.caption("Each figure is the ask read as the price of a one-dollar claim: the chance that A resolves YES, and the chance that B resolves NO. Asks include the spread, and prices are risk-neutral, so these are rough market readings, not forecasts. Separate contracts may use different definitions of the event.")
st.subheader("What the pair costs")
cols = st.columns(3)
for col, label, val in zip(cols, ["At asking prices", "Order fees", "Total paid"], [order.purchase, order.fees, order.cost]):
    col.metric(label, usd(val))
fee_source = f"fee rule at {ra:.2%} and {rb:.2%}" if fee_mode == RULE else "entered"
st.text(f"Fees: YES order {usd(fa)} + NO order {usd(fb)} ({fee_source}).")
if fee_mode == MANUAL:
    rule_yes, rule_no = order_fee(q, a, Decimal("0.07")), order_fee(q, b, Decimal("0.07"))
    if (fa, fb) != (rule_yes, rule_no):
        st.warning(md(f"These entered fees differ from the deck's 7% fee rule for these prices and this size (YES {usd(rule_yes)} + NO {usd(rule_no)}). The results below use the entered fees."))
if order.gross_gap >= 0:
    st.text(f"Maximum total fees to break even when one leg pays: {usd(order.gross_gap)}.")
else:
    st.text(f"Entry already costs {usd(-order.gross_gap)} more than a single winning payout, before fees.")
st.subheader("Settlement outcomes")
st.table([{"A resolves":r.a, "B resolves":r.b, "YES on A":usd(r.yes_cash), "NO on B":usd(r.no_cash), "Total payout":usd(r.payout), "Net profit":usd(r.profit)} for r in rows])
if all(r.payout > 0 for r in rows):
    st.write("Coverage: at least one leg pays in every displayed outcome.")
else:
    st.write("Coverage: when A resolves NO and B resolves YES, both positions expire worthless.")
if worst > 0:
    st.success("The price gap survives fees in every displayed outcome, assuming both orders fill.")
elif worst == Decimal(0):
    st.info("The least favorable displayed outcome breaks even after fees.")
else:
    st.warning("A loss is possible after fees under the selected settlement rules.")
with st.expander("What NO ask would break even?"):
    fixed = order.break_even_no_ask
    if fee_mode == RULE:
        limit = break_even_no_ask_rule(a, q, ra, rb)
        if limit is None:
            st.write("Even a free NO contract cannot offset the YES purchase and fees when exactly one leg pays.")
        else:
            tail = "" if limit >= 100 else "; one step higher, it loses money"
            st.write(f"With the YES ask held fixed and both fees recomputed by the fee rule at each price, the matched pair loses no money at any NO ask up to {limit:.2f}¢ (checked in 0.01¢ steps){tail}.")
            if b > limit and order.outcomes(False)[0].profit >= 0:
                st.caption("Your NO ask is above this threshold yet loses nothing: with small orders, rounding each fee up to the cent makes profit jump around near the threshold.")
            if fixed >= 0 and f"{fixed:.2f}" == f"{limit:.2f}":
                st.caption(f"Holding the current fees fixed gives the same answer here, {fixed:.2f}¢.")
            elif fixed >= 0:
                st.caption(md(f"Holding the current fees fixed instead gives {fixed:.2f}¢. The rule's NO fee is {usd(order_fee(q, limit, rb))} at {limit:.2f}¢ but {usd(fb)} at your NO ask."))
    elif fixed < 0:
        st.write("Even a free NO contract cannot offset the YES purchase and fees when exactly one leg pays.")
    else:
        st.write(f"With the YES ask and total fees held fixed, the break-even NO ask is approximately {fixed:.2f}¢. Below the exact threshold, the matched pair earns a profit; above it, the pair loses money.")
    st.caption("This threshold assumes exactly one payout per pair. Contracts that resolve differently can change the payout.")
with st.expander("Method and limits"):
    st.write("Entry cost equals quantity × (YES ask + NO ask) / 100, plus both order fees. Net profit equals the winning payouts less entry cost. If you enter real asks, the bid–ask spread is already included; the default example uses displayed snapshot prices, not executable asks, so it understates the true cost.")
    st.write("Fees follow the deck's taker rule by default (venues may round per fill, so real charges can differ by fractions of a cent), or you can enter each order's total fee. The tracker assumes fills at both asks, binary settlement and no interest, slippage, refunds or partial fills. Real venues quote between 1¢ and 99¢; 0¢ and 100¢ are allowed as limiting cases. It assigns no likelihood to the contracts resolving differently.")
