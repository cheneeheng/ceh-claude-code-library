import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

SCRIPT = (
    Path(__file__).resolve().parents[3]
    / "plugins/standalone/ceh-product-direction/skills/stress-test-unit-economics"
    / "scripts/calculate-unit-economics.py"
)
# One-off sales, so every figure below can be worked out by hand: 10 units a month at 100 - 40.
BASE = {
    "price": 100,
    "variable_cost": 40,
    "acquisition_cost": 20,
    "lifetime_months": 1,
    "opening_cash": 1000,
    "starting_units": 0,
    "new_units": 10,
    "growth_pct": 0,
    "fixed_cost": 300,
    "collect_days": 30,
    "stock_days": 0,
    "pay_days": 0,
}


def model(**changes):
    """The base file, with `changes` to input values or, when not an input, to top-level keys."""
    values = BASE | {k: v for k, v in changes.items() if k in BASE}
    doc = {
        "unit": "one order",
        "currency": "$",
        "first_month": "2027-11",
        "inputs": {
            k: {"value": v, "tag": "assumption", "source": f"guess {k}"}
            for k, v in values.items()
        },
        "one_off_costs": [],
        "bad_cases": [
            {"input": "price", "value": 50, "why": "discounts"},
            {"input": "fixed_cost", "value": 350, "why": "rent"},
        ],
        "together": ["price", "fixed_cost"],
    }
    return doc | {k: v for k, v in changes.items() if k not in BASE}


# One process for every case, because each `uv run` start costs seconds on a busy Windows machine.
DRIVER = """
import contextlib, importlib.util, io, json, sys
spec = importlib.util.spec_from_file_location("calc", sys.argv[1])
mod = importlib.util.module_from_spec(spec)
sys.modules["calc"] = mod
spec.loader.exec_module(mod)
for line in sys.stdin:
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = mod.main([line.rstrip()])
    print(json.dumps([code, out.getvalue()]), flush=True)
"""


