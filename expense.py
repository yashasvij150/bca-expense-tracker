"""Record expenses and summarize a calendar month."""

import argparse
import re
import sqlite3
from contextlib import closing
from datetime import date


def amount_in_paise(text: str) -> int:
    if not re.fullmatch(r"[0-9]{1,9}(?:\.[0-9]{1,2})?", text):
        raise argparse.ArgumentTypeError("Enter rupees with up to two decimal places.")
    rupees, _, paise = text.partition(".")
    amount = int(rupees) * 100 + int(paise.ljust(2, "0"))
    if amount == 0:
        raise argparse.ArgumentTypeError("Enter an amount greater than zero.")
    return amount


def format_amount(paise: int) -> str:
    rupees, remainder = divmod(paise, 100)
    return f"INR {rupees}.{remainder:02d}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", default="expenses.db")
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add")
    add.add_argument("day", type=date.fromisoformat)
    add.add_argument("category")
    add.add_argument("amount", type=amount_in_paise)
    report = commands.add_parser("report")
    report.add_argument("month", help="Calendar month in YYYY-MM format")
    args = parser.parse_args()

    if args.command == "add":
        category = args.category.strip().casefold()
        if not category:
            parser.error("Category cannot be blank.")
    else:
        try:
            month = date.fromisoformat(f"{args.month}-01").isoformat()[:7]
        except ValueError:
            parser.error("Enter a valid month in YYYY-MM format.")

    with closing(sqlite3.connect(args.database)) as connection, connection:
        connection.execute("""CREATE TABLE IF NOT EXISTS expenses (
            day TEXT NOT NULL, category TEXT NOT NULL, paise INTEGER NOT NULL
        )""")
        if args.command == "add":
            connection.execute(
                "INSERT INTO expenses VALUES (?, ?, ?)",
                (args.day.isoformat(), category, args.amount),
            )
        else:
            rows = connection.execute(
                """SELECT category, SUM(paise) FROM expenses
                   WHERE day LIKE ? GROUP BY category ORDER BY category""",
                (month + "-%",),
            ).fetchall()
            for name, amount in rows:
                print(f"{name}: {format_amount(amount)}")
            print(f"Total: {format_amount(sum(amount for _, amount in rows))}")


if __name__ == "__main__":
    main()
