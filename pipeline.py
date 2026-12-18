"""Importação transacional e repetível de vendas em centavos."""
import argparse
import csv
import json
import sqlite3
from datetime import date


def process(source, db):
    db.execute("""CREATE TABLE IF NOT EXISTS sales(
        id TEXT PRIMARY KEY, day TEXT NOT NULL, cents INTEGER NOT NULL)""")
    rows = csv.DictReader(source)
    if rows.fieldnames != ["id", "data", "centavos"]:
        raise ValueError("Cabeçalho esperado: id,data,centavos")
    errors, added, duplicates = [], 0, 0
    with db:
        for row in rows:
            try:
                key = (row["id"] or "").strip()
                day = date.fromisoformat(row["data"] or "").isoformat()
                cents = int(row["centavos"] or "")
                if not key or not 0 < cents <= 100_000_000 or None in row:
                    raise ValueError
            except ValueError:
                errors.append({"linha": rows.line_num, "erro": "dados inválidos"})
                continue
            old = db.execute("SELECT day,cents FROM sales WHERE id=?", (key,)).fetchone()
            if old is None:
                db.execute("INSERT INTO sales VALUES (?,?,?)", (key, day, cents))
                added += 1
            elif old == (day, cents):
                duplicates += 1
            else:
                errors.append({"linha": rows.line_num, "erro": "ID em conflito"})
        totals = db.execute("SELECT day,SUM(cents) FROM sales GROUP BY day ORDER BY day")
        return {"novas": added, "repetidas": duplicates, "erros": errors,
                "centavos_por_dia": dict(totals)}


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("csv")
    cli.add_argument("--db", default="sales.db")
    args = cli.parse_args()
    with open(args.csv, encoding="utf-8-sig", newline="") as source:
        print(json.dumps(process(source, sqlite3.connect(args.db)), indent=2, ensure_ascii=False))
