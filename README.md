# Expense Tracker

Record expenses in SQLite and see monthly totals grouped by category. Amounts are stored as integer paise to keep the totals exact.

Requires Python 3.9 or later. From this folder:

```sh
python expense.py add 2026-12-02 Transport 45.50
python expense.py add 2026-12-03 Food 120
python expense.py report 2026-12
```

Use `--database demo.db` before the command to choose a separate database. Run `python expense.py --help` for usage. The database is created automatically. Use sample transactions when sharing the project.

AI-assisted starter project for study and review.
