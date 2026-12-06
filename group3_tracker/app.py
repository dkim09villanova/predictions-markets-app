from decimal import Decimal
import streamlit as st
from tracker import trade


def usd(value):
    # Preserve sub-cent hypothetical results while showing at least two decimals.
    digits = max(2, -value.normalize().as_tuple().exponent)
    sign = "−" if value < 0 else ""
    return f"{sign}${abs(value):,.{digits}f}"


st.set_page_config(page_title="Probability and Payoff Tracker", layout="wide")
st.title("Probability and Payoff Tracker")
st.write("Buy YES on contract A and NO on contract B. Does a price gap survive fees, and which settlement decisions leave you covered?")
st.caption("Illustrative quotes • Equal quantities • Each winning contract pays one dollar")
with st.sidebar:
    st.header("Trade inputs")
    a = st.number_input("YES ask on A (¢ per contract)", 0.0, 100.0, 12.5, 0.1, format="%.2f")
    b = st.number_input("NO ask on B (¢ per contract)", 0.0, 100.0, 87.0, 0.1, format="%.2f")
    q = st.number_input("Contracts on each leg", 1, 1000000, 100)
    fa = st.number_input("Total fee on YES order (USD)", 0.0, 1000000.0, 0.77, 0.01)
    fb = st.number_input("Total fee on NO order (USD)", 0.0, 1000000.0, 0.80, 0.01)
    st.caption("Fees apply once per order. Update them when changing trade size.")
mode = st.radio("Settlement assumptions", ["Same decision on both contracts", "Venues may decide differently"], horizontal=True)
try:
    order = trade(a,b,q,fa,fb)
except ValueError as exc:
    st.error(str(exc))
    st.stop()
rows = order.outcomes(mode == "Venues may decide differently")
worst = min(r.profit for r in rows)
cols = st.columns(3)
cols[0].metric("YES on A · implied chance", f"{order.yes_price:.2%}")
cols[1].metric("NO on B · implied chance", f"{order.no_price:.2%}")
cols[2].metric("Lowest net outcome", usd(worst))
st.caption("Ask-based estimates assume a one-dollar winning payout. Separate contracts may use different definitions of the event.")
st.subheader("What the pair costs")
cols = st.columns(3)
for col, label, val in zip(cols, ["At asking prices", "Order fees", "Total paid"], [order.purchase, order.fees, order.cost]):
    col.metric(label, usd(val))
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
    limit = order.break_even_no_ask
    if limit < 0:
        st.write("Even a free NO contract cannot offset the YES purchase and fees when exactly one leg pays.")
    else:
        st.write(f"With the YES ask and total fees held fixed, the break-even NO ask is approximately {limit:.4f}¢. Below the exact threshold, the matched pair earns a profit; above it, the pair loses money.")
    st.caption("This threshold assumes exactly one payout per pair. Venue disagreements can change the payout.")
with st.expander("Method and limits"):
    st.write("Entry cost equals quantity × (YES ask + NO ask) / 100, plus both order fees. Net profit equals the winning payouts less entry cost. The spread is already reflected in the asks.")
    st.write("Quotes and fees are illustrative inputs adapted from Group 3’s worked example. The tracker assumes fills at both asks, binary settlement and no interest, slippage, refunds or partial fills. It assigns no likelihood to venue disagreement.")
