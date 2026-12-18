import io
import sqlite3
import unittest
from pipeline import process


class ImportTest(unittest.TestCase):
    def test_replay(self):
        db = sqlite3.connect(":memory:")
        for count in [2, 0]:
            with open("example.csv") as f:
                report = process(f, db)
            self.assertEqual(report["novas"], count)
            self.assertEqual(report["repetidas"], 3-count)
            self.assertEqual(len(report["erros"]), 2)
            self.assertEqual(report["centavos_por_dia"], {"2026-12-01": 13700})

    def test_schema(self):
        with self.assertRaises(ValueError):
            process(io.StringIO("preco,id"), sqlite3.connect(":memory:"))

    def test_exports(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        import csv
        from pipeline import export_reports

        with TemporaryDirectory() as tmp:
            target = Path(tmp) / "out"
            with open("example.csv") as source:
                result = process(source, sqlite3.connect(":memory:"))
            export_reports(result, target)
            with (target / "rejeicoes.csv").open(encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
                self.assertEqual([r["linha"] for r in rows], ["5", "6"])
            with (target / "vendas_diarias.csv").open() as f:
                self.assertEqual(list(csv.reader(f))[1], ["2026-12-01", "13700"])
            with self.assertRaises(FileExistsError):
                export_reports(result, target)

    def test_amount_format(self):
        rows = "id,data,centavos\nA,2026-01-01,1_00\nB,2026-01-01,20.50\n"
        report = process(io.StringIO(rows), sqlite3.connect(":memory:"))
        self.assertEqual(len(report["erros"]), 2)
        self.assertEqual(report["novas"], 0)
