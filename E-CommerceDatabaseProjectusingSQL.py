#E-CommerceDatabaseProjectusingSQL
# 1.Table Creation (DDL)

CREATE TABLE customers (   
     customer_id   INT PRIMARY KEY AUTO_INCREMENT,    
     first_name    VARCHAR(50) NOT NULL,    
     last_name     VARCHAR(50) NOT NULL,    
     email         VARCHAR(100) UNIQUE NOT NULL,   
     city          VARCHAR(50), 
     created_at    DATE DEFAULT (CURRENT_DATE) );

CREATE TABLE categories (    
    category_id   INT PRIMARY KEY AUTO_INCREMENT,    
    category_name VARCHAR(50) NOT NULL UNIQUE );

CREATE TABLE products (   
    product_id    INT PRIMARY KEY AUTO_INCREMENT,    
    product_name  VARCHAR(100) NOT NULL,   
    category_id   INT NOT NULL,  
    price        DECIMAL(10,2) NOT NULL CHECK (price >= 0),    
    stock_qty     INT NOT NULL DEFAULT 0 CHECK (stock_qty >= 0),    
    FOREIGN KEY (category_id) REFERENCES categories(category_id)
    );

CREATE TABLE orders (    
    order_id      INT PRIMARY KEY AUTO_INCREMENT,    
    customer_id   INT NOT NULL,    
    order_date    DATE NOT NULL,    
    status        VARCHAR(20) DEFAULT 'Pending'                  
                  CHECK (status IN ('Pending','Shipped','Delivered','Cancelled')), 
FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE order_items (    
    order_item_id INT PRIMARY KEY AUTO_INCREMENT,    
    order_id      INT NOT NULL,    
    product_id    INT NOT NULL,    
    quantity      INT NOT NULL CHECK (quantity > 0),    
    unit_price    DECIMAL(10,2) NOT NULL,    
    FOREIGN KEY (order_id) REFERENCES orders(order_id),   
    FOREIGN KEY (product_id) REFERENCES products(product_id) );


CREATE TABLE payments (    
    payment_id    INT PRIMARY KEY AUTO_INCREMENT,    
    order_id      INT UNIQUE NOT NULL,    
    amount        DECIMAL(10,2) NOT NULL,   
    method        VARCHAR(20),    
    paid_on       DATE,    
    FOREIGN KEY (order_id) REFERENCES orders(order_id) );


CREATE TABLE reviews (    
    review_id     INT PRIMARY KEY AUTO_INCREMENT,    
    customer_id   INT NOT NULL,    
    product_id    INT NOT NULL,    
    rating        INT CHECK (rating BETWEEN 1 AND 5),    
    review_text   VARCHAR(500),    
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),    
    FOREIGN KEY (product_id) REFERENCES products(product_id) );

#2.Sample Data
NSERT INTO customers (first_name, last_name, email, city) VALUES 
('Asha','Rao','asha@mail.com','Mangaluru'),
('Rohan','Shetty','rohan@mail.com','Udupi'), 
('Meera','Nair','meera@mail.com','Bengaluru'), 
('Imran','Khan','imran@mail.com','Mangaluru'); 

INSERT INTO categories (category_name) VALUES 
('Electronics'),('Clothing'),('Books'),('Home'); 

INSERT INTO products (product_name, category_id, price, stock_qty) VALUES
('Wireless Mouse',1,799.00,50), 
('Bluetooth Headphones',1,2499.00,20),
('Cotton T-Shirt',2,499.00,120), 
('Denim Jeans',2,1299.00,60), 
('Python Crash Course',3,650.00,35), 
('Desk Lamp',4,899.00,15); 

INSERT INTO orders (customer_id, order_date, status) VALUES 
(1,'2026-10-02','Delivered'),(2,'2026-10-15','Delivered'), 
(1,'2026-11-03','Shipped'),(3,'2026-11-20','Cancelled'), 
(4,'2026-12-01','Delivered'),(2,'2026-12-10','Pending'); 

INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES 
(1,1,2,799.00),
(1,3,1,499.00),
(2,2,1,2499.00), 
(3,5,1,650.00),
(3,6,2,899.00),
(4,4,1,1299.00), 
(5,3,3,499.00),
(6,2,1,2499.00); 

INSERT INTO payments (order_id, amount, method, paid_on) VALUES 
(1,2097.00,'UPI','2026-10-02'),(2,2499.00,'Card','2026-10-15'), 
(3,2448.00,'UPI','2026-11-03'),(5,1497.00,'Card','2026-12-01'); 

INSERT INTO reviews (customer_id, product_id, rating, review_text) VALUES
(1,1,5,'Works great, very smooth'),
(2,2,4,'Good sound quality'), 
(4,3,3,'Fabric is average'),
(1,5,5,'Excellent for beginners');


#3. Business Queries

#Q1. List all customers from Mangaluru 
 SELECT first_name, last_name, email FROM customers 
 WHERE city = 'Mangaluru'; 
 
