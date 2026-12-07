"""Checks of tracker.py against numbers established without it.

Sources used below:
- Deck: Group 3, "Prediction Markets: Do the Prices Add Up?" (Dylan Kim, Bright Li, Sal Talwar).
  Slide 7: fee per contract = rate x P x (1 - P); at 50 cents that is 1.75 cents on Kalshi (7%)
  and 1.0 cent on Polymarket politics (4%).
  Slide 8 (Worked Example 1; DeFi Rate snapshot, Oct 21, 2026): 100 YES at 12.5c and 100 NO at
  87.0c cost $99.50; fees $0.77 and $0.80 (round up(0.07 x 100 x P x (1 - P))); total $101.07;
  payout $100.00; result -$1.07.
  Slide 9 (Worked Example 2): four legs at 40, 30, 20 and 7 cents, 100 contracts each: fees
  $4.73 at 7% and $2.71 at 4%; profit -$1.73 and +$0.29.
  Slide 11 (Worked Example 3): fees $1.70 (Kalshi YES at 59c) and $0.93 (Polymarket NO at 36.5c).
- verification.xlsx (sheet "Trade check"): the default trade in Excel formulas.
- Hand calculations and identities, written next to each test.
Prices and fees are exact decimals, so every comparison is exact (no tolerance).
"""
from decimal import Decimal as D
from fractions import Fraction as F
import pytest
from tracker import break_even_no_ask_rule, order_fee, rule_trade, trade


# Deck slide 8 and verification.xlsx B7 (99.50), B8 (101.07), B20 (0.50), E12:E15 (net profits).
# Mismatch rows by hand: both legs pay 200 - 101.07 = +98.93; neither pays 0 - 101.07 = -101.07.
def test_slide_example():
    order = trade(12.5, 87, 100, .77, .80)
    assert (order.yes_price, order.no_price) == (D('.125'), D('.87'))
    assert order.purchase == D('99.50')
    assert order.fees == D('1.57')
    assert order.cost == D('101.07')
    assert order.gross_gap == D('.50')
    assert [r.profit for r in order.outcomes(False)] == [D('-1.07')]*2
    assert [r.payout for r in order.outcomes(True)] == [100,100,200,0]
    assert [r.profit for r in order.outcomes(True)] == list(map(D,['-1.07','-1.07','98.93','-101.07']))


# Identity: matched profit = fee budget ($0.50 for the slide-8 prices) - total fees.
@pytest.mark.parametrize('fees,expected', [(0,'.50'),(.50,'0'),(.51,'-.01')])
def test_fee_threshold(fees, expected):
    assert trade(12.5,87,100,fees,0).outcomes(False)[0].profit == D(expected)


# Contract rules: prices lie between 0 and 100 cents, quantities are whole contracts,
# fees cannot be negative, and NaN is not a number.
@pytest.mark.parametrize('args', [(-1,50,1,0,0),(101,50,1,0,0),(50,101,1,0,0),(50,50,0,0,0),(50,50,1.5,0,0),(50,50,1,-1,0),(50,50,1,0,-1),('NaN',50,1,0,0)])
def test_invalid(args):
    with pytest.raises(ValueError):
        trade(*args)


# Hand calculations: 7 x (0c + 100c) = $7 plus $1 + $2 of fees = $10;
# one pair at 12.5c + 87c pays $1 for 99.5c, a profit of half a cent ($0.005).
def test_endpoint_scaling_and_subcent():
    assert trade(0,100,7,1,2).cost == 10
    assert trade(12.5,87,1,0,0).outcomes(False)[0].profit == D('0.005')


# Deck slide 8 budget and verification.xlsx B21 (85.93); limiting case: a 100c YES plus a $1 fee
# already costs more than the single $1 payout, so no NO price breaks even (-100c).
def test_second_leg_break_even():
    # 100 payout minus 12.50 for YES and 1.57 in fees leaves 85.93 for 100 NOs.
    assert trade(12.5,87,100,.77,.80).break_even_no_ask == D('85.93')
    assert trade(12.5,85.93,100,.77,.80).outcomes(False)[0].profit == 0
    assert trade(100,0,1,1,0).break_even_no_ask == -100


# Fee rule against the deck's published fees (slides 7, 8 and 11) and two hand calculations:
# 0.07 x 1000 x 0.125 x 0.875 = 7.65625 -> $7.66; 0.07 x 1 x 0.125 x 0.875 = 0.0077 -> $0.01.
# Limiting case: a contract priced at 0 or 100 cents carries no fee, because P x (1 - P) = 0.
@pytest.mark.parametrize('contracts,cents,rate,expected', [
    (100, 12.5, .07, '0.77'), (100, 87, .07, '0.80'),     # slide 8
    (100, 50, .07, '1.75'), (100, 50, .04, '1.00'),       # slide 7, at the 50-cent peak
    (100, 59, .07, '1.70'), (100, 36.5, .04, '0.93'),     # slide 11
    (1000, 12.5, .07, '7.66'), (1, 12.5, .07, '0.01'),    # hand calculations
    (100, 0, .07, '0.00'), (100, 100, .07, '0.00'),       # limiting cases
])
def test_fee_rule_matches_deck(contracts, cents, rate, expected):
    assert order_fee(contracts, cents, rate) == D(expected)


