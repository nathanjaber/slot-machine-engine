import io
import random
import sys
import unittest
from dataclasses import dataclass
from typing import Optional
from unittest.mock import patch


# ---------------------------------------------------------------------------
# Core data types
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Symbol:
    name: str
    display: str
    weight: int = 1

    def __str__(self) -> str:
        return self.display


@dataclass
class PlayResult:
    grid: list[list[Symbol]]
    cost: float
    gross_payout: float
    winning_lines: list[tuple[str, str, float]]  # (line_type, symbols_display, payout)

    @property
    def net(self) -> float:
        return self.gross_payout - self.cost

    def display_grid(self) -> str:
        return "\n".join(" | ".join(s.display for s in row) for row in self.grid)

    def __str__(self) -> str:
        lines = [
            f"{'=' * 30}",
            self.display_grid(),
            f"{'=' * 30}",
            f"Cost   : {self.cost}",
            f"Payout : {self.gross_payout}",
            f"Net    : {self.net:+.2f}",
        ]
        if self.winning_lines:
            lines.append("Wins:")
            for line_type, display, payout in self.winning_lines:
                lines.append(f"  [{line_type:10s}] {display}  →  +{payout}")
        else:
            lines.append("No wins.")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# Slot machine engine
# ---------------------------------------------------------------------------

class SlotMachine:
    """
    Configurable slot machine supporting 1-D (array) and 2-D (matrix) layouts.

    win_lines: any subset of ["rows", "cols", "diagonals"]
               "diagonals" only applies when rows == cols.

    pay_rules: {symbol_name: {match_count: multiplier}}
               Multiplier is applied to cost.  Best match per line wins.
    """

    def __init__(
        self,
        name: str,
        theme: str,
        cost: float,
        symbols: list[Symbol],
        rows: int,
        cols: int,
        win_lines: list[str],
        pay_rules: dict[str, dict[int, float]],
    ) -> None:
        self.name = name
        self.theme = theme
        self.cost = cost
        self.symbols = symbols
        self.rows = rows
        self.cols = cols
        self.win_lines = win_lines
        self.pay_rules = pay_rules

    # ------------------------------------------------------------------

    def spin(self) -> list[list[Symbol]]:
        weights = [s.weight for s in self.symbols]
        return [
            random.choices(self.symbols, weights=weights, k=self.cols)
            for _ in range(self.rows)
        ]

    def _get_lines(self, grid: list[list[Symbol]]) -> list[tuple[str, list[Symbol]]]:
        lines: list[tuple[str, list[Symbol]]] = []

        if "rows" in self.win_lines:
            for i, row in enumerate(grid):
                lines.append((f"row{i}", list(row)))

        if "cols" in self.win_lines:
            for j in range(self.cols):
                lines.append((f"col{j}", [grid[i][j] for i in range(self.rows)]))

        if "diagonals" in self.win_lines and self.rows == self.cols:
            lines.append(("diag_main", [grid[i][i] for i in range(self.rows)]))
            lines.append(("diag_anti", [grid[i][self.cols - 1 - i] for i in range(self.rows)]))

        return lines

    def _evaluate_line(self, line: list[Symbol]) -> tuple[float, Optional[str]]:
        best_payout = 0.0
        best_symbol: Optional[str] = None
        for sym in self.symbols:
            if sym.name not in self.pay_rules:
                continue
            count = sum(1 for s in line if s.name == sym.name)
            pay_table = self.pay_rules[sym.name]
            if count in pay_table:
                payout = pay_table[count] * self.cost
                if payout > best_payout:
                    best_payout = payout
                    best_symbol = sym.name
        return best_payout, best_symbol

    def evaluate(self, grid: list[list[Symbol]]) -> PlayResult:
        # Precondition: grid must be rows×cols and contain Symbol instances from this machine.
        winning_lines: list[tuple[str, str, float]] = []
        total = 0.0
        for line_type, line in self._get_lines(grid):
            payout, _ = self._evaluate_line(line)
            if payout > 0:
                display = " ".join(s.display for s in line)
                winning_lines.append((line_type, display, payout))
                total += payout
        return PlayResult(grid=grid, cost=self.cost, gross_payout=total, winning_lines=winning_lines)

    def play(self) -> PlayResult:
        return self.evaluate(self.spin())

    def __str__(self) -> str:
        return (
            f"[{self.name}] theme={self.theme}  cost={self.cost}"
            f"  grid={self.rows}x{self.cols}  lines={self.win_lines}"
        )


# ---------------------------------------------------------------------------
# Machine definitions
# ---------------------------------------------------------------------------

