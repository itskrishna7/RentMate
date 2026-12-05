-- Core RentMate relational schema
USE rentmate;

SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS audit_logs;
DROP TABLE IF EXISTS equipment_maintenance;
DROP TABLE IF EXISTS notifications;
DROP TABLE IF EXISTS complaints;
DROP TABLE IF EXISTS reviews;
DROP TABLE IF EXISTS returns;
DROP TABLE IF EXISTS rental_history;
DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS bookings;
DROP TABLE IF EXISTS equipment_images;
DROP TABLE IF EXISTS equipment;
DROP TABLE IF EXISTS categories;
DROP TABLE IF EXISTS user_role_assignments;
DROP TABLE IF EXISTS user_roles;
DROP TABLE IF EXISTS users;
SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE users (
    user_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    phone VARCHAR(20) NULL,
    status ENUM('active', 'suspended') NOT NULL DEFAULT 'active',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id),
    UNIQUE KEY uq_users_email (email),
    CONSTRAINT chk_users_email CHECK (email LIKE '%@%.%')
);

CREATE TABLE user_roles (
    role_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    role_name VARCHAR(20) NOT NULL,
    PRIMARY KEY (role_id),
    UNIQUE KEY uq_user_roles_name (role_name),
    CONSTRAINT chk_user_roles_name CHECK (role_name IN ('renter', 'owner', 'admin'))
);

CREATE TABLE user_role_assignments (
    user_id BIGINT UNSIGNED NOT NULL,
    role_id BIGINT UNSIGNED NOT NULL,
    PRIMARY KEY (user_id, role_id),
    CONSTRAINT fk_assignments_user FOREIGN KEY (user_id) REFERENCES users(user_id),
    CONSTRAINT fk_assignments_role FOREIGN KEY (role_id) REFERENCES user_roles(role_id)
);

CREATE TABLE categories (
    category_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    category_name VARCHAR(100) NOT NULL,
    description TEXT NULL,
    PRIMARY KEY (category_id),
    UNIQUE KEY uq_categories_name (category_name)
);

CREATE TABLE equipment (
    equipment_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    owner_id BIGINT UNSIGNED NOT NULL,
    category_id BIGINT UNSIGNED NOT NULL,
    title VARCHAR(150) NOT NULL,
    brand VARCHAR(100) NULL,
    model VARCHAR(100) NULL,
    description TEXT NULL,
    daily_rate DECIMAL(10,2) UNSIGNED NOT NULL,
    security_deposit DECIMAL(10,2) UNSIGNED NOT NULL DEFAULT 0,
    condition_status ENUM('excellent', 'good', 'fair', 'needs_repair') NOT NULL DEFAULT 'good',
    availability_status ENUM('available', 'rented', 'maintenance', 'inactive') NOT NULL DEFAULT 'available',
    location VARCHAR(255) NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (equipment_id),
    KEY idx_equipment_owner (owner_id),
    KEY idx_equipment_category (category_id),
    KEY idx_equipment_search (availability_status, category_id, daily_rate),
    CONSTRAINT fk_equipment_owner FOREIGN KEY (owner_id) REFERENCES users(user_id),
    CONSTRAINT fk_equipment_category FOREIGN KEY (category_id) REFERENCES categories(category_id),
    CONSTRAINT chk_equipment_daily_rate CHECK (daily_rate > 0),
    CONSTRAINT chk_equipment_security_deposit CHECK (security_deposit >= 0)
);

CREATE TABLE equipment_images (
    image_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    equipment_id BIGINT UNSIGNED NOT NULL,
    image_path VARCHAR(500) NOT NULL,
    is_primary BOOLEAN NOT NULL DEFAULT FALSE,
    uploaded_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (image_id),
    KEY idx_images_equipment (equipment_id),
    CONSTRAINT fk_images_equipment FOREIGN KEY (equipment_id) REFERENCES equipment(equipment_id) ON DELETE CASCADE
);

CREATE TABLE bookings (
    booking_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    equipment_id BIGINT UNSIGNED NOT NULL,
    renter_id BIGINT UNSIGNED NOT NULL,
    owner_id BIGINT UNSIGNED NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    daily_rate_snapshot DECIMAL(10,2) UNSIGNED NOT NULL,
    security_deposit_snapshot DECIMAL(10,2) UNSIGNED NOT NULL,
    total_amount DECIMAL(10,2) UNSIGNED NOT NULL,
    status ENUM('pending', 'approved', 'paid', 'rejected', 'cancelled', 'active', 'completed') NOT NULL DEFAULT 'pending',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (booking_id),
    KEY idx_bookings_equipment_dates (equipment_id, start_date, end_date),
    KEY idx_bookings_renter (renter_id),
    KEY idx_bookings_owner_status (owner_id, status),
    CONSTRAINT fk_bookings_equipment FOREIGN KEY (equipment_id) REFERENCES equipment(equipment_id),
    CONSTRAINT fk_bookings_renter FOREIGN KEY (renter_id) REFERENCES users(user_id),
    CONSTRAINT fk_bookings_owner FOREIGN KEY (owner_id) REFERENCES users(user_id),
    CONSTRAINT chk_booking_dates CHECK (end_date >= start_date),
    CONSTRAINT chk_booking_daily_rate CHECK (daily_rate_snapshot > 0),
    CONSTRAINT chk_booking_deposit CHECK (security_deposit_snapshot >= 0),
    CONSTRAINT chk_booking_total CHECK (total_amount >= 0)
);

