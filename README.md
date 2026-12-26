# Flower shop sales in SQLite

I designed a nine-table database for a fictional flower shop as part of my database course. My original design used MySQL. This repository contains the SQLite version I tested.

## Which orders count as sales?

Two completed orders contribute 140 units in total. An order worth 20 is still pending. I join each sale to its order by ID and check the order status before adding up revenue.

~~~sql
SELECT o.order_id, o.total_amount
FROM Sale AS s
JOIN CustomerOrder AS o ON o.order_id = s.order_id
WHERE o.status = 'completed'
ORDER BY o.order_id;
~~~

| Order | Shop | Amount |
|---|---|---:|
| 1 | Flower Heaven | 50 |
| 3 | Petals & Stems | 90 |

The [report queries](sqlite/select_examples.sql) group sales by shop and day. The example uses current bouquet prices and assumes no discounts.

## Run with Python 3.13

Only the Python standard library is needed.

~~~sh
python run.py
python -m unittest -v
~~~

The script loads the [schema](sqlite/create_schema.sql) and [fictional records](sqlite/insert_data.sql), checks keys and line totals, then writes `outputs/flower_shop.db` and `outputs/report.json`.
