-- Order details with customer and employee information.
SELECT o.order_id, c.first_name || ' ' || c.last_name AS customer,
       f.first_name || ' ' || f.last_name AS florist, o.status,
       b.name AS bouquet, d.quantity, ROUND(d.quantity * b.price, 2) AS line_total
FROM CustomerOrder o
JOIN Customer c ON o.customer_id = c.customer_id
JOIN Florist f ON o.florist_id = f.florist_id
JOIN OrderDetail d ON o.order_id = d.order_id
JOIN Bouquet b ON d.bouquet_id = b.bouquet_id
ORDER BY o.order_id, d.order_detail_id;

-- Quantity of each flower in the Romantic Red bouquet.
SELECT f.name AS flower, c.quantity
FROM Composition c
JOIN Flower f ON c.flower_id = f.flower_id
WHERE c.bouquet_id = 1
ORDER BY f.flower_id;

-- Completed sales by shop. Include shops with no completed sales.
SELECT s.name AS shop, COUNT(sa.sale_id) AS sales,
       ROUND(COALESCE(SUM(CASE WHEN sa.sale_id IS NOT NULL THEN o.total_amount ELSE 0 END), 0), 2) AS total_sales
FROM Shop s
LEFT JOIN Florist f ON s.shop_id = f.shop_id
LEFT JOIN CustomerOrder o ON f.florist_id = o.florist_id AND o.status = 'completed'
LEFT JOIN Sale sa ON o.order_id = sa.order_id
GROUP BY s.shop_id, s.name
ORDER BY s.shop_id;

-- Daily revenue uses the sale date and only completed orders.
SELECT DATE(sa.sale_date) AS sale_day, COUNT(*) AS sales,
       ROUND(SUM(o.total_amount), 2) AS total_sales
FROM Sale sa
JOIN CustomerOrder o ON sa.order_id = o.order_id
WHERE o.status = 'completed'
GROUP BY DATE(sa.sale_date)
ORDER BY sale_day;
