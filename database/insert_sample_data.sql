USE rentmate;

-- Password hashes are placeholders for the SQL-only phase.
-- Flask will replace these with werkzeug/scrypt hashes during registration.
INSERT INTO user_roles (role_name) VALUES ('renter'), ('owner'), ('admin');

INSERT INTO users (full_name, email, password_hash, phone, status) VALUES
('Aarav Sharma', 'aarav@example.com', 'SAMPLE_HASH', '9876543210', 'active'),
('Meera Patel', 'meera@example.com', 'SAMPLE_HASH', '9876543211', 'active'),
('Kabir Singh', 'kabir@example.com', 'SAMPLE_HASH', '9876543212', 'active'),
('Nisha Verma', 'nisha@example.com', 'SAMPLE_HASH', '9876543213', 'active'),
('Admin User', 'admin@example.com', 'SAMPLE_HASH', '9876543214', 'active');

INSERT INTO user_role_assignments (user_id, role_id)
SELECT u.user_id, r.role_id
FROM users u
JOIN user_roles r ON
    (u.email = 'aarav@example.com' AND r.role_name = 'renter')
 OR (u.email = 'meera@example.com' AND r.role_name = 'owner')
 OR (u.email = 'kabir@example.com' AND r.role_name = 'renter')
 OR (u.email = 'nisha@example.com' AND r.role_name = 'owner')
 OR (u.email = 'admin@example.com' AND r.role_name = 'admin');

INSERT INTO categories (category_name, description) VALUES
('Laptops and Tablets', 'Portable computers and tablets'),
('Photography', 'Cameras, lenses and photography accessories'),
('Projectors', 'Projectors and presentation equipment'),
('Musical Instruments', 'Guitars, keyboards and audio instruments'),
('Sports Equipment', 'Sports, fitness and outdoor equipment'),
('Tools', 'Hand tools and electronic tools');

INSERT INTO equipment
(owner_id, category_id, title, brand, model, description, daily_rate, security_deposit,
 condition_status, availability_status, location)
VALUES
((SELECT user_id FROM users WHERE email='meera@example.com'),
 (SELECT category_id FROM categories WHERE category_name='Laptops and Tablets'),
 'Dell Latitude Laptop', 'Dell', 'Latitude 5420',
 'Core i5 laptop suitable for student projects.', 500.00, 3000.00, 'excellent', 'available', 'Pune'),
((SELECT user_id FROM users WHERE email='meera@example.com'),
 (SELECT category_id FROM categories WHERE category_name='Photography'),
 'Canon DSLR Camera', 'Canon', 'EOS 250D',
 'DSLR camera kit with 18-55mm lens.', 800.00, 5000.00, 'good', 'available', 'Pune'),
((SELECT user_id FROM users WHERE email='nisha@example.com'),
 (SELECT category_id FROM categories WHERE category_name='Projectors'),
 'Epson Portable Projector', 'Epson', 'EB-X06',
 'Compact projector for presentations and events.', 650.00, 4000.00, 'good', 'available', 'Mumbai'),
((SELECT user_id FROM users WHERE email='nisha@example.com'),
 (SELECT category_id FROM categories WHERE category_name='Musical Instruments'),
 'Yamaha Acoustic Guitar', 'Yamaha', 'F310',
 'Beginner acoustic guitar with gig bag.', 300.00, 1500.00, 'excellent', 'available', 'Mumbai');

INSERT INTO equipment_images (equipment_id, image_path, is_primary)
SELECT e.equipment_id,
       CONCAT(
           '/static/images/equipment/',
           CASE c.category_name
               WHEN 'Laptops and Tablets' THEN 'tablet'
               WHEN 'Photography' THEN 'camera'
               WHEN 'Projectors' THEN 'projector'
               WHEN 'Musical Instruments' THEN 'guitar'
               WHEN 'Sports Equipment' THEN 'bicycle'
               WHEN 'Tools' THEN 'tools'
               ELSE 'equipment'
           END,
           '.svg'
       ),
       TRUE
FROM equipment e
JOIN categories c ON c.category_id = e.category_id;

INSERT INTO bookings
(equipment_id, renter_id, owner_id, start_date, end_date, daily_rate_snapshot,
 security_deposit_snapshot, total_amount, status)
VALUES
(1, (SELECT user_id FROM users WHERE email='aarav@example.com'),
 (SELECT user_id FROM users WHERE email='meera@example.com'),
 '2026-12-05', '2026-12-07', 500.00, 3000.00, 4000.00, 'approved'),
(2, (SELECT user_id FROM users WHERE email='kabir@example.com'),
 (SELECT user_id FROM users WHERE email='meera@example.com'),
  '2026-11-10', '2026-11-12', 800.00, 5000.00, 6600.00, 'completed');
