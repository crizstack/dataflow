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
