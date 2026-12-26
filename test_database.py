from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest
from run import create_database, check_database, get_report, save_database


class FlowerShop(unittest.TestCase):
    def setUp(self):
        self.conn = create_database()
        self.addCleanup(self.conn.close)

    def test_tables_and_reports(self):
        report = get_report(self.conn)
        self.assertEqual(len(report['table_counts']), 9)
        self.assertEqual(report['table_counts']['CustomerOrder'], 3)
        self.assertEqual(report['table_counts']['Sale'], 2)
        shop_sales = report['queries'][2]['rows']
        self.assertEqual([row['total_sales'] for row in shop_sales], [50, 90])
        self.assertEqual(sum(row['sales'] for row in shop_sales), 2)
        self.assertEqual(sum(row['total_sales'] for row in report['queries'][3]['rows']), 140)

    def test_constraints(self):
        queries = [
            "UPDATE CustomerOrder SET status = 'unknown' WHERE order_id = 1",
            'UPDATE OrderDetail SET quantity = 0 WHERE order_detail_id = 1',
            'UPDATE OrderDetail SET bouquet_id = 999 WHERE order_detail_id = 1',
            'UPDATE Flower SET price = -1 WHERE flower_id = 1',
            "UPDATE Flower SET price = 'invalid' WHERE flower_id = 1",
            'INSERT INTO Composition VALUES (1, 1, 10)',
            "INSERT INTO Sale (sale_date, order_id) VALUES ('2024-07-01 10:00:00', 1)"
        ]
        for query in queries:
            with self.subTest(query=query), self.assertRaises(sqlite3.IntegrityError):
                self.conn.execute(query)

    def test_inconsistent_data_preserves_database(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / 'flower_shop.db'
            save_database(self.conn, dest)
            with closing(create_database()) as fresh:
                save_database(fresh, dest)
            with closing(sqlite3.connect(dest)) as saved:
                self.assertEqual(saved.execute('SELECT COUNT(*) FROM Sale').fetchone()[0], 2)
            self.conn.execute('UPDATE CustomerOrder SET total_amount = 1 WHERE order_id = 1')
            previous = dest.read_bytes()
            with self.assertRaises(ValueError):
                save_database(self.conn, dest)
            self.assertEqual(dest.read_bytes(), previous)
            self.conn.rollback()
            self.conn.execute("INSERT INTO Sale (sale_date, order_id) VALUES ('2024-07-01 10:00:00', 2)")
            with self.assertRaises(ValueError):
                check_database(self.conn)


if __name__ == '__main__':
    unittest.main()
