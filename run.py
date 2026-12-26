"""Build and query the flower shop database using SQLite."""
from pathlib import Path
from contextlib import closing
import json
import sqlite3
import tempfile

BASE = Path(__file__).resolve().parent
TABLES = ['Customer', 'Flower', 'Bouquet', 'Shop', 'Florist',
          'CustomerOrder', 'OrderDetail', 'Sale', 'Composition']


def create_database():
    conn = sqlite3.connect(':memory:')
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    conn.executescript((BASE / 'sqlite' / 'create_schema.sql').read_text(encoding='utf-8-sig'))
    conn.executescript((BASE / 'sqlite' / 'insert_data.sql').read_text(encoding='utf-8-sig'))
    return conn


def check_database(conn):
    if conn.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
        raise ValueError('Database integrity check failed.')
    if conn.execute('PRAGMA foreign_key_check').fetchall():
        raise ValueError('Database has broken foreign keys.')

    # The demo has no discounts: totals must match the bouquet prices and quantities.
    wrong_totals = conn.execute('''
        SELECT o.order_id
        FROM CustomerOrder o
        LEFT JOIN OrderDetail d ON o.order_id = d.order_id
        LEFT JOIN Bouquet b ON d.bouquet_id = b.bouquet_id
        GROUP BY o.order_id, o.total_amount
        HAVING COUNT(d.order_detail_id) = 0
            OR ROUND(SUM(d.quantity * b.price), 2) != ROUND(o.total_amount, 2)
    ''').fetchall()
    if wrong_totals:
        raise ValueError('Order totals do not match the order details.')
    wrong_sales = conn.execute('''
        SELECT o.order_id
        FROM CustomerOrder o
        LEFT JOIN Sale s ON o.order_id = s.order_id
        WHERE (o.status = 'completed' AND s.sale_id IS NULL)
           OR (o.status != 'completed' AND s.sale_id IS NOT NULL)
           OR s.sale_date < o.order_date
    ''').fetchall()
    if wrong_sales:
        raise ValueError('Sales must correspond to completed orders and valid dates.')


def get_report(conn):
    check_database(conn)
    table_counts = {}
    for table in TABLES:
        table_counts[table] = conn.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]
    query_results = []
    sql = (BASE / 'sqlite' / 'select_examples.sql').read_text(encoding='utf-8-sig')
    for query in sql.split(';'):
        if query.strip():
            rows = conn.execute(query).fetchall()
            query_results.append({'query': query.strip(), 'rows': [dict(row) for row in rows]})
    return {'fictional_example_data': True, 'integrity_check': 'ok',
            'table_counts': table_counts, 'queries': query_results}


def save_database(conn, destination):
    # Replace the output only after the new database has been written and checked.
    check_database(conn)
    if conn.in_transaction:
        raise ValueError('Commit changes before saving the database.')
    destination = Path(destination)
    destination.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        new_db = Path(tmp) / 'flower_shop.db'
        with closing(sqlite3.connect(new_db)) as target:
            conn.backup(target)
        new_db.replace(destination)


def main():
    out = BASE / 'outputs'
    with closing(create_database()) as conn:
        report = get_report(conn)
        save_database(conn, out / 'flower_shop.db')
    (out / 'report.json').write_text(json.dumps(report, indent=2, allow_nan=False), encoding='utf-8')
    print('Tables:', report['table_counts'])
    for result in report['queries']:
        print(result['query'].splitlines()[0])
        for row in result['rows']:
            print(row)


if __name__ == '__main__':
    main()
