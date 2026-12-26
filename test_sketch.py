from unittest import TestCase
import sqlite3
from sketch import diagram, names


class SchemaTests(TestCase):
    def test_schema_only(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("""
        CREATE TABLE team(a INT, b INT, PRIMARY KEY(a,b));
        CREATE TABLE "user log"(x INT, y INT, label TEXT, FOREIGN KEY(x,y) REFERENCES team(a,b));
        INSERT INTO "user log" VALUES(1,2,'private');
        """)
        text = diagram(db)
        self.assertIn("INT a PK", text)
        self.assertIn("INT y FK", text)
        self.assertEqual(text.count(".."), 1)
        self.assertIn('user_log : "x, y"', text)
        self.assertNotIn("private", text)

    def test_unique_names(self):
        self.assertEqual(list(names(["2", "x y", "x-y"]).values()), ["n_2", "x_y", "x_y_2"])
