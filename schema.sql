-- Create database
CREATE DATABASE IF NOT EXISTS taskmanager;
USE taskmanager;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    gender ENUM('male', 'female', 'other') DEFAULT 'other',
    avatar VARCHAR(255),
    points INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Tasks table
CREATE TABLE IF NOT EXISTS tasks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    urgency ENUM('low', 'medium', 'high', 'critical') DEFAULT 'low',
    importance ENUM('low', 'medium', 'high') DEFAULT 'low',
    completed BOOLEAN DEFAULT FALSE,
    points INT DEFAULT 0,
    reward VARCHAR(255),
    due_date DATE,
    completed_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Insert sample users (passwords are 'password123')
INSERT INTO users (name, email, username, password_hash, gender, avatar, points) VALUES
('Alex Chen', 'alex@example.com', 'alexchen', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj89OFmqi8LS', 'male', '/static/images/avatars/male.png', 150),
('Taylor Swift', 'taylor@example.com', 'taylorswift', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj89OFmqi8LS', 'female', '/static/images/avatars/female.png', 85);

-- Insert sample tasks
INSERT INTO tasks (user_id, title, description, urgency, importance, completed, points, reward, due_date) VALUES
(1, 'Complete project proposal', 'Finish the client project proposal document', 'high', 'high', 1, 40, 'Coffee treat', '2024-01-15'),
(1, 'Team meeting preparation', 'Prepare slides for weekly team meeting', 'medium', 'medium', 0, 20, 'Watch Netflix', '2024-01-20'),
(1, 'Fix critical bug in production', 'Urgent: Fix the authentication bug', 'critical', 'high', 0, 50, 'Pizza party', '2024-01-10'),
(2, 'Learn new framework', 'Study React.js fundamentals', 'low', 'high', 1, 20, 'Shopping spree', '2024-01-25'),
(2, 'Update portfolio', 'Add recent projects to portfolio website', 'medium', 'medium', 0, 20, 'Ice cream', '2024-01-30');