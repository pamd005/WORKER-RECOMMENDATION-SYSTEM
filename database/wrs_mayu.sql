CREATE DATABASE IF NOT EXISTS wrs_mayu CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE wrs_mayu;

CREATE TABLE IF NOT EXISTS tbl_category (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS tbl_locations (
    location_id INT AUTO_INCREMENT PRIMARY KEY,
    location_name VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS tbl_workers (
    worker_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    mobile VARCHAR(20) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    age INT DEFAULT NULL,
    gender VARCHAR(20) DEFAULT NULL,
    address VARCHAR(255) DEFAULT NULL,
    work_category_id INT DEFAULT NULL,
    location_id INT DEFAULT NULL,
    work_experience INT DEFAULT NULL,
    CONSTRAINT fk_worker_category FOREIGN KEY (work_category_id) REFERENCES tbl_category(category_id) ON DELETE SET NULL,
    CONSTRAINT fk_worker_location FOREIGN KEY (location_id) REFERENCES tbl_locations(location_id) ON DELETE SET NULL
);

INSERT INTO tbl_category (category_id, category_name) VALUES
(1, 'Electrician'),
(2, 'Plumber'),
(3, 'Carpenter'),
(4, 'Housekeeper'),
(5, 'Painter'),
(6, 'Mechanic')
ON DUPLICATE KEY UPDATE category_name = VALUES(category_name);

INSERT INTO tbl_locations (location_id, location_name) VALUES
(1, 'Kolhapur'),
(2, 'Pune'),
(3, 'Mumbai'),
(4, 'Sangli'),
(5, 'Satara')
ON DUPLICATE KEY UPDATE location_name = VALUES(location_name);

-- Demo password for all seeded workers: "password"
INSERT INTO tbl_workers (worker_id, name, mobile, password, age, gender, address, work_category_id, location_id, work_experience) VALUES
(1, 'Rajesh Patil', '9876543210', '$2y$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi', 32, 'Male', 'Rajarampuri 4th Lane, Kolhapur', 1, 1, 7),
(2, 'Suresh Kulkarni', '9876543211', '$2y$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi', 29, 'Male', 'Kothrud, Pune', 2, 2, 5),
(3, 'Anita Deshmukh', '9876543212', '$2y$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi', 35, 'Female', 'Dadar West, Mumbai', 4, 3, 8),
(4, 'Vikram Jadhav', '9876543213', '$2y$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi', 27, 'Male', 'Shahupuri, Kolhapur', 3, 1, 4)
ON DUPLICATE KEY UPDATE name = VALUES(name);
