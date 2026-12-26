# Flower shop sales in SQLite

Which orders count as revenue? The [sales queries](sqlite/select_examples.sql) join orders to sales and group revenue by shop and day. A pending order worth 20 stays out of the total.

| Shop | Completed sales | Revenue |
|---|---:|---:|
| Flower Heaven | 1 | 50 |
| Petals & Stems | 1 | 90 |

## Reproduce the report

Run with Python 3.13 and its standard library.

```sh
python run.py
python -m unittest -v
```

The runner builds nine tables from [the schema](sqlite/create_schema.sql) and [fictional records](sqlite/insert_data.sql), checks keys and line totals, then writes `outputs/flower_shop.db` and `outputs/report.json`. The three orders illustrate the accounting rule. Amounts use arbitrary units and current bouquet prices.

Ruslan Sadyrbekov designed the original MySQL coursework database. This SQLite adaptation, corrected sample totals, checks and tests were developed with Codex assistance. Only SQLite was tested here.
