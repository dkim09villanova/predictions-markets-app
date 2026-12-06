"""Binary contract cash flows in USD. Quotes are cents per contract."""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation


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