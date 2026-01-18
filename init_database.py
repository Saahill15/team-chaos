#!/usr/bin/env python3
"""
Initialize MySQL Database for Team Chaos Attendance System
Creates database and all required tables
"""

import mysql.connector
from mysql.connector import Error

# MySQL Configuration
MYSQL_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'port': 3307  # XAMPP default port
}

def create_database():
    """Create the tess_db database if it doesn't exist"""
    try:
        # Connect without specifying database
        conn = mysql.connector.connect(
            host=MYSQL_CONFIG['host'],
            user=MYSQL_CONFIG['user'],
            password=MYSQL_CONFIG['password'],
            port=MYSQL_CONFIG['port']
        )
        
        cursor = conn.cursor()
        
        # Create database
        print("Creating database 'tess_db'...")
        cursor.execute("CREATE DATABASE IF NOT EXISTS tess_db")
        print("✅ Database 'tess_db' created/verified")
        
        cursor.close()
        conn.close()
        return True
        
    except Error as e:
        print(f"❌ Error creating database: {e}")
        return False

def create_tables():
    """Create all required tables"""
    try:
        # Connect to tess_db
        conn = mysql.connector.connect(
            host=MYSQL_CONFIG['host'],
            user=MYSQL_CONFIG['user'],
            password=MYSQL_CONFIG['password'],
            database='tess_db',
            port=MYSQL_CONFIG['port']
        )
        
        cursor = conn.cursor()
        
        print("\nCreating tables...")
        
        # Students table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                roll VARCHAR(50),
                class VARCHAR(50),
                section VARCHAR(50),
                reg_no VARCHAR(100),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_roll (roll),
                INDEX idx_reg_no (reg_no)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)
        print("✅ Table 'students' created")
        
        # Attendance table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                id INT AUTO_INCREMENT PRIMARY KEY,
                student_id INT NOT NULL,
                name VARCHAR(255) NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                status VARCHAR(20) DEFAULT 'present',
                verification_method VARCHAR(50),
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
                INDEX idx_student_id (student_id),
                INDEX idx_timestamp (timestamp)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)
        print("✅ Table 'attendance' created")
        
        # Fingerprints table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS fingerprints (
                id INT AUTO_INCREMENT PRIMARY KEY,
                student_id INT NOT NULL,
                template LONGBLOB,
                enrolled_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
                INDEX idx_student_id (student_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)
        print("✅ Table 'fingerprints' created")
        
        # Facial scans table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS facial_scans (
                id INT AUTO_INCREMENT PRIMARY KEY,
                student_id VARCHAR(50) NOT NULL,
                embedding LONGBLOB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_student_id (student_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)
        print("✅ Table 'facial_scans' created")
        
        # ID cards table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS id_cards (
                id INT AUTO_INCREMENT PRIMARY KEY,
                student_id INT NOT NULL,
                card_number VARCHAR(100) UNIQUE,
                issued_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status VARCHAR(20) DEFAULT 'active',
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
                INDEX idx_card_number (card_number)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)
        print("✅ Table 'id_cards' created")
        
        # Faculty table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS faculty (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                email VARCHAR(255) UNIQUE,
                department VARCHAR(100),
                password_hash VARCHAR(255),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_email (email)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)
        print("✅ Table 'faculty' created")
        
        # Courses table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS courses (
                id INT AUTO_INCREMENT PRIMARY KEY,
                course_code VARCHAR(50) UNIQUE,
                course_name VARCHAR(255) NOT NULL,
                faculty_id INT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (faculty_id) REFERENCES faculty(id) ON DELETE SET NULL,
                INDEX idx_course_code (course_code)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)
        print("✅ Table 'courses' created")
        
        # Anomaly logs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS anomaly_logs (
                id INT AUTO_INCREMENT PRIMARY KEY,
                student_id INT,
                anomaly_type VARCHAR(100),
                description TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                severity VARCHAR(20),
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE SET NULL,
                INDEX idx_timestamp (timestamp),
                INDEX idx_severity (severity)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)
        print("✅ Table 'anomaly_logs' created")
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print("\n✅ All tables created successfully!")
        return True
        
    except Error as e:
        print(f"❌ Error creating tables: {e}")
        return False

def verify_setup():
    """Verify database and tables are set up correctly"""
    try:
        conn = mysql.connector.connect(
            host=MYSQL_CONFIG['host'],
            user=MYSQL_CONFIG['user'],
            password=MYSQL_CONFIG['password'],
            database='tess_db',
            port=MYSQL_CONFIG['port']
        )
        
        cursor = conn.cursor()
        
        print("\n" + "="*60)
        print("DATABASE VERIFICATION")
        print("="*60)
        
        # Show all tables
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        
        print(f"\n📊 Total tables: {len(tables)}")
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
            count = cursor.fetchone()[0]
            print(f"   ✅ {table[0]} ({count} records)")
        
        cursor.close()
        conn.close()
        
        print("\n✅ Database verification complete!")
        return True
        
    except Error as e:
        print(f"❌ Error verifying database: {e}")
        return False

def main():
    """Main initialization function"""
    print("╔═══════════════════════════════════════════════════════════╗")
    print("║    TEAM CHAOS - DATABASE INITIALIZATION                   ║")
    print("║    MySQL Database Setup for Attendance System             ║")
    print("╚═══════════════════════════════════════════════════════════╝")
    
    print("\n⚠️  PREREQUISITES:")
    print("   1. XAMPP must be running")
    print("   2. MySQL must be started on port 3307")
    print("   3. User 'root' with no password (default XAMPP config)")
    
    input("\nPress Enter to continue...")
    
    print("\n" + "="*60)
    print("STEP 1: Creating Database")
    print("="*60)
    
    if not create_database():
        print("\n❌ Failed to create database. Please check:")
        print("   - Is XAMPP running?")
        print("   - Is MySQL started?")
        print("   - Check port 3307")
        return 1
    
    print("\n" + "="*60)
    print("STEP 2: Creating Tables")
    print("="*60)
    
    if not create_tables():
        print("\n❌ Failed to create tables")
        return 1
    
    print("\n" + "="*60)
    print("STEP 3: Verifying Setup")
    print("="*60)
    
    if not verify_setup():
        print("\n❌ Verification failed")
        return 1
    
    print("\n" + "="*60)
    print("✅ DATABASE INITIALIZATION COMPLETE!")
    print("="*60)
    print("\n🎉 Your database is ready to use!")
    print("\nNext steps:")
    print("   1. Run: python3 app.py")
    print("   2. Open: http://localhost:5001")
    print("   3. Start registering students!")
    
    return 0

if __name__ == '__main__':
    import sys
    sys.exit(main())
