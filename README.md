# Slot Machine

A configurable slot machine engine in a single Python file. Supports 1-D (array) and 2-D (matrix) reel layouts, weighted symbol randomisation, and per-machine win-line selection.

---

## Requirements

- Python 3.9+
- No external dependencies

---

## Running

```bash
# Interactive play
python3 slot_machine.py

# Run test suite
python3 slot_machine.py --test
```

---

## How to Play

### 1. Insert bills

When you launch the game you are prompted to insert money — like feeding bills into a real machine. Enter any positive whole dollar amount (each unit = $1).

```
Insert bills — whole dollars only (e.g. 20).
  Amount ($): 100
Balance: $100.00
```

Invalid input (decimals, zero, negative, text) is rejected and re-prompted. Type `q` to cancel before inserting.

### 2. Pick a machine

```
Available machines:
  1. Classic Fruit     cost=$1.00  grid=1x3  theme=Fruit
  2. Space Matrix      cost=$2.00  grid=3x3  theme=Space
  3. Treasure Grid     cost=$3.00  grid=3x5  theme=Treasure
Pick a machine (number) or 'q' to quit:
```

### 3. Spin and read your result

```
Balance: $100.00  |  Machine: Space Matrix  |  Cost: $2.00
  [Enter] spin  [a] add bills  [m] change machine  [q] quit  >

==============================
🚀 | 🚀 | 🚀
🌙 | ⭐ | 👾
⭐ | 👾 | 🌙
==============================
Cost   : 2.0
Payout : 2.0
Net    : +0.00
Wins:
  [row0      ] 🚀 🚀 🚀  →  +2.0
```

### 4. Controls

| Input | Action |
|-------|--------|
| `Enter` | Spin the current machine |
| `a` | Add more bills to your balance |
| `m` | Switch to a different machine |
| `q` | Quit and see session result |

The game ends automatically if your balance drops below the current machine's cost.

---

## Machines

### Classic Fruit — `1×3 array`
One row of three reels. Win lines: **row only**. RTP ≈ 88%.

| Symbol | Display | Matches | Payout |
|--------|---------|---------|--------|
| Cherry | 🍒 | 3× | 5× cost |
| Cherry | 🍒 | 2× | 0.5× cost |
| Lemon  | 🍋 | 3× | 9× cost |
| Grape  | 🍇 | 3× | 14× cost |
| Seven  | 7️⃣  | 3× | 60× cost |

---

### Space Matrix — `3×3 matrix`
Three rows of three reels. Win lines: **rows + both diagonals**. RTP ≈ 89%.

| Symbol | Display | Matches | Payout |
|--------|---------|---------|--------|
| Rocket | 🚀 | 3× | 1× cost |
| Moon   | 🌙 | 3× | 2× cost |
| Star   | ⭐ | 3× | 5× cost |
| Alien  | 👾 | 3× | 20× cost |

Win lines evaluated: row 0, row 1, row 2, main diagonal (↘), anti-diagonal (↙).  
Multiple lines can win in the same spin — payouts accumulate.

---

### Treasure Grid — `3×5 matrix`
Three rows of five reels. Win lines: **rows only**. RTP ≈ 87%.

Minimum to win: 4 of the same symbol in a row of 5.

| Symbol | Display | Matches | Payout |
|--------|---------|---------|--------|
| Gem    | 💎 | 4× | 1× cost |
| Gem    | 💎 | 5× | 6× cost |
| Crown  | 👑 | 4× | 3× cost |
| Crown  | 👑 | 5× | 10× cost |
| Trophy | 🏆 | 4× | 5× cost |
| Trophy | 🏆 | 5× | 18× cost |
| Chest  | 🎁 | 4× | 10× cost |
| Chest  | 🎁 | 5× | 60× cost |

Win lines evaluated: 3 rows = up to 3 winning lines per spin.

---

## Pay Rule Logic

Each win line is evaluated independently:

1. Count occurrences of every symbol in the line.
2. Look up the count in that symbol's pay table.
3. Payout = **multiplier × machine cost**.
4. If multiple symbols match in the same line, only the highest payout is awarded for that line.
5. All winning lines in a spin are summed for the total gross payout.

**Net result** = gross payout − cost of spin.

---

## Extending the Engine

To define a new machine, create a `SlotMachine` instance:

```python
MY_MACHINE = SlotMachine(
    name="My Machine",
    theme="Custom",
    cost=5.0,
    symbols=[
        Symbol("diamond", "💠", weight=2),
        Symbol("heart",   "❤️",  weight=5),
    ],
    rows=2,
    cols=4,
    win_lines=["rows", "cols"],         # any of: "rows", "cols", "diagonals"
    pay_rules={
        "diamond": {4: 20.0, 2: 3.0},  # {match_count: multiplier}
        "heart":   {4: 8.0},
    },
)
```

Then add it to `_MACHINES` to make it selectable in the interactive loop:

```python
_MACHINES = [CLASSIC_FRUIT, SPACE_MATRIX, TREASURE_GRID, MY_MACHINE]
```

> **Note:** `"diagonals"` only applies to square grids (`rows == cols`). It is silently ignored otherwise.

---

## Running Tests

```bash
python3 slot_machine.py --test
```

30 tests cover grid shape, win/no-win scenarios for every machine, win-line isolation (e.g. cols not scored when not configured), multi-line accumulation, net calculation correctness, bill insertion validation (valid input, quit, zero/negative/float/non-numeric rejection with re-prompt), and mid-session bill top-up (balance increases correctly; cancelled top-up leaves balance unchanged).

---

## Versions

The repository history shows the full progression of the solution.

**Latest version** — clone and run directly:

```bash
git clone <repo-url>
cd slotmachineex
python3 slot_machine.py
```

**v1 — initial implementation** (first commit, single session):

```bash
git checkout 4089b38
python3 slot_machine.py
```

To return to the latest version:

```bash
git checkout main
```