# Deck slide 9: buying all four outcomes at 40 + 30 + 20 + 7 = 97 cents, 100 contracts each.
def test_four_leg_example_slide_9():
    prices = (40, 30, 20, 7)
    for rate, fees, profit in [(.07, '4.73', '-1.73'), (.04, '2.71', '0.29')]:
        total_fees = sum(order_fee(100, p, rate) for p in prices)
        assert total_fees == D(fees)
        assert 100 - D(97) - total_fees == D(profit)


# Hand calculations with the deck's 7% rule (critic review, 2026-12-07): at 1,000 contracts the
# fees are $7.66 + $7.92, so 1000 - 995.00 - 15.58 = -10.58; one contract pays 1 cent per order,
# so 1 - 0.995 - 0.02 = -0.015. The slide-8 fees typed in by hand would instead show +$3.43.
def test_rule_fees_scale_with_quantity():
    assert rule_trade(12.5, 87, 100, .07, .07).fees == D('1.57')
    assert rule_trade(12.5, 87, 1000, .07, .07).fees == D('15.58')
    assert rule_trade(12.5, 87, 1000, .07, .07).outcomes(False)[0].profit == D('-10.58')
    assert rule_trade(12.5, 87, 1, .07, .07).outcomes(False)[0].profit == D('-0.015')
    assert trade(12.5, 87, 1000, .77, .80).outcomes(False)[0].profit == D('3.43')


# Hand calculation: at 85.88c the NO fee is 0.07 x 100 x 0.8588 x 0.1412 = 0.849 -> $0.85, so
# 12.50 + 85.88 + 0.77 + 0.85 = 100.00 (zero profit); at 85.89c the cost is 100.01 (-$0.01);
# at 85.93c, the fixed-fee break-even, the rule gives -$0.05.
def test_rule_break_even_no_ask():
    assert break_even_no_ask_rule(12.5, 100, .07, .07) == D('85.88')
    assert rule_trade(12.5, 85.88, 100, .07, .07).outcomes(False)[0].profit == 0
    assert rule_trade(12.5, 85.89, 100, .07, .07).outcomes(False)[0].profit == D('-0.01')
    assert rule_trade(12.5, 85.93, 100, .07, .07).outcomes(False)[0].profit == D('-0.05')
    # Identity: with no fees the break-even is 100 - 12.5 = 87.50 cents.
    assert break_even_no_ask_rule(12.5, 100, 0, 0) == D('87.50')
    # Limiting case: a 99.999c YES plus a 1-cent fee costs more than the $1 payout.
    assert break_even_no_ask_rule(99.999, 100, .07, .07) is None


# The search definition, checked point by point: no grid price at or below the answer loses money,
# and the next price up does. Includes small orders, where cent rounding makes profit jumpy.
@pytest.mark.parametrize('yes,contracts,rate', [(12.5, 7, .07), (5, 3, .5), (50, 1, .07), (30, 250, .04)])
def test_rule_break_even_definition(yes, contracts, rate):
    limit = break_even_no_ask_rule(yes, contracts, rate, rate)
    grid = [D(n) / 100 for n in range(int(limit * 100) + 2)]
    profits = [rule_trade(yes, b, contracts, rate, rate).outcomes(False)[0].profit for b in grid]
    assert all(p >= 0 for p in profits[:-1]) and profits[-1] < 0


# Contract rules for the fee inputs: negative, above-100% and non-numeric rates are rejected.
@pytest.mark.parametrize('rate', [-.01, 1.01, 'NaN'])
def test_invalid_fee_rate(rate):
    with pytest.raises(ValueError):
        order_fee(100, 50, rate)


# Another method: the same cash flows recomputed with exact fractions, written separately from
# tracker.py, over a grid of prices, sizes and fees.
@pytest.mark.parametrize('yes,no,contracts,fee_yes,fee_no', [
    ('0', '100', 7, '1', '2'), ('12.5', '87', 100, '0.77', '0.80'), ('1', '99.99', 3, '0', '0.01'),
    ('49.5', '49.5', 1000000, '12.34', '0'), ('99', '0.01', 1, '0.01', '0.01'),
])
def test_cash_flows_by_another_method(yes, no, contracts, fee_yes, fee_no):
    order = trade(yes, no, contracts, fee_yes, fee_no)
    cost = contracts * (F(yes) + F(no)) / 100 + F(fee_yes) + F(fee_no)
    expected = {('YES', 'YES'): contracts, ('NO', 'NO'): contracts,
                ('YES', 'NO'): 2 * contracts, ('NO', 'YES'): 0}
    assert F(order.cost) == cost
    for row in order.outcomes(True):
        assert F(row.payout) == expected[(row.a, row.b)]
        assert F(row.profit) == expected[(row.a, row.b)] - cost