# --- Classic Fruit (1×3 array, rows only) ---
_CHERRY = Symbol("cherry", "🍒", weight=5)
_LEMON  = Symbol("lemon",  "🍋", weight=4)
_GRAPE  = Symbol("grape",  "🍇", weight=3)
_SEVEN  = Symbol("seven",  "7️⃣",  weight=1)

CLASSIC_FRUIT = SlotMachine(
    name="Classic Fruit",
    theme="Fruit",
    cost=1.0,
    symbols=[_CHERRY, _LEMON, _GRAPE, _SEVEN],
    rows=1,
    cols=3,
    win_lines=["rows"],
    pay_rules={
        "cherry": {3: 5.0, 2: 1.5},
        "lemon":  {3: 8.0},
        "grape":  {3: 12.0},
        "seven":  {3: 50.0},
    },
)

# --- Space Matrix (3×3, rows + diagonals) ---
_ROCKET = Symbol("rocket", "🚀", weight=4)
_MOON   = Symbol("moon",   "🌙", weight=3)
_STAR   = Symbol("star",   "⭐", weight=2)
_ALIEN  = Symbol("alien",  "👾", weight=1)

SPACE_MATRIX = SlotMachine(
    name="Space Matrix",
    theme="Space",
    cost=2.0,
    symbols=[_ROCKET, _MOON, _STAR, _ALIEN],
    rows=3,
    cols=3,
    win_lines=["rows", "diagonals"],
    pay_rules={
        "rocket": {3: 4.0, 2: 1.0},
        "moon":   {3: 8.0},
        "star":   {3: 15.0},
        "alien":  {3: 40.0},
    },
)

# --- Treasure Grid (3×5, rows + cols) ---
_GEM    = Symbol("gem",    "💎", weight=4)
_CROWN  = Symbol("crown",  "👑", weight=3)
_TROPHY = Symbol("trophy", "🏆", weight=2)
_CHEST  = Symbol("chest",  "🎁", weight=1)

TREASURE_GRID = SlotMachine(
    name="Treasure Grid",
    theme="Treasure",
    cost=3.0,
    symbols=[_GEM, _CROWN, _TROPHY, _CHEST],
    rows=3,
    cols=5,
    win_lines=["rows", "cols"],
    pay_rules={
        "gem":    {5: 10.0, 4: 5.0, 3: 2.0},
        "crown":  {5: 15.0, 4: 8.0, 3: 3.0},
        "trophy": {5: 25.0, 3: 5.0},
        "chest":  {5: 100.0, 3: 10.0},
    },
)


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestClassicFruit(unittest.TestCase):

    def test_spin_shape(self):
        grid = CLASSIC_FRUIT.spin()
        self.assertEqual(len(grid), 1)
        self.assertEqual(len(grid[0]), 3)

    def test_three_cherries_win(self):
        result = CLASSIC_FRUIT.evaluate([[_CHERRY, _CHERRY, _CHERRY]])
        self.assertAlmostEqual(result.gross_payout, 5.0)   # 5x * cost 1.0
        self.assertEqual(len(result.winning_lines), 1)
        self.assertAlmostEqual(result.net, 4.0)

    def test_two_cherries_partial_win(self):
        result = CLASSIC_FRUIT.evaluate([[_CHERRY, _CHERRY, _LEMON]])
        self.assertAlmostEqual(result.gross_payout, 1.5)   # 1.5x * 1.0
        self.assertAlmostEqual(result.net, 0.5)

    def test_no_match_no_win(self):
        result = CLASSIC_FRUIT.evaluate([[_CHERRY, _LEMON, _GRAPE]])
        self.assertAlmostEqual(result.gross_payout, 0.0)
        self.assertAlmostEqual(result.net, -1.0)

    def test_seven_jackpot(self):
        result = CLASSIC_FRUIT.evaluate([[_SEVEN, _SEVEN, _SEVEN]])
        self.assertAlmostEqual(result.gross_payout, 50.0)

    def test_best_payout_chosen_per_line(self):
        # Machine where both cherry (2×→5x) and lemon (2×→3x) match on the same line.
        # Engine must return only the higher payout (5.0), not the sum (8.0).
        _dual = SlotMachine(
            name="Dual", theme="Test", cost=1.0,
            symbols=[_CHERRY, _LEMON, _GRAPE],
            rows=1, cols=4,
            win_lines=["rows"],
            pay_rules={
                "cherry": {2: 5.0},
                "lemon":  {2: 3.0},
            },
        )
        result = _dual.evaluate([[_CHERRY, _CHERRY, _LEMON, _LEMON]])
        self.assertAlmostEqual(result.gross_payout, 5.0)


