-- ============================================================
-- Sales Growth Trend Analysis System - Database Schema
-- Database: sales_analysis
-- Author: Full Stack Developer
-- Version: 1.0 (Production Ready)
-- ============================================================

-- Create and select database
CREATE DATABASE IF NOT EXISTS sales_analysis
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE sales_analysis;

-- ============================================================
-- TABLE: users
-- Stores authenticated user accounts
-- ============================================================
CREATE TABLE IF NOT EXISTS users (
    id            INT PRIMARY KEY AUTO_INCREMENT,
    username      VARCHAR(100)  NOT NULL,
    email         VARCHAR(150)  NOT NULL UNIQUE,
    password      VARCHAR(255)  NOT NULL,
    created_at    TIMESTAMP     DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_email (email),
    INDEX idx_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- TABLE: sales
-- Stores individual sales transaction records
-- ============================================================
CREATE TABLE IF NOT EXISTS sales (
    id            INT PRIMARY KEY AUTO_INCREMENT,
    order_id      VARCHAR(50)    NOT NULL UNIQUE,
    order_date    DATE           NOT NULL,
    product_name  VARCHAR(150)   NOT NULL,
    category      VARCHAR(100)   NOT NULL,
    region        VARCHAR(100)   NOT NULL,
    sales_amount  DECIMAL(10,2)  NOT NULL DEFAULT 0.00,
    quantity      INT            NOT NULL DEFAULT 1,
    profit        DECIMAL(10,2)  NOT NULL DEFAULT 0.00,
    created_at    TIMESTAMP      DEFAULT CURRENT_TIMESTAMP,
    updated_at    TIMESTAMP      DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_order_date (order_date),
    INDEX idx_category   (category),
    INDEX idx_region     (region),
    INDEX idx_product    (product_name),
    CONSTRAINT chk_sales_amount CHECK (sales_amount >= 0),
    CONSTRAINT chk_quantity     CHECK (quantity > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- SAMPLE DATA: users (password = 'Admin@1234' hashed)
-- ============================================================
INSERT INTO users (username, email, password) VALUES
('admin', 'admin@salesgrowth.com',
 'pbkdf2:sha256:260000$placeholder_hash_replace_with_real_one');

-- ============================================================
-- SAMPLE DATA: sales (3 years of realistic data)
-- ============================================================
INSERT INTO sales (order_id, order_date, product_name, category, region, sales_amount, quantity, profit) VALUES
-- 2022 Data
('ORD-2022-001', '2022-01-05', 'Laptop Pro 15',       'Electronics',  'North', 1250.00, 2,  375.00),
('ORD-2022-002', '2022-01-12', 'Wireless Mouse',      'Electronics',  'South', 45.99,   10,  18.40),
('ORD-2022-003', '2022-01-20', 'Office Chair Deluxe', 'Furniture',    'East',  320.00,  3,   96.00),
('ORD-2022-004', '2022-02-03', 'Standing Desk',       'Furniture',    'West',  580.00,  1,  174.00),
('ORD-2022-005', '2022-02-15', 'Python Masterclass',  'Books',        'North', 49.99,   20,  24.99),
('ORD-2022-006', '2022-02-28', 'Tablet Air',          'Electronics',  'South', 799.00,  4,  239.70),
('ORD-2022-007', '2022-03-10', 'Ergonomic Keyboard',  'Electronics',  'East',  129.00,  6,   51.60),
('ORD-2022-008', '2022-03-22', 'Bookshelf Oak',       'Furniture',    'West',  245.00,  2,   73.50),
('ORD-2022-009', '2022-04-05', 'Data Science Book',   'Books',        'North', 59.99,   15,  29.99),
('ORD-2022-010', '2022-04-18', 'Monitor 27 4K',       'Electronics',  'South', 650.00,  3,  195.00),
('ORD-2022-011', '2022-05-02', 'Coffee Table',        'Furniture',    'East',  185.00,  4,   55.50),
('ORD-2022-012', '2022-05-15', 'Smartphone X12',      'Electronics',  'West',  999.00,  5,  299.70),
('ORD-2022-013', '2022-06-08', 'ML Engineering Book', 'Books',        'North', 54.99,   12,  27.49),
('ORD-2022-014', '2022-06-20', 'USB-C Hub',           'Electronics',  'South', 79.99,   8,   31.99),
('ORD-2022-015', '2022-07-03', 'Sofa Compact',        'Furniture',    'East',  890.00,  1,  267.00),
('ORD-2022-016', '2022-07-17', 'Smart Watch S3',      'Electronics',  'West',  349.00,  6,  104.70),
('ORD-2022-017', '2022-08-04', 'JavaScript Guide',    'Books',        'North', 44.99,   18,  22.49),
('ORD-2022-018', '2022-08-20', 'Webcam HD',           'Electronics',  'South', 99.00,   7,   39.60),
('ORD-2022-019', '2022-09-06', 'Wardrobe 3-Door',     'Furniture',    'East',  560.00,  2,  168.00),
('ORD-2022-020', '2022-09-19', 'Gaming Headset',      'Electronics',  'West',  199.00,  5,   79.60),
('ORD-2022-021', '2022-10-02', 'React Handbook',      'Books',        'North', 39.99,   25,  19.99),
('ORD-2022-022', '2022-10-15', 'Bluetooth Speaker',   'Electronics',  'South', 149.00,  4,   59.60),
('ORD-2022-023', '2022-11-07', 'TV Cabinet',          'Furniture',    'East',  420.00,  3,  126.00),
('ORD-2022-024', '2022-11-20', 'Laptop Pro 13',       'Electronics',  'West',  1099.00, 3,  329.70),
('ORD-2022-025', '2022-12-05', 'AWS Cloud Book',      'Books',        'North', 64.99,   10,  32.49),
('ORD-2022-026', '2022-12-18', 'Noise Cancel Headphones','Electronics','South',299.00,  6,  119.60),

-- 2023 Data (growth ~15%)
('ORD-2023-001', '2023-01-08', 'Laptop Pro 15',       'Electronics',  'North', 1350.00, 3,  405.00),
('ORD-2023-002', '2023-01-19', 'Wireless Mouse Pro',  'Electronics',  'South', 59.99,   12,  23.99),
('ORD-2023-003', '2023-02-05', 'Executive Desk',      'Furniture',    'East',  720.00,  2,  216.00),
('ORD-2023-004', '2023-02-17', 'Python Advanced',     'Books',        'West',  69.99,   22,  34.99),
('ORD-2023-005', '2023-03-04', 'iPad Pro',            'Electronics',  'North', 1099.00, 4,  329.70),
('ORD-2023-006', '2023-03-21', 'L-Shaped Desk',       'Furniture',    'South', 649.00,  3,  194.70),
('ORD-2023-007', '2023-04-09', 'Docker Deep Dive',    'Books',        'East',  49.99,   16,  24.99),
('ORD-2023-008', '2023-04-25', 'Monitor 32 4K',       'Electronics',  'West',  899.00,  2,  269.70),
('ORD-2023-009', '2023-05-08', 'Sectional Sofa',      'Furniture',    'North', 1450.00, 1,  435.00),
('ORD-2023-010', '2023-05-22', 'iPhone 15',           'Electronics',  'South', 1199.00, 5,  359.70),
('ORD-2023-011', '2023-06-06', 'Flask Mastery',       'Books',        'East',  44.99,   20,  22.49),
('ORD-2023-012', '2023-06-19', 'Smart Watch S4',      'Electronics',  'West',  399.00,  7,  119.70),
('ORD-2023-013', '2023-07-03', 'Queen Bed Frame',     'Furniture',    'North', 780.00,  2,  234.00),
('ORD-2023-014', '2023-07-18', 'Mechanical Keyboard', 'Electronics',  'South', 189.00,  8,   75.60),
('ORD-2023-015', '2023-08-04', 'Kubernetes Book',     'Books',        'East',  59.99,   14,  29.99),
('ORD-2023-016', '2023-08-20', 'Gaming Monitor',      'Electronics',  'West',  749.00,  3,  224.70),
('ORD-2023-017', '2023-09-07', 'Dining Table Set',    'Furniture',    'North', 1120.00, 1,  336.00),
('ORD-2023-018', '2023-09-21', 'Galaxy S23',          'Electronics',  'South', 1049.00, 4,  314.70),
('ORD-2023-019', '2023-10-05', 'System Design Book',  'Books',        'East',  54.99,   18,  27.49),
('ORD-2023-020', '2023-10-19', 'Air Purifier Pro',    'Electronics',  'West',  349.00,  5,  104.70),
('ORD-2023-021', '2023-11-06', 'Office Bookshelf',    'Furniture',    'North', 295.00,  4,   88.50),
('ORD-2023-022', '2023-11-22', 'MacBook Air M2',      'Electronics',  'South', 1299.00, 3,  389.70),
('ORD-2023-023', '2023-12-08', 'Clean Code Book',     'Books',        'East',  39.99,   30,  19.99),
('ORD-2023-024', '2023-12-20', 'Laptop Stand Pro',    'Electronics',  'West',  89.99,   9,   35.99),

-- 2024 Data (growth ~20%)
('ORD-2024-001', '2024-01-06', 'MacBook Pro M3',      'Electronics',  'North', 2499.00, 2,  749.70),
('ORD-2024-002', '2024-01-18', 'Smart Display',       'Electronics',  'South', 249.00,  6,   99.60),
('ORD-2024-003', '2024-02-03', 'Ergonomic Chair Pro', 'Furniture',    'East',  850.00,  3,  255.00),
('ORD-2024-004', '2024-02-16', 'AI Engineering Book', 'Books',        'West',  79.99,   25,  39.99),
('ORD-2024-005', '2024-03-02', 'iPad Pro M4',         'Electronics',  'North', 1299.00, 4,  389.70),
('ORD-2024-006', '2024-03-18', 'Height Adj Desk',     'Furniture',    'South', 999.00,  2,  299.70),
('ORD-2024-007', '2024-04-06', 'LLM Handbook',        'Books',        'East',  69.99,   20,  34.99),
('ORD-2024-008', '2024-04-22', 'OLED TV 55',          'Electronics',  'West',  1499.00, 2,  449.70),
('ORD-2024-009', '2024-05-09', 'Modular Sofa',        'Furniture',    'North', 2100.00, 1,  630.00),
('ORD-2024-010', '2024-05-24', 'iPhone 16 Pro',       'Electronics',  'South', 1399.00, 5,  419.70),
('ORD-2024-011', '2024-06-07', 'DevOps Mastery',      'Books',        'East',  64.99,   22,  32.49),
('ORD-2024-012', '2024-06-20', 'Apple Watch Ultra',   'Electronics',  'West',  799.00,  4,  239.70),
('ORD-2024-013', '2024-07-05', 'King Bed Frame',      'Furniture',    'North', 1250.00, 1,  375.00),
('ORD-2024-014', '2024-07-19', 'RTX 4070 GPU',        'Electronics',  'South', 599.00,  3,  179.70),
('ORD-2024-015', '2024-08-03', 'RAG Patterns Book',   'Books',        'East',  74.99,   16,  37.49),
('ORD-2024-016', '2024-08-17', 'Curved Monitor 34',   'Electronics',  'West',  999.00,  2,  299.70),
('ORD-2024-017', '2024-09-04', '10-Seater Dining',    'Furniture',    'North', 2400.00, 1,  720.00),
('ORD-2024-018', '2024-09-19', 'Galaxy S24 Ultra',    'Electronics',  'South', 1299.00, 4,  389.70),
('ORD-2024-019', '2024-10-07', 'Architecture Patterns','Books',       'East',  59.99,   20,  29.99),
('ORD-2024-020', '2024-10-22', 'Robot Vacuum Pro',    'Electronics',  'West',  599.00,  3,  179.70),
('ORD-2024-021', '2024-11-05', 'Accent Chair Set',    'Furniture',    'North', 680.00,  2,  204.00),
('ORD-2024-022', '2024-11-21', 'MacBook Air M3',      'Electronics',  'South', 1499.00, 3,  449.70),
('ORD-2024-023', '2024-12-06', 'Microservices Book',  'Books',        'East',  69.99,   28,  34.99),
('ORD-2024-024', '2024-12-19', 'NAS Storage 8TB',     'Electronics',  'West',  449.00,  2,  134.70);

-- ============================================================
-- VERIFICATION QUERIES (run to confirm setup)
-- ============================================================
-- SELECT COUNT(*) as total_sales FROM sales;
-- SELECT COUNT(*) as total_users FROM users;
-- SELECT category, SUM(sales_amount) as total FROM sales GROUP BY category;
