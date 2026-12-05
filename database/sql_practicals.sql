USE rentmate;

-- Safe DDL/DML practice table; this script does not alter application tables.
DROP TABLE IF EXISTS ddl_demo_table;
DROP TABLE IF EXISTS ddl_demo_renamed;
CREATE TABLE ddl_demo_table (
    demo_id INT NOT NULL AUTO_INCREMENT,
    item_name VARCHAR(80) NOT NULL,
    quantity INT NOT NULL DEFAULT 1,
    daily_rate DECIMAL(8,2) NOT NULL,
    PRIMARY KEY (demo_id),
    CONSTRAINT chk_demo_quantity CHECK (quantity > 0),
    CONSTRAINT chk_demo_rate CHECK (daily_rate > 0)
);

INSERT INTO ddl_demo_table (item_name, quantity, daily_rate)
VALUES ('Sample projector', 1, 25.00), ('Sample camera', 2, 40.00);

SELECT * FROM ddl_demo_table;

UPDATE ddl_demo_table SET daily_rate = 28.00 WHERE item_name = 'Sample projector';
DELETE FROM ddl_demo_table WHERE item_name = 'Sample camera';
SELECT * FROM ddl_demo_table;

ALTER TABLE ddl_demo_table ADD COLUMN notes VARCHAR(120) NULL;
ALTER TABLE ddl_demo_table MODIFY item_name VARCHAR(120) NOT NULL;
RENAME TABLE ddl_demo_table TO ddl_demo_renamed;
TRUNCATE TABLE ddl_demo_renamed;
DROP TABLE ddl_demo_renamed;

-- Other retrieval patterns using application tables.
SELECT DISTINCT location FROM equipment WHERE location IS NOT NULL ORDER BY location;
SELECT equipment_id, title, daily_rate FROM equipment WHERE daily_rate BETWEEN 300 AND 800;
SELECT equipment_id, title FROM equipment WHERE category_id IN (1, 2, 3);
SELECT user_id, full_name FROM users WHERE phone IS NULL OR phone = '';
SELECT title FROM equipment WHERE title LIKE '%Camera%';

-- Invalid examples (uncomment one at a time; each should be rejected).
-- INSERT INTO ddl_demo_table (item_name, quantity, daily_rate) VALUES ('Invalid', 0, 10.00);
-- INSERT INTO users (full_name, email, password_hash) VALUES ('Duplicate', 'aarav@example.com', 'x');
