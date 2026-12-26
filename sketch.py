"""Print a Mermaid ER diagram from an existing SQLite database."""

import argparse
from pathlib import Path
import re
import sqlite3
from contextlib import closing


def names(items):
    """Convert identifiers to Mermaid-safe names without collapsing duplicates."""
    taken, result = set(), {}
    for item in items:
        stem = re.sub(r"[^a-zA-Z0-9_]", "_", item) or "column"
        if not stem[0].isalpha():
            stem = "n_" + stem
        name = stem
        i = 1
        while name.casefold() in taken:
            i += 1
            name = f"{stem}_{i}"
        taken.add(name.casefold())
        result[item] = name
    return result


def diagram(db):
    rows = db.execute("SELECT name FROM sqlite_schema WHERE type='table' "
                      "AND name NOT GLOB 'sqlite_*' ORDER BY name")
    tables = names(row[0] for row in rows)
    lookup = {k.lower(): v for k, v in tables.items()}
    lines, edges = ["erDiagram"], []
    for table, alias in tables.items():
        fields = list(db.execute("SELECT name, type, pk FROM pragma_table_info(?)", (table,)))
        cols = names(field[0] for field in fields)
        by_column = {raw.lower(): clean for raw, clean in cols.items()}
        links = list(db.execute('SELECT id, "table", "from" FROM pragma_foreign_key_list(?) '
                                'ORDER BY id, seq', (table,)))
        groups = {}
        foreign = set()
        for index, target, column in links:
            foreign.add(column.lower())
            if target.lower() in lookup:
                groups.setdefault((index, target.lower()), []).append(by_column[column.lower()])
        lines.append(f"    {alias} {{")
        for name, kind, primary in fields:
            tags = [tag for tag, active in (("PK", primary), ("FK", name.lower() in foreign)) if active]
            dtype = re.sub("[^A-Za-z0-9_]", "_", kind) or "untyped"
            if not dtype[0].isalpha():
                dtype = "type_" + dtype
            lines.append(f"        {dtype} {cols[name]}" + (" " + ", ".join(tags) if tags else ""))
        lines.append("    }")
        for (_, target), columns in groups.items():
            edges.append(f'    {lookup[target]} |o..o{{ {alias} : "{", ".join(columns)}"')
    return "\n".join(lines + edges)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    args = parser.parse_args()
    try:
        uri = args.database.resolve().as_uri() + "?mode=ro"
        with closing(sqlite3.connect(uri, uri=True)) as db:
            print(diagram(db))
    except sqlite3.Error as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