class TestSpaceMatrix(unittest.TestCase):

    def test_spin_shape(self):
        grid = SPACE_MATRIX.spin()
        self.assertEqual(len(grid), 3)
        self.assertTrue(all(len(row) == 3 for row in grid))

    def test_row_win(self):
        # row0 wins; diagonals don't — [2][2] and [2][0] are non-rocket to avoid 2-rocket diag rule.
        grid = [
            [_ROCKET, _ROCKET, _ROCKET],
            [_MOON,   _STAR,   _ALIEN],
            [_STAR,   _ALIEN,  _MOON],
        ]
        result = SPACE_MATRIX.evaluate(grid)
        line_payouts = {w[0]: w[2] for w in result.winning_lines}
        self.assertAlmostEqual(line_payouts.get("row0"), 8.0)  # 3 rockets = 4.0 * 2.0
        self.assertEqual(len(result.winning_lines), 1)          # only row0, no diagonal fire

    def test_main_diagonal_win(self):
        grid = [
            [_ALIEN,  _MOON,   _ROCKET],
            [_ROCKET, _ALIEN,  _MOON],
            [_MOON,   _ROCKET, _ALIEN],
        ]
        result = SPACE_MATRIX.evaluate(grid)
        line_payouts = {w[0]: w[2] for w in result.winning_lines}
        self.assertAlmostEqual(line_payouts.get("diag_main"), 80.0)  # 3 aliens = 40.0 * 2.0

    def test_anti_diagonal_win(self):
        grid = [
            [_MOON,   _ROCKET, _STAR],
            [_ROCKET, _STAR,   _MOON],
            [_STAR,   _MOON,   _ROCKET],
        ]
        result = SPACE_MATRIX.evaluate(grid)
        line_payouts = {w[0]: w[2] for w in result.winning_lines}
        self.assertAlmostEqual(line_payouts.get("diag_anti"), 30.0)  # 3 stars = 15.0 * 2.0

    def test_no_match_no_win(self):
        # All rows and diagonals have one of each symbol — no run of 2+ anywhere.
        # ROCKET is the only symbol with a 2-match rule; none appear twice in any line.
        grid = [
            [_ROCKET, _MOON,   _STAR],
            [_MOON,   _ALIEN,  _ROCKET],
            [_STAR,   _ROCKET, _MOON],
        ]
        result = SPACE_MATRIX.evaluate(grid)
        self.assertAlmostEqual(result.gross_payout, 0.0)
        self.assertEqual(result.winning_lines, [])

    def test_cols_not_evaluated(self):
        # col0 has 3 aliens — but "cols" is not in SPACE_MATRIX.win_lines
        grid = [
            [_ALIEN, _MOON,   _ROCKET],
            [_ALIEN, _STAR,   _MOON],
            [_ALIEN, _ROCKET, _STAR],
        ]
        result = SPACE_MATRIX.evaluate(grid)
        line_types = [w[0] for w in result.winning_lines]
        self.assertFalse(any("col" in lt for lt in line_types))

    def test_multiple_wins_accumulate(self):
        # row0 and diag_main both win
        grid = [
            [_ALIEN, _ALIEN,  _ALIEN],   # row0: 3 aliens = 80.0
            [_MOON,  _ALIEN,  _STAR],
            [_STAR,  _ROCKET, _ALIEN],   # diag_main: ALIEN,ALIEN,ALIEN = 80.0
        ]
        result = SPACE_MATRIX.evaluate(grid)
        self.assertAlmostEqual(result.gross_payout, 160.0)


