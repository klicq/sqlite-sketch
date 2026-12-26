# SQLite Sketch

Generate Mermaid diagrams from local SQLite tables, columns and foreign keys.

Run `python sketch.py app.sqlite > schema.mmd`. Paste the output into a Mermaid
viewer or a Markdown fence labeled `mermaid`.

```mermaid
erDiagram
    team {
        INTEGER id PK
    }
    member {
        INTEGER id PK
        INTEGER team_id FK
    }
    team |o..o{ member : "team_id"
```

The CLI opens an existing database read-only and uses schema metadata. Composite
foreign keys get one edge each. Edges show possible references with broad optional
cardinalities. The tool does not infer uniqueness or mandatory relationships.
Spaces and punctuation become underscores and colliding names get a numeric suffix.

## Tests

Run `python3 -m unittest -v` in the project directory with Python 3.11+.
