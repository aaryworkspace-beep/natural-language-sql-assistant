-- Run inside ecommerce_db. Idempotent creation. Existing tables are not altered.
CREATE TABLE IF NOT EXISTS customers (
 customer_id CHAR(32) PRIMARY KEY COMMENT 'Order-specific customer identifier',
 customer_unique_id CHAR(32) NOT NULL COMMENT 'Identifier for a person across orders',
 customer_zip_code_prefix CHAR(5) NOT NULL COMMENT 'Five-digit Brazilian postal prefix',
 customer_city VARCHAR(100) NOT NULL COMMENT 'Customer city', customer_state CHAR(2) NOT NULL COMMENT 'Brazilian state abbreviation',
 INDEX idx_customer_unique (customer_unique_id), INDEX idx_customer_zip (customer_zip_code_prefix)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin COMMENT='Order-specific customer records';
CREATE TABLE IF NOT EXISTS sellers (
 seller_id CHAR(32) PRIMARY KEY COMMENT 'Seller identifier', seller_zip_code_prefix CHAR(5) NOT NULL COMMENT 'Five-digit Brazilian postal prefix',
 seller_city VARCHAR(100) NOT NULL COMMENT 'Seller city', seller_state CHAR(2) NOT NULL COMMENT 'Brazilian state abbreviation', INDEX idx_seller_zip (seller_zip_code_prefix)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin COMMENT='Marketplace sellers';
CREATE TABLE IF NOT EXISTS product_category_translation (
 product_category_name VARCHAR(100) PRIMARY KEY COMMENT 'Original Portuguese category', product_category_name_english VARCHAR(100) NOT NULL COMMENT 'English translation'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin COMMENT='Provided category translations';
CREATE TABLE IF NOT EXISTS products (
 product_id CHAR(32) PRIMARY KEY COMMENT 'Product identifier', product_category_name VARCHAR(100) NULL COMMENT 'Portuguese category with optional translation',
 product_name_lenght INT NULL COMMENT 'Product name length as provided', product_description_lenght INT NULL COMMENT 'Description length as provided', product_photos_qty INT NULL COMMENT 'Number of product photos',
 product_weight_g INT NULL COMMENT 'Weight in grams', product_length_cm INT NULL COMMENT 'Length in centimeters', product_height_cm INT NULL COMMENT 'Height in centimeters', product_width_cm INT NULL COMMENT 'Width in centimeters',
 INDEX idx_product_category (product_category_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin COMMENT='Products and physical characteristics';
CREATE TABLE IF NOT EXISTS orders (
 order_id CHAR(32) PRIMARY KEY COMMENT 'Order identifier', customer_id CHAR(32) NOT NULL COMMENT 'Order customer', order_status VARCHAR(30) NOT NULL COMMENT 'Current order status',
 order_purchase_timestamp DATETIME NOT NULL COMMENT 'Purchase timestamp', order_approved_at DATETIME NULL COMMENT 'Approval timestamp', order_delivered_carrier_date DATETIME NULL COMMENT 'Carrier handoff timestamp',
 order_delivered_customer_date DATETIME NULL COMMENT 'Customer delivery timestamp', order_estimated_delivery_date DATETIME NOT NULL COMMENT 'Estimated delivery timestamp',
 CONSTRAINT fk_orders_customer FOREIGN KEY (customer_id) REFERENCES customers(customer_id), INDEX idx_order_status (order_status), INDEX idx_order_purchase (order_purchase_timestamp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin COMMENT='Orders and fulfillment timestamps';
CREATE TABLE IF NOT EXISTS order_items (
 order_id CHAR(32) NOT NULL COMMENT 'Parent order', order_item_id INT NOT NULL COMMENT 'Item sequence within order', product_id CHAR(32) NOT NULL COMMENT 'Purchased product', seller_id CHAR(32) NOT NULL COMMENT 'Seller',
 shipping_limit_date DATETIME NOT NULL COMMENT 'Shipping deadline', price DECIMAL(12,2) NOT NULL COMMENT 'Item price in BRL', freight_value DECIMAL(12,2) NOT NULL COMMENT 'Freight charge in BRL',
 PRIMARY KEY (order_id, order_item_id), CONSTRAINT fk_items_order FOREIGN KEY (order_id) REFERENCES orders(order_id), CONSTRAINT fk_items_product FOREIGN KEY (product_id) REFERENCES products(product_id), CONSTRAINT fk_items_seller FOREIGN KEY (seller_id) REFERENCES sellers(seller_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin COMMENT='Items sold within orders';
CREATE TABLE IF NOT EXISTS order_payments (
 order_id CHAR(32) NOT NULL COMMENT 'Parent order', payment_sequential INT NOT NULL COMMENT 'Payment sequence within order', payment_type VARCHAR(30) NOT NULL COMMENT 'Payment method',
 payment_installments INT NOT NULL COMMENT 'Installment count', payment_value DECIMAL(12,2) NOT NULL COMMENT 'Payment value in BRL', PRIMARY KEY (order_id, payment_sequential), CONSTRAINT fk_payments_order FOREIGN KEY (order_id) REFERENCES orders(order_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin COMMENT='Order payment installments and methods';
CREATE TABLE IF NOT EXISTS order_reviews (
 review_id CHAR(32) NOT NULL COMMENT 'Review identifier, not globally unique', order_id CHAR(32) NOT NULL COMMENT 'Reviewed order', review_score INT NOT NULL COMMENT 'Customer rating',
 review_comment_title TEXT NULL COMMENT 'Optional review title', review_comment_message TEXT NULL COMMENT 'Optional review message', review_creation_date DATETIME NOT NULL COMMENT 'Review creation timestamp', review_answer_timestamp DATETIME NOT NULL COMMENT 'Review answer timestamp',
 PRIMARY KEY (review_id, order_id), CONSTRAINT fk_reviews_order FOREIGN KEY (order_id) REFERENCES orders(order_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin COMMENT='Customer reviews associated with orders';
CREATE TABLE IF NOT EXISTS geolocation (
 geolocation_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY COMMENT 'Surrogate identifier for a distinct geographic record',
 geolocation_zip_code_prefix CHAR(5) NOT NULL COMMENT 'Five-digit Brazilian postal prefix', geolocation_lat DOUBLE NOT NULL COMMENT 'Latitude', geolocation_lng DOUBLE NOT NULL COMMENT 'Longitude',
 geolocation_city VARCHAR(150) NOT NULL COMMENT 'City as supplied', geolocation_state VARCHAR(10) NOT NULL COMMENT 'State as supplied', INDEX idx_geo_zip (geolocation_zip_code_prefix)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin COMMENT='Distinct geographic observations with multiple coordinates per ZIP';
