CREATE DATABASE IF NOT EXISTS adb_toolkit CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE adb_toolkit;

CREATE TABLE IF NOT EXISTS app_action_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    action_type VARCHAR(50),
    total_count INT,
    success_count INT,
    fail_count INT,
    target_apps TEXT,
    failed_apps TEXT,
    action_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    device_model VARCHAR(150) DEFAULT '未知设备',
    action_status INT DEFAULT 0,
    machine_id VARCHAR(128) DEFAULT ''
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