CREATE TABLE payments (
    payment_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    booking_id BIGINT UNSIGNED NOT NULL,
    amount DECIMAL(10,2) UNSIGNED NOT NULL,
    payment_method ENUM('card', 'upi', 'cash', 'simulation') NOT NULL,
    payment_status ENUM('pending', 'completed', 'failed', 'refunded') NOT NULL DEFAULT 'pending',
    transaction_reference VARCHAR(100) NULL,
    paid_at DATETIME NULL,
    PRIMARY KEY (payment_id),
    UNIQUE KEY uq_payments_reference (transaction_reference),
    KEY idx_payments_booking_status (booking_id, payment_status),
    CONSTRAINT fk_payments_booking FOREIGN KEY (booking_id) REFERENCES bookings(booking_id),
    CONSTRAINT chk_payment_amount CHECK (amount > 0)
);

CREATE TABLE rental_history (
    rental_history_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    booking_id BIGINT UNSIGNED NOT NULL,
    renter_id BIGINT UNSIGNED NOT NULL,
    owner_id BIGINT UNSIGNED NOT NULL,
    equipment_id BIGINT UNSIGNED NOT NULL,
    rental_start DATE NOT NULL,
    rental_end DATE NOT NULL,
    final_amount DECIMAL(10,2) UNSIGNED NOT NULL,
    completed_at DATETIME NOT NULL,
    PRIMARY KEY (rental_history_id),
    UNIQUE KEY uq_rental_history_booking (booking_id),
    CONSTRAINT fk_history_booking FOREIGN KEY (booking_id) REFERENCES bookings(booking_id),
    CONSTRAINT fk_history_renter FOREIGN KEY (renter_id) REFERENCES users(user_id),
    CONSTRAINT fk_history_owner FOREIGN KEY (owner_id) REFERENCES users(user_id),
    CONSTRAINT fk_history_equipment FOREIGN KEY (equipment_id) REFERENCES equipment(equipment_id)
);

CREATE TABLE returns (
    return_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    booking_id BIGINT UNSIGNED NOT NULL,
    returned_at DATETIME NOT NULL,
    condition_status ENUM('excellent', 'good', 'fair', 'damaged') NOT NULL,
    damage_charges DECIMAL(10,2) UNSIGNED NOT NULL DEFAULT 0,
    late_charges DECIMAL(10,2) UNSIGNED NOT NULL DEFAULT 0,
    notes TEXT NULL,
    PRIMARY KEY (return_id),
    UNIQUE KEY uq_returns_booking (booking_id),
    CONSTRAINT fk_returns_booking FOREIGN KEY (booking_id) REFERENCES bookings(booking_id),
    CONSTRAINT chk_return_damage_charges CHECK (damage_charges >= 0),
    CONSTRAINT chk_return_late_charges CHECK (late_charges >= 0)
);

CREATE TABLE reviews (
    review_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    booking_id BIGINT UNSIGNED NOT NULL,
    renter_id BIGINT UNSIGNED NOT NULL,
    equipment_id BIGINT UNSIGNED NOT NULL,
    rating TINYINT UNSIGNED NOT NULL,
    comment TEXT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (review_id),
    UNIQUE KEY uq_reviews_booking (booking_id),
    KEY idx_reviews_equipment (equipment_id),
    CONSTRAINT fk_reviews_booking FOREIGN KEY (booking_id) REFERENCES bookings(booking_id),
    CONSTRAINT fk_reviews_renter FOREIGN KEY (renter_id) REFERENCES users(user_id),
    CONSTRAINT fk_reviews_equipment FOREIGN KEY (equipment_id) REFERENCES equipment(equipment_id),
    CONSTRAINT chk_review_rating CHECK (rating BETWEEN 1 AND 5)
);

CREATE TABLE complaints (
    complaint_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    booking_id BIGINT UNSIGNED NULL,
    reporter_id BIGINT UNSIGNED NOT NULL,
    subject VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    status ENUM('open', 'investigating', 'resolved', 'closed') NOT NULL DEFAULT 'open',
    resolution TEXT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (complaint_id),
    KEY idx_complaints_status (status),
    CONSTRAINT fk_complaints_booking FOREIGN KEY (booking_id) REFERENCES bookings(booking_id),
    CONSTRAINT fk_complaints_reporter FOREIGN KEY (reporter_id) REFERENCES users(user_id)
);

CREATE TABLE notifications (
    notification_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    user_id BIGINT UNSIGNED NOT NULL,
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    is_read BOOLEAN NOT NULL DEFAULT FALSE,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (notification_id),
    KEY idx_notifications_user_read (user_id, is_read),
    CONSTRAINT fk_notifications_user FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE equipment_maintenance (
    maintenance_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    equipment_id BIGINT UNSIGNED NOT NULL,
    maintenance_type VARCHAR(100) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NULL,
    cost DECIMAL(10,2) UNSIGNED NOT NULL DEFAULT 0,
    notes TEXT NULL,
    PRIMARY KEY (maintenance_id),
    KEY idx_maintenance_equipment_dates (equipment_id, start_date, end_date),
    CONSTRAINT fk_maintenance_equipment FOREIGN KEY (equipment_id) REFERENCES equipment(equipment_id),
    CONSTRAINT chk_maintenance_dates CHECK (end_date IS NULL OR end_date >= start_date),
    CONSTRAINT chk_maintenance_cost CHECK (cost >= 0)
);

CREATE TABLE audit_logs (
    audit_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    table_name VARCHAR(64) NOT NULL,
    record_id BIGINT UNSIGNED NULL,
    action VARCHAR(20) NOT NULL,
    old_value JSON NULL,
    new_value JSON NULL,
    performed_by BIGINT UNSIGNED NULL,
    performed_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (audit_id),
    KEY idx_audit_table_record (table_name, record_id),
    CONSTRAINT fk_audit_user FOREIGN KEY (performed_by) REFERENCES users(user_id)
);
