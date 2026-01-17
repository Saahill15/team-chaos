"""
MySQL Database Configuration and Helper Functions
Replaces SQLite with MySQL (tess_db)
"""

import mysql.connector
from mysql.connector import Error
import os

# MySQL Connection Configuration (Default settings)
MYSQL_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # Default: no password
    'database': 'tess_db',
    'port': 3307,  # XAMPP MySQL port
    'autocommit': True
}

def get_mysql_connection():
    """Create and return a MySQL connection"""
    try:
        conn = mysql.connector.connect(**MYSQL_CONFIG)
        return conn
    except Error as e:
        print(f"❌ MySQL Connection Error: {e}")
        raise

def execute_query(query, params=None, fetch=False):
    """Execute a query and optionally fetch results"""
    try:
        conn = get_mysql_connection()
        cursor = conn.cursor(dictionary=True)
        
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        
        if fetch:
            result = cursor.fetchall()
            cursor.close()
            conn.close()
            return result
        else:
            conn.commit()
            cursor.close()
            conn.close()
            return None
    except Error as e:
        print(f"❌ Query Execution Error: {e}")
        raise

def init_mysql_db():
    """Initialize MySQL database with required tables"""
    try:
        conn = get_mysql_connection()
        cursor = conn.cursor()
        
        # Create students table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                roll VARCHAR(50),
                class VARCHAR(50),
                section VARCHAR(50),
                reg_no VARCHAR(100),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create attendance table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                id INT AUTO_INCREMENT PRIMARY KEY,
                student_id INT NOT NULL,
                name VARCHAR(255) NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students(id)
            )
        """)
        
        # Create fingerprints table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS fingerprints (
                id INT AUTO_INCREMENT PRIMARY KEY,
                student_id INT NOT NULL,
                template LONGBLOB,
                enrolled_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students(id)
            )
        """)
        
        # Create facial_scans table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS facial_scans (
                id INT AUTO_INCREMENT PRIMARY KEY,
                student_id VARCHAR(50) NOT NULL,
                embedding LONGBLOB,
                confidence FLOAT,
                scan_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                scan_date DATE,
                ip_address VARCHAR(45),
                device_info VARCHAR(255),
                INDEX idx_student_date (student_id, scan_date)
            )
        """)
        
        conn.commit()
        cursor.close()
        conn.close()
        print("✅ MySQL Database Tables Initialized")
        return True
    except Error as e:
        print(f"❌ Database Initialization Error: {e}")
        return False
