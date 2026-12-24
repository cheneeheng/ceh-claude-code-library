# /// script
# requires-python = ">=3.10"
# dependencies = ["pydantic>=2,<3", "pyyaml>=6,<7"]
# ///
"""Print a business plan's unit model, 18-month cash series and sensitivity table as Markdown.

    uv run --script calculate-unit-economics.py <inputs>.yaml

The inputs file is the example in the skill's step 3. Nothing is written.

The rules behind the figures:
- A unit stays `lifetime_months` on average, so 1/lifetime of the active units leave each month,
  and the month's new units join after that. A lifetime of 1 is a one-off sale.
- Revenue arrives `collect_days` after the month of the sale. Variable cost leaves `pay_days`
  after the stock is bought, `stock_days` before the sale. A delay of part of a month (30 days)
  splits the amount between two months, and stock bought before month 1 is paid in month 1.
- Opening cash is net of what was already owed either way, so nothing sold before month 1 is
  collected or paid for in the series.
- Acquisition cost is paid in the month a unit is won.
- The operating result is revenue less variable, acquisition and fixed cost, one-off costs left
  out. Break-even is the first month from which it stays at or above zero to the last month.
- Cash-out is the first month that ends below zero. Default alive needs a break-even and no
  cash-out.

Exit codes: 0 printed, 1 errors as `<path>: <where>: <error>` lines, 2 any other failure.
"""

from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path
from typing import Annotated, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, ValidationError

MONTHS = 18
CENT = 0.005  # below half a cent, a balance or result counts as zero

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Amount = Annotated[float, Field(ge=0)]
Days = Annotated[float, Field(ge=0, le=360)]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)


class Numbers(Strict):
    price: Annotated[float, Field(gt=0)]
    variable_cost: Amount
    acquisition_cost: Amount
    lifetime_months: Annotated[float, Field(ge=1)]
    opening_cash: Amount
    starting_units: Amount
    new_units: Amount
    growth_pct: Annotated[float, Field(ge=-100, le=100)]
    fixed_cost: Amount
    collect_days: Days
    stock_days: Days
    pay_days: Days


# Label, unit of the value, and which way is worse: 1 higher, -1 lower, 0 either. More new units
# can be the bad case, because each one costs cash before it returns any.
FIELDS = {
    "price": ("Price", "money", -1),
    "variable_cost": ("Variable cost", "money", 1),
    "acquisition_cost": ("Cost to acquire", "money", 1),
    "lifetime_months": ("Expected lifetime", "months", -1),
    "opening_cash": ("Opening cash", "money", -1),
    "starting_units": ("Active units before month 1", "", -1),
    "new_units": ("New units in month 1", "", 0),
    "growth_pct": ("Monthly growth of new units", "%", 0),
    "fixed_cost": ("Fixed cost per month", "money", 1),
    "collect_days": ("Customer pays after", "days", 1),
    "stock_days": ("Stock held before sale", "days", 1),
    "pay_days": ("Supplier paid after", "days", -1),
}
UNIT_FIELDS = ("price", "variable_cost", "acquisition_cost", "lifetime_months")


class Input(Strict):
    value: float
    tag: Literal["evidence", "assumption", "hypothesis-to-test"]
    source: Text


class OneOff(Strict):
    month: Annotated[int, Field(ge=1, le=MONTHS)]
    amount: Annotated[float, Field(gt=0)]
    what: Text


class BadCase(Strict):
    input: Literal[tuple(FIELDS)]
    value: float
    why: Text


