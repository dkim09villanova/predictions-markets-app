"""Binary contract cash flows in USD. Quotes are cents per contract.

Fee rates are decimals (0.07 = 7%). Fees are USD for a whole order.
"""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_FLOOR

CENT = Decimal("0.01")  # fees are rounded up to whole cents (USD)
PRICE_STEP = Decimal("0.01")  # break-even search grid, in cents per contract


def amount(value):
    """Read a finite, nonnegative decimal in the caller's units."""
    try:
        number = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError("Enter a numeric amount.") from exc
    if not number.is_finite() or number < 0:
        raise ValueError("Amounts must be finite and nonnegative.")
    return number


@dataclass(frozen=True)
class Outcome:
    a: str
    b: str
    yes_cash: Decimal
    no_cash: Decimal
    profit: Decimal

    @property
    def payout(self):
        return self.yes_cash + self.no_cash


@dataclass(frozen=True)
class Trade:
    yes_price: Decimal
    no_price: Decimal
    quantity: int
    fees: Decimal

    @property
    def purchase(self):
        return (self.yes_price + self.no_price) * self.quantity

    @property
    def cost(self):
        return self.purchase + self.fees

    @property
    def gross_gap(self):
        """USD available for fees when exactly one leg pays."""
        return self.quantity - self.purchase

    @property
    def break_even_no_ask(self):
        """NO ask in cents for zero matched profit with fixed order fees."""
        return 100 * (1 - self.yes_price - self.fees / self.quantity)

    def outcomes(self, allow_mismatch):
        """Dollar cash flows at binary settlement for each permitted joint state."""
        rows = []
        for a, b in [('YES','YES'), ('NO','NO'), ('YES','NO'), ('NO','YES')]:
            if a != b and not allow_mismatch:
                continue
            yes = Decimal(self.quantity if a == 'YES' else 0)
            no = Decimal(self.quantity if b == 'NO' else 0)
            rows.append(Outcome(a,b,yes,no,yes + no - self.cost))
        return rows


def trade(yes_cents, no_cents, quantity, yes_fee, no_fee):
    """Convert cents to USD; fees are USD per entire leg, quantity in pairs."""
    qty = amount(quantity)
    if qty < 1 or qty != qty.to_integral_value():
        raise ValueError("Quantity must be a positive whole number.")
    yes, no = amount(yes_cents), amount(no_cents)
    if max(yes, no) > 100:
        raise ValueError("Asks must be between 0 and 100 cents.")
    return Trade(yes / 100, no / 100, int(qty), amount(yes_fee) + amount(no_fee))


def order_fee(contracts, price_cents, rate):
    """Fee in USD for one whole order under the deck's taker rule (slides 7-8):
    rate x contracts x P x (1 - P), with P the price in dollars, rounded up to the next cent.

    contracts: whole number of contracts in the order.
    price_cents: price in cents per contract, 0 to 100.
    rate: fee rate as a decimal, 0 to 1 (0.07 = Kalshi taker, 0.04 = Polymarket politics).
    """
    qty = amount(contracts)
    if qty < 1 or qty != qty.to_integral_value():
        raise ValueError("Quantity must be a positive whole number.")
    cents = amount(price_cents)
    if cents > 100:
        raise ValueError("Asks must be between 0 and 100 cents.")
    fee_rate = amount(rate)
    if fee_rate > 1:
        raise ValueError("Fee rates must be between 0% and 100%.")
    price = cents / 100
    return (fee_rate * qty * price * (1 - price)).quantize(CENT, rounding=ROUND_CEILING)


def rule_trade(yes_cents, no_cents, quantity, yes_rate, no_rate):
    """trade() with each order's fee from order_fee() at that leg's own price and rate.

    Prices in cents per contract, quantity in contracts per leg, rates as decimals.
    """
    yes_fee = order_fee(quantity, yes_cents, yes_rate)
    no_fee = order_fee(quantity, no_cents, no_rate)
    return trade(yes_cents, no_cents, quantity, yes_fee, no_fee)


def break_even_no_ask_rule(yes_cents, quantity, yes_rate, no_rate):
    """Break-even NO ask in cents when both fees follow order_fee() at their own prices.

    Searches a 0.01-cent grid and returns the highest NO ask such that matched settlement
    (exactly one leg pays) loses no money at that price or at any lower one. Returns None if
    even a free NO contract loses money. Quantity in contracts per leg, rates as decimals.
    """
    yes_fee = order_fee(quantity, yes_cents, yes_rate)

    def matched_profit(no_cents):
        no_fee = order_fee(quantity, no_cents, no_rate)
        return trade(yes_cents, no_cents, quantity, yes_fee, no_fee).outcomes(False)[0].profit

    if matched_profit(0) < 0:
        return None
    # The NO fee is at most rate x quantity / 4 (at a 50-cent price) plus one cent of rounding,
    # so no NO ask below this starting point can lose money.
    qty = trade(yes_cents, 0, quantity, 0, 0).quantity
    largest_no_fee = amount(no_rate) * qty / 4 + CENT
    start = trade(yes_cents, 0, quantity, yes_fee + largest_no_fee, 0).break_even_no_ask
    cents = max(Decimal(0), (start / PRICE_STEP).to_integral_value(rounding=ROUND_FLOOR) * PRICE_STEP)
    while cents + PRICE_STEP <= 100 and matched_profit(cents + PRICE_STEP) >= 0:
        cents += PRICE_STEP
    return cents
