"""Importação transacional e repetível de vendas em centavos."""
import argparse
from pathlib import Path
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
                amount = (row["centavos"] or "").strip()
                if not amount.isascii() or not amount.isdecimal():
                    raise ValueError
                cents = int(amount)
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


def export_reports(report, destination):
    """Create a fresh report directory, never overwrite a previous run."""
    path = Path(destination)
    path.mkdir(parents=True, exist_ok=False)
    with (path / "rejeicoes.csv").open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=["linha", "erro"])
        writer.writeheader()
        writer.writerows(report["erros"])
    with (path / "vendas_diarias.csv").open("w", newline="", encoding="utf-8") as output:
        writer = csv.writer(output)
        writer.writerow(["data", "centavos"])
        writer.writerows(report["centavos_por_dia"].items())


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("csv")
    cli.add_argument("--db", default="sales.db")
    cli.add_argument("--export", type=Path, help="nova pasta com os dois relatórios CSV")
    args = cli.parse_args()
    if args.export and args.export.exists():
        cli.error("Escolha uma pasta de relatório que ainda não existe.")
    with open(args.csv, encoding="utf-8-sig", newline="") as source:
        db = sqlite3.connect(args.db)
        try:
            report = process(source, db)
        finally:
            db.close()
    if args.export:
        export_reports(report, args.export)
    print(json.dumps(report, indent=2, ensure_ascii=False))