# Q2. Products priced above 1000, cheapest first 
SELECT product_name, price FROM products 
WHERE price > 1000 
ORDER BY price ASC; 
#Q3. Total revenue from delivered orders 
SELECT SUM(oi.quantity * oi.unit_price) AS total_revenue 
FROM order_items oi 
JOIN orders o ON o.order_id = oi.order_id 
WHERE o.status = 'Delivered'; 

#Q4. Number of orders and total spend per customer 
SELECT c.customer_id, c.first_name, COUNT(DISTINCT o.order_id) AS total_orders,       
SUM(oi.quantity * oi.unit_price) AS total_spent 
FROM customers c JOIN orders o ON o.customer_id = c.customer_id 
JOIN order_items oi ON oi.order_id = o.order_id 
WHERE o.status <> 'Cancelled' 
GROUP BY c.customer_id, c.first_name 
ORDER BY total_spent DESC; 

#Q5. Best-selling products by units sold 
SELECT p.product_name, SUM(oi.quantity) AS units_sold 
FROM products p 
JOIN order_items oi ON oi.product_id = p.product_id 
JOIN orders o ON o.order_id = oi.order_id 
WHERE o.status <> 'Cancelled' 
GROUP BY p.product_name 
ORDER BY units_sold DESC LIMIT 3; 

#Q6. Revenue by category 
SELECT cat.category_name,SUM(oi.quantity * oi.unit_price) AS revenue 
FROM categories cat 
JOIN products p ON p.category_id = cat.category_id 
JOIN order_items oi ON oi.product_id = p.product_id 
JOIN orders o ON o.order_id = oi.order_id 
WHERE o.status <> 'Cancelled' 
GROUP BY cat.category_name 
ORDER BY revenue DESC; 

#Q7. Customers who have never placed an order 
SELECT c.customer_id, c.first_name, c.email 
FROM customers c 
LEFT JOIN orders o ON o.customer_id = c.customer_id 
WHERE o.order_id IS NULL; 

#Q8. Products with low stock (below 20 units) 
SELECT product_name, stock_qty 
FROM products 
WHERE stock_qty < 20 
ORDER BY stock_qty;


#Q9. Average rating per product 
 SELECT p.product_name, ROUND(AVG(r.rating), 2) AS avg_rating,       
     COUNT(*) AS num_reviews 
FROM products p 
JOIN reviews r ON r.product_id = p.product_id 
GROUP BY p.product_name 
ORDER BY avg_rating DESC; 

#Q10. Monthly sales trend 
SELECT DATE_FORMAT(o.order_date, '%Y-%m') AS month,       
SUM(oi.quantity * oi.unit_price) AS monthly_sales 
FROM orders o 
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status <> 'Cancelled' 
GROUP BY month 
ORDER BY month;

#Q11. Orders with total value above 2000 (subquery) 
SELECT o.order_id, o.order_date, t.order_total 
FROM orders o JOIN 
(SELECT order_id, SUM(quantity * unit_price) AS order_total      
 FROM order_items 
 GROUP BY order_id) t  ON t.order_id = o.order_id 
WHERE t.order_total > 2000; 

#Q12. Second-highest product price (subquery) 
SELECT MAX(price) AS second_highest_price FROM products WHERE price < (SELECT MAX(price) FROM products); 
#Q13. Rank customers by spending (window function) 
SELECT c.first_name,       SUM(oi.quantity * oi.unit_price) AS total_spent,       RANK() OVER (ORDER BY SUM(oi.quantity * oi.unit_price) DESC) AS spend_rank 
FROM customers c 
JOIN orders o ON o.customer_id = c.customer_id 
JOIN order_items oi ON oi.order_id = o.order_id 
WHERE o.status <> 'Cancelled' 
GROUP BY c.customer_id, c.first_name; 

#Q14. Running total of sales by date (window function) 
SELECT o.order_date,       SUM(oi.quantity * oi.unit_price) AS daily_sales,       SUM(SUM(oi.quantity * oi.unit_price)) OVER (ORDER BY o.order_date) AS running_total 
FROM orders o 
JOIN order_items oi ON oi.order_id = o.order_id 
WHERE o.status <> 'Cancelled' 
GROUP BY o.order_date; 

#Q15. Orders with payment pending or missing (LEFT JOIN) 
SELECT o.order_id, o.status, p.payment_id 
FROM orders o 
LEFT JOIN payments p ON p.order_id = o.order_id 
WHERE p.payment_id IS NULL; 

#Q16. Cancellation rate 
SELECT ROUND(100.0 * SUM(CASE WHEN status = 'Cancelled' THEN 1 ELSE 0 END)            / COUNT(*), 2) AS cancel_rate_pct 
FROM orders; 

#Q17. Create a view for order summaries 
CREATE VIEW order_summary AS
SELECT o.order_id, c.first_name, o.order_date, o.status,       SUM(oi.quantity * oi.unit_price) AS order_total 
FROM orders o 
JOIN customers c 
ON c.customer_id = o.customer_id 
JOIN order_items oi 
ON oi.order_id = o.order_id 
GROUP BY o.order_id, c.first_name, o.order_date, o.status; 
SELECT * FROM order_summary 
WHERE status = 'Delivered';