@unittest.skipUnless(shutil.which("uv"), "needs uv")
class UnitEconomicsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        scratch = tempfile.TemporaryDirectory()
        cls.addClassCleanup(scratch.cleanup)
        cls.dir = Path(scratch.name)
        needs = ["--with", "pydantic>=2,<3", "--with", "pyyaml>=6,<7"]
        cls.driver = subprocess.Popen(
            ["uv", "run", "--no-project", *needs, "python", "-c", DRIVER, str(SCRIPT)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            encoding="utf-8",
        )
        # Leaving the process closes its input, which ends its loop, and waits for it.
        cls.enterClassContext(cls.driver)

    def run_main(self, doc, name="in"):
        """Exit code and output of the script's `main` on `doc`."""
        path = self.dir / f"{name}.yaml"
        # JSON is YAML, so the test needs no yaml package.
        path.write_text(
            doc if isinstance(doc, str) else json.dumps(doc), encoding="utf-8"
        )
        self.driver.stdin.write(f"{path}\n")
        self.driver.stdin.flush()
        return json.loads(self.driver.stdout.readline())

    def good(self, **changes):
        code, text = self.run_main(model(**changes))
        self.assertEqual(code, 0, text)
        return text

    def test_series_unit_model_and_sensitivity_match_the_hand_calculation(self):
        text = self.good()
        for line in (
            # Month 1 collects nothing: 1000 - 400 - 200 - 300. Then 1000 comes in every month.
            "| 2027-11 | 10 | 10 | $0 | $400 | $200 | $300 | -$900 | $100 |",
            "| 2027-12 | 10 | 10 | $1,000 | $400 | $200 | $300 | $100 | $200 |",
            "| 2029-04 |",
            "| Contribution per unit | $60 | $100 - $40 |",
            "| Payback (months) | 0.3 | $20 / $60 |",
            "| Lifetime value | $60 | $60 x 1 |",
            "| Price | $100 | guess price | `[assumption]` |",
            "Cash conversion cycle: 30 days",
            "Lowest balance: $100 in 2027-11",
            "Default alive: yes, break-even in 2027-11 against cash-out not within 18 months",
            "| Base | | | | $40 | not within 18 months | yes |",
            # Price 50: lifetime value 10 less acquisition 20, and month 2 ends at 100 - 400.
            "| Price | $100 | $50 | discounts | -$10 | 2027-12 | no |",
            "| Fixed cost per month | $300 | $350 | rent | $40 | not within 18 months | yes |",
            "| Price + Fixed cost per month | | | margin of safety | -$10 | 2027-12 | no |",
        ):
            self.assertIn(line, text)
        self.assertNotIn("| 2029-05 |", text)

    def test_churn_growth_and_part_month_delays(self):
        text = self.good(
            lifetime_months=2,
            starting_units=100,
            growth_pct=10,
            collect_days=15,
            opening_cash=50000,
        )
        # Active: 100 / 2 + 10 = 60, then 60 / 2 + 11 = 41. Half of a month's revenue slips one.
        self.assertIn("| 2027-11 | 10 | 60 | $3,000 | $2,400 |", text)
        self.assertIn("| 2027-12 | 11 | 41 | $5,050 | $1,640 |", text)

    def test_stock_is_paid_before_the_sale(self):
        text = self.good(stock_days=30, collect_days=0)
        # Month 1 pays for its own stock and for month 2's.
        self.assertIn("| 2027-11 | 10 | 10 | $1,000 | $800 |", text)
        self.assertIn("| 2027-12 | 10 | 10 | $1,000 | $400 |", text)
        self.assertIn("Cash conversion cycle: 30 days", text)

    def test_one_off_cost_lands_in_its_month_and_not_in_break_even(self):
        text = self.good(
            one_off_costs=[{"month": 2, "amount": 250, "what": "mould | tool"}]
        )
        self.assertIn("| 2027-12 | 10 | 10 | $1,000 | $400 | $200 | $550 |", text)
        self.assertIn("mould \\| tool", text)
        self.assertIn(
            "Default alive: no, break-even in 2027-11 against cash-out in 2027-12", text
        )

    def test_unit_that_loses_money_never_pays_back(self):
        text = self.good(price=30, bad_cases=[], together=[])
        self.assertIn("| Payback (months) | never |", text)
        self.assertIn("| Base | | | | -$30 |", text)

    def test_break_even_must_hold_to_the_horizon(self):
        # Starting units decay from 100 with nothing sold, so an early profit does not last.
        text = self.good(
            starting_units=100, new_units=0, lifetime_months=4, opening_cash=1000000
        )
        self.assertIn("Default alive: no, break-even not within 18 months", text)

    def test_wrong_input_exits_1_and_names_it(self):
        untagged, missing, unknown, blank = model(), model(), model(), model()
        untagged["inputs"]["price"]["tag"] = "sure"
        del missing["inputs"]["fixed_cost"]
        unknown["inputs"]["discount"] = unknown["inputs"]["price"]
        blank["inputs"]["price"]["source"] = " "
        nan = json.dumps(model()).replace('"value": 100,', '"value": .nan,')

        def bad_case(field, value):
            return model(
                bad_cases=[{"input": field, "value": value, "why": "w"}], together=[]
            )

        late = [{"month": 19, "amount": 1, "what": "x"}]
        cases = {
            "tag": (untagged, "inputs.price.tag"),
            "missing": (missing, "inputs.fixed_cost"),
            "unknown": (unknown, "inputs.discount"),
            "source": (blank, "inputs.price.source"),
            "text": (model(price="49"), "inputs.price.value"),
            "bool": (model(price=True), "inputs.price.value"),
            "nan": (nan, "inputs.price.value"),
            "negative": (model(fixed_cost=-1), "inputs.fixed_cost"),
            "zero-price": (model(price=0), "inputs.price"),
            "lifetime": (model(lifetime_months=0.5), "inputs.lifetime_months"),
            "month": (model(first_month="2027-13"), "first_month"),
            "late": (model(one_off_costs=late), "one_off_costs.0.month"),
            "better-price": (bad_case("price", 120), "bad_cases.0"),
            "better-cost": (bad_case("variable_cost", 30), "bad_cases.0"),
            "same": (bad_case("growth_pct", 0), "bad_cases.0"),
            "impossible": (bad_case("lifetime_months", 0), "bad_cases.0"),
            "no-field": (bad_case("rent", 1), "bad_cases.0.input"),
            "twice": (model(bad_cases=model()["bad_cases"] * 2), "bad_cases"),
            "one-weak": (model(together=["price"]), "together"),
            "same-weak": (model(together=["price", "price"]), "together"),
            "weak-unflexed": (model(together=["price", "pay_days"]), "together"),
            "comment": ("unit: order #1 a\n", "value cut at ' #'"),
            "no-mapping": ("- 1\n", "(top level)"),
            "not-yaml": ("a: [", "not-yaml.yaml"),
        }
        for name, (doc, where) in cases.items():
            with self.subTest(name):
                code, text = self.run_main(doc, name)
                self.assertEqual(code, 1, text)
                self.assertIn(where, text)
                self.assertNotIn("Unit model", text)

    def test_command_line_prints_or_fails_with_the_documented_codes(self):
        good = self.dir / "good.yaml"
        good.write_text(json.dumps(model()), encoding="utf-8")
        for path, code, text in (
            (good, 0, "### Unit model"),
            (good.with_name("none.yaml"), 2, "none.yaml"),
        ):
            out = subprocess.run(
                ["uv", "run", "--script", str(SCRIPT), str(path)],
                capture_output=True,
                encoding="utf-8",
            )
            self.assertEqual(out.returncode, code, out.stdout + out.stderr)
            self.assertIn(text, out.stdout)


if __name__ == "__main__":
    unittest.main()
