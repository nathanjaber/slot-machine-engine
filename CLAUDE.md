# CLAUDE.md — Slot Machine Project

## Communication Style

- Caveman mode active: drop articles, filler, pleasantries, hedging. Fragments OK.
- Short, direct responses. No trailing summaries — user can read the diff.
- No emojis in responses unless explicitly requested.
- One sentence per update while working.

---

## Directives

- Single-file constraint: all engine code, machine definitions, and tests live in `slot_machine.py` (HackerRank-compatible).
- No external dependencies — stdlib only.
- Tests must use `unittest.TestCase`. No seeds; pass explicit grids to `evaluate()` for determinism.
- Commits follow Conventional Commits: `feat:`, `fix:`, `refactor:`, `test:`, `docs:`, `chore:`.
- Do not add comments explaining what code does — only add one when the WHY is non-obvious.
- Do not add error handling for scenarios that cannot happen.
- Prefer editing existing files over creating new ones.

---

## Project Overview

A configurable slot machine engine supporting 1-D (array) and 2-D (matrix) reel layouts.

### Core requirements

- Each machine has: `cost`, `theme`, `symbols`, grid dimensions (`rows × cols`), `win_lines`, `pay_rules`.
- Symbols carry a display string (emoji/ASCII) and a `weight` for randomised selection.
- Win lines are configured per machine — any subset of `["rows", "cols", "diagonals"]`.
- Pay rules use match-count logic: `{symbol_name: {count: multiplier}}`. Multiplier × cost = payout.
- `"diagonals"` only applies to square grids; silently ignored otherwise.
- Multiple win lines accumulate in the same spin.

---

## Architecture

```
slot_machine.py
├── Symbol            — name, display, weight
├── PlayResult        — grid, cost, gross_payout, winning_lines, net (property)
├── SlotMachine
│   ├── spin()            → list[list[Symbol]]   (random grid)
│   ├── evaluate(grid)    → PlayResult            (pure, no randomness)
│   ├── play()            → evaluate(spin())
│   ├── _get_lines(grid)  → active win lines per config
│   └── _evaluate_line()  → best payout for one line
│
├── Machine definitions
│   ├── CLASSIC_FRUIT   1×3  rows only          🍒🍋🍇7️⃣   RTP ≈ 88%
│   ├── SPACE_MATRIX    3×3  rows + diagonals   🚀🌙⭐👾   RTP ≈ 89%
│   └── TREASURE_GRID   3×5  rows only          💎👑🏆🎁   RTP ≈ 87%
│
├── play_interactive()   — bill insertion, balance tracking, machine picker, spin loop
├── _insert_bills()      — prompts for whole-dollar amount, validates, returns int or None
├── _pick_machine()      — numbered machine selector
│
└── TestClassicFruit / TestSpaceMatrix / TestTreasureGrid / TestNetCalculation
    30 tests — shape, win/no-win, line isolation, accumulation, net calc, bill insertion validation, mid-session top-up
```

### Key design decision

`evaluate(grid)` is decoupled from `spin()`. Tests inject explicit grids directly — no random seeds needed. `play()` is just `evaluate(spin())`.

---

## Running

```bash
python3 slot_machine.py          # interactive play loop
python3 slot_machine.py --test   # run test suite
```

---

## Extending

Add a new machine by instantiating `SlotMachine` and appending it to `_MACHINES`. See README.md for a full example.