class TestTreasureGrid(unittest.TestCase):

    def test_spin_shape(self):
        grid = TREASURE_GRID.spin()
        self.assertEqual(len(grid), 3)
        self.assertTrue(all(len(row) == 5 for row in grid))

    def test_row_win_three_chests(self):
        grid = [
            [_CHEST,  _CHEST,  _CHEST,  _CROWN, _GEM],
            [_GEM,    _CROWN,  _GEM,    _GEM,   _GEM],
            [_CROWN,  _GEM,    _CROWN,  _CROWN, _TROPHY],
        ]
        result = TREASURE_GRID.evaluate(grid)
        line_payouts = {w[0]: w[2] for w in result.winning_lines}
        self.assertAlmostEqual(line_payouts.get("row0"), 30.0)   # 3 chests = 10.0 * 3.0
        self.assertAlmostEqual(line_payouts.get("row1"), 15.0)   # 4 gems   = 5.0  * 3.0

    def test_col_win_three_trophies(self):
        grid = [
            [_TROPHY, _GEM,   _GEM,   _GEM,   _GEM],
            [_TROPHY, _CROWN, _GEM,   _CROWN, _CROWN],
            [_TROPHY, _GEM,   _CROWN, _GEM,   _CROWN],
        ]
        result = TREASURE_GRID.evaluate(grid)
        line_payouts = {w[0]: w[2] for w in result.winning_lines}
        self.assertAlmostEqual(line_payouts.get("col0"), 15.0)   # 3 trophies = 5.0 * 3.0

    def test_no_match_no_win(self):
        grid = [
            [_GEM,    _CROWN,  _TROPHY, _CHEST,  _GEM],
            [_CROWN,  _TROPHY, _CHEST,  _GEM,    _CROWN],
            [_TROPHY, _CHEST,  _GEM,    _CROWN,  _TROPHY],
        ]
        result = TREASURE_GRID.evaluate(grid)
        self.assertAlmostEqual(result.gross_payout, 0.0)
        self.assertEqual(result.winning_lines, [])

    def test_diagonals_not_evaluated(self):
        # Grid with a jackpot on both diagonals — would win if diagonals were active.
        # TREASURE_GRID only uses rows+cols, so no diag line type should appear.
        grid = [
            [_CHEST,  _GEM,    _GEM,    _GEM,    _CHEST],
            [_GEM,    _CHEST,  _GEM,    _CHEST,  _GEM],
            [_GEM,    _GEM,    _CHEST,  _GEM,    _GEM],
        ]
        result = TREASURE_GRID.evaluate(grid)
        line_types = [w[0] for w in result.winning_lines]
        self.assertFalse(any("diag" in lt for lt in line_types))

    def test_five_of_a_kind_row(self):
        grid = [
            [_CHEST,  _CHEST,  _CHEST,  _CHEST,  _CHEST],
            [_GEM,    _GEM,    _GEM,    _GEM,    _GEM],
            [_TROPHY, _TROPHY, _TROPHY, _TROPHY, _TROPHY],
        ]
        result = TREASURE_GRID.evaluate(grid)
        payouts = [w[2] for w in result.winning_lines]
        # row0: 5 chests = 100.0 * 3.0 = 300.0
        self.assertIn(300.0, payouts)
        # row1: 5 gems = 10.0 * 3.0 = 30.0
        self.assertIn(30.0, payouts)
        # row2: 5 trophies = 25.0 * 3.0 = 75.0
        self.assertIn(75.0, payouts)


class TestInsertBills(unittest.TestCase):

    def _silent(self, fn):
        """Call fn() with stdout suppressed. Keeps test output clean."""
        with patch("sys.stdout", new_callable=io.StringIO):
            return fn()

    def test_valid_integer_returns_amount(self):
        with patch("builtins.input", return_value="50"):
            self.assertEqual(self._silent(_insert_bills), 50)

    def test_quit_returns_none(self):
        with patch("builtins.input", return_value="q"):
            self.assertIsNone(self._silent(_insert_bills))

    def test_rejects_zero_then_accepts(self):
        with patch("builtins.input", side_effect=["0", "10"]):
            self.assertEqual(self._silent(_insert_bills), 10)

    def test_rejects_negative_then_accepts(self):
        with patch("builtins.input", side_effect=["-5", "20"]):
            self.assertEqual(self._silent(_insert_bills), 20)

    def test_rejects_float_string_then_accepts(self):
        with patch("builtins.input", side_effect=["5.5", "5"]):
            self.assertEqual(self._silent(_insert_bills), 5)

    def test_rejects_non_numeric_then_accepts(self):
        with patch("builtins.input", side_effect=["abc", "15"]):
            self.assertEqual(self._silent(_insert_bills), 15)

    def test_add_bills_during_play_increases_balance(self):
        # Start $5, pick machine 1, press 'a', insert $20 → balance $25, then quit.
        with patch("builtins.input", side_effect=["1", "a", "20", "q"]):
            with patch("sys.stdout", new_callable=io.StringIO) as mock_out:
                play_interactive(starting_balance=5)
        self.assertIn("$25.00", mock_out.getvalue())

    def test_add_bills_cancelled_balance_unchanged(self):
        # Start $10, press 'a', cancel with 'q' → balance stays $10, then quit.
        with patch("builtins.input", side_effect=["1", "a", "q", "q"]):
            with patch("sys.stdout", new_callable=io.StringIO) as mock_out:
                play_interactive(starting_balance=10)
        self.assertIn("Final balance: $10.00  (started with $10.00)", mock_out.getvalue())