class Plan(Strict):
    unit: Text
    currency: Annotated[str, StringConstraints(min_length=1)]
    first_month: Annotated[str, StringConstraints(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")]
    inputs: dict[str, Input]
    one_off_costs: list[OneOff]
    bad_cases: list[BadCase]
    together: list[str]


def problems(e: ValidationError, prefix: str = "") -> list[str]:
    return [
        f"{prefix}{'.'.join(map(str, err['loc'])) or '(top level)'}: {err['msg']}"
        for err in e.errors()
    ]


def cut_comments(text: str, node) -> list[str]:
    """`artifact.py`'s check: YAML drops the rest of a plain value after ` #` without a word."""
    path = Path(__file__).resolve().parent / "artifact.py"
    spec = importlib.util.spec_from_file_location("artifact", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.cut_comments(text, node, yaml)


def load(path: Path) -> tuple[list[str], Plan | None, Numbers | None]:
    text = path.read_text(encoding="utf-8")
    try:
        node, data = yaml.compose(text), yaml.safe_load(text)
    except yaml.YAMLError as e:
        return [f"not valid YAML: {e}"], None, None
    errors = cut_comments(text, node)
    try:
        plan = Plan.model_validate(data)
    except ValidationError as e:
        return errors + problems(e), None, None
    try:
        base = Numbers(**{k: v.value for k, v in plan.inputs.items()})
    except ValidationError as e:
        return errors + problems(e, "inputs."), None, None
    for i, case in enumerate(plan.bad_cases):
        now, worse = getattr(base, case.input), FIELDS[case.input][2]
        if case.value == now or (case.value - now) * worse < 0:
            errors.append(f"bad_cases.{i}: {case.value:g} is no worse than {now:g}")
        try:
            flex(base, case)
        except ValidationError as e:
            errors += problems(e, f"bad_cases.{i}: ")
    flexed = [c.input for c in plan.bad_cases]
    if len(set(flexed)) != len(flexed):
        errors.append("bad_cases: give each input one bad case")
    pair = plan.together
    if flexed and (len(set(pair)) != 2 or len(pair) != 2 or not set(pair) <= {*flexed}):
        errors.append("together: name two different inputs that each have a bad case")
    if pair and not flexed:
        errors.append("together: needs bad_cases")
    return errors, plan, base


def flex(base: Numbers, *cases: BadCase) -> Numbers:
    return Numbers(**{**base.model_dump(), **{c.input: c.value for c in cases}})


def spread(series: list[float], days: float) -> list[float]:
    """Move each month's amount `days` later (earlier when negative), into the first MONTHS."""
    cash = [0.0] * MONTHS
    whole = math.floor(days / 30)
    part = days / 30 - whole
    for month, amount in enumerate(series):
        for shift, share in ((whole, 1 - part), (whole + 1, part)):
            to = max(month + shift, 0)
            if to < MONTHS:
                cash[to] += amount * share
    return cash


class Result:
    def __init__(self, n: Numbers, one_off: list[OneOff]):
        self.contribution = n.price - n.variable_cost
        self.lifetime_value = self.contribution * n.lifetime_months
        self.per_unit = self.lifetime_value - n.acquisition_cost
        # Stock for a month past the last one can be paid inside it, so sales run on that far.
        ahead = MONTHS + math.ceil(n.stock_days / 30)
        self.new = [n.new_units * (1 + n.growth_pct / 100) ** m for m in range(ahead)]
        self.active, active = [], n.starting_units
        for new in self.new:
            active = active * (1 - 1 / n.lifetime_months) + new
            self.active.append(active)
        self.collected = spread([a * n.price for a in self.active], n.collect_days)
        self.paid = spread(
            [a * n.variable_cost for a in self.active], n.pay_days - n.stock_days
        )
        self.acquisition = [u * n.acquisition_cost for u in self.new]
        self.fixed = [
            n.fixed_cost + sum(o.amount for o in one_off if o.month == m + 1)
            for m in range(MONTHS)
        ]
        self.net = [
            self.collected[m] - self.paid[m] - self.acquisition[m] - self.fixed[m]
            for m in range(MONTHS)
        ]
        self.balance, cash = [], n.opening_cash
        for net in self.net:
            cash += net
            self.balance.append(cash)
        self.low = min(range(MONTHS), key=lambda m: self.balance[m])
        self.cash_out = next((m for m, b in enumerate(self.balance) if b < -CENT), None)
        self.break_even = None
        for m in reversed(range(MONTHS)):
            result = self.active[m] * self.contribution - self.acquisition[m]
            if result - n.fixed_cost < -CENT:
                break
            self.break_even = m
        self.alive = self.break_even is not None and self.cash_out is None
        self.survives = self.alive and self.per_unit > -CENT


def number(v: float, digits: int = 2) -> str:
    text = f"{round(v, digits) + 0:,.{digits}f}"  # + 0 turns -0.0 into 0.0
    return text.rstrip("0").rstrip(".") if "." in text else text


def row(*cells: str) -> str:
    return (
        "| " + " | ".join(" ".join(c.split()).replace("|", "\\|") for c in cells) + " |"
    )


def table(*head: str) -> list[str]:
    return [row(*head), "|" + " --- |" * len(head)]


def render(plan: Plan, base: Numbers) -> str:
    def money(v: float) -> str:
        text = f"{abs(round(v, 2)):,.2f}".removesuffix(".00")
        return f"{'-' if round(v, 2) < 0 else ''}{plan.currency}{text}"

    def value(name: str, v: float) -> str:
        kind = FIELDS[name][1]
        if kind == "money":
            return money(v)
        return number(v) + (kind if kind == "%" else f" {kind}" if kind else "")

    def month(m: int | None) -> str:
        if m is None:
            return f"not within {MONTHS} months"
        year, first = map(int, plan.first_month.split("-"))
        return f"{year + (first - 1 + m) // 12}-{(first - 1 + m) % 12 + 1:02d}"

    def when(m: int | None) -> str:
        return month(m) if m is None else f"in {month(m)}"

    def given(name: str) -> str:
        i = plan.inputs[name]
        return row(FIELDS[name][0], value(name, i.value), i.source, f"`[{i.tag}]`")

    r = Result(base, plan.one_off_costs)
    price, variable, acquire = map(
        money, (base.price, base.variable_cost, base.acquisition_cost)
    )
    contribution = money(r.contribution)
    payback = (
        number(base.acquisition_cost / r.contribution, 1)
        if r.contribution > CENT
        else "never"
    )
    lifetime = number(base.lifetime_months)
    out = ["### Unit model", "", f"Unit: {plan.unit}", ""]
    out += table("Line", "Value", "Arithmetic or source", "Tag")
    out += [
        given("price"),
        given("variable_cost"),
        row("Contribution per unit", contribution, f"{price} - {variable}", ""),
        given("acquisition_cost"),
        row("Payback (months)", payback, f"{acquire} / {contribution}", ""),
        given("lifetime_months"),
        row(
            "Lifetime value",
            money(r.lifetime_value),
            f"{contribution} x {lifetime}",
            "",
        ),
        row(
            "Unit result",
            money(r.per_unit),
            f"{money(r.lifetime_value)} - {acquire}",
            "",
        ),
    ]

    out += ["", "### Cash and sensitivity", "", "#### Cash", ""]
    cycle = base.stock_days + base.collect_days - base.pay_days
    side = "after" if cycle > 0 else "before" if cycle < 0 else "as"
    out += [
        f"- Cash conversion cycle: {number(cycle)} days, collect {side} paying "
        f"({number(base.stock_days)} stock + {number(base.collect_days)} collect - "
        f"{number(base.pay_days)} pay)",
        f"- Lowest balance: {money(r.balance[r.low])} in {month(r.low)}",
        f"- Default alive: {'yes' if r.alive else 'no'}, break-even {when(r.break_even)} "
        f"against cash-out {when(r.cash_out)}",
        "",
    ]
    out += table("Cash input", "Value", "Source", "Tag")
    out += [given(name) for name in FIELDS if name not in UNIT_FIELDS]
    out += [
        row(f"One-off cost in {month(o.month - 1)}", money(o.amount), o.what, "")
        for o in plan.one_off_costs
    ]
    out.append("")
    out += table(
        "Month",
        "New units",
        "Active units",
        "Collected",
        "Variable cost",
        "Acquisition",
        "Fixed and one-off",
        "Net",
        "Balance",
    )
    for m in range(MONTHS):
        flows = (r.collected, r.paid, r.acquisition, r.fixed, r.net, r.balance)
        out.append(
            row(
                month(m),
                number(r.new[m], 1),
                number(r.active[m], 1),
                *(money(f[m]) for f in flows),
            )
        )

    out += ["", "#### Sensitivity", ""]
    out += table(
        "Input",
        "Base",
        "Bad case",
        "Why that bad case",
        "Unit result",
        "Cash-out month",
        "Survives",
    )

    def outcome(x: Result) -> tuple[str, str, str]:
        return money(x.per_unit), month(x.cash_out), "yes" if x.survives else "no"

    # The empty cells are written as in the template, `| |`, not as `|  |`.
    out.append("| Base | | | | " + " | ".join(outcome(r)) + " |")
    for c in plan.bad_cases:
        flexed = Result(flex(base, c), plan.one_off_costs)
        now = getattr(base, c.input)
        cells = (value(c.input, now), value(c.input, c.value), c.why)
        out.append(row(FIELDS[c.input][0], *cells, *outcome(flexed)))
    if plan.together:
        pair = [c for c in plan.bad_cases if c.input in plan.together]
        both = Result(flex(base, *pair), plan.one_off_costs)
        names = " + ".join(FIELDS[c.input][0] for c in pair)
        out.append(f"| {names} | | | margin of safety | {' | '.join(outcome(both))} |")
    return "\n".join(out)


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage: calculate-unit-economics.py <inputs>.yaml")
        return 2
    path = Path(argv[0])
    errors, plan, base = load(path)
    if errors:
        print("\n".join(f"{path}: {e}" for e in errors))
        return 1
    print(render(plan, base))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as e:  # anything unexpected is exit 2, never an empty exit 1
        print(f"calculate-unit-economics.py failed: {type(e).__name__}: {e}")
        sys.exit(2)