class TestNetCalculation(unittest.TestCase):

    def test_net_equals_gross_minus_cost(self):
        result = CLASSIC_FRUIT.evaluate([[_SEVEN, _SEVEN, _SEVEN]])
        self.assertAlmostEqual(result.net, result.gross_payout - result.cost)

    def test_net_negative_on_loss(self):
        result = CLASSIC_FRUIT.evaluate([[_CHERRY, _LEMON, _GRAPE]])
        self.assertAlmostEqual(result.net, -CLASSIC_FRUIT.cost)

    def test_cost_stored_in_result(self):
        grid = [[_ROCKET, _MOON, _STAR], [_STAR, _ROCKET, _MOON], [_MOON, _STAR, _ROCKET]]
        result = SPACE_MATRIX.evaluate(grid)
        self.assertAlmostEqual(result.cost, SPACE_MATRIX.cost)


# ---------------------------------------------------------------------------
# Smoke demo
# ---------------------------------------------------------------------------

def _demo() -> None:
    print("\n" + "=" * 40)
    print("DEMO — one play per machine")
    print("=" * 40)
    for machine in [CLASSIC_FRUIT, SPACE_MATRIX, TREASURE_GRID]:
        print(f"\n{machine}")
        print(machine.play())


# ---------------------------------------------------------------------------
# Interactive play loop
# ---------------------------------------------------------------------------

_MACHINES = [CLASSIC_FRUIT, SPACE_MATRIX, TREASURE_GRID]


def _insert_bills() -> Optional[int]:
    """Prompt for a whole-dollar bill amount. Returns the integer or None on quit."""
    print("\nInsert bills — whole dollars only (e.g. 20).")
    while True:
        raw = input("  Amount ($): ").strip().lower()
        if raw == "q":
            return None
        if raw.isdigit() and int(raw) > 0:
            return int(raw)
        print("  Invalid. Enter a positive whole number or 'q' to cancel.")


def play_interactive(starting_balance: Optional[int] = None) -> None:
    print("\n" + "=" * 40)
    print("  SLOT MACHINE  —  Interactive Mode")
    print("=" * 40)

    if starting_balance is None:
        starting_balance = _insert_bills()
        if starting_balance is None:
            return

    balance = float(starting_balance)
    print(f"Balance: ${balance:.2f}")
    print("Type 'q' at any prompt to quit.\n")

    machine = _pick_machine()
    if machine is None:
        return

    while True:
        print(f"\nBalance: ${balance:.2f}  |  Machine: {machine.name}  |  Cost: ${machine.cost:.2f}")
        cmd = input("  [Enter] spin  [a] add bills  [m] change machine  [q] quit  > ").strip().lower()

        if cmd == "q":
            break
        if cmd == "m":
            machine = _pick_machine()
            if machine is None:
                break
            continue
        if cmd == "a":
            amount = _insert_bills()
            if amount is not None:
                balance += amount
                print(f"Balance: ${balance:.2f}")
            continue

        if balance < machine.cost:
            print(f"Not enough balance (need ${machine.cost:.2f}).")
            break

        balance -= machine.cost
        result = machine.play()
        balance += result.gross_payout
        print(result)
        print(f"Balance after: ${balance:.2f}")

    print(f"\nFinal balance: ${balance:.2f}  (started with ${float(starting_balance):.2f})")
    diff = balance - starting_balance
    print(f"Session result: {'+' if diff >= 0 else ''}{diff:.2f}")


def _pick_machine() -> Optional[SlotMachine]:
    print("\nAvailable machines:")
    for i, m in enumerate(_MACHINES, 1):
        print(f"  {i}. {m.name:15s}  cost=${m.cost:.2f}  grid={m.rows}x{m.cols}  theme={m.theme}")
    while True:
        raw = input("Pick a machine (number) or 'q' to quit: ").strip().lower()
        if raw == "q":
            return None
        if raw.isdigit() and 1 <= int(raw) <= len(_MACHINES):
            return _MACHINES[int(raw) - 1]
        print(f"Enter a number between 1 and {len(_MACHINES)}.")


if __name__ == "__main__":
    import sys
    if "--test" in sys.argv:
        sys.argv.remove("--test")
        print("=" * 40)
        print("RUNNING TESTS")
        print("=" * 40 + "\n")
        unittest.main(verbosity=2, exit=True)
    else:
        play_interactive()
