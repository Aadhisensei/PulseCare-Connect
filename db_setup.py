"""
Hospital Appointment System - Database Setup Script
DBMS Project by Adithyan B, Anjali, Kowsalya K
Python MySQL Connector Implementation
"""

import mysql.connector
from mysql.connector import Error

def create_database_connection():
    """Create connection to MySQL server"""
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',  # Change to your MySQL username
            password='root'  # Change to your MySQL password
        )
        if connection.is_connected():
            print("✓ Successfully connected to MySQL Server")
            return connection
    except Error as e:
        print(f"✗ Error connecting to MySQL: {e}")
        return None

def create_database(connection):
    """Create the hospital_appointment_system database"""
    try:
        cursor = connection.cursor()
        cursor.execute("CREATE DATABASE IF NOT EXISTS hospital_appointment_system")
        cursor.execute("USE hospital_appointment_system")
        print("✓ Database 'hospital_appointment_system' created/selected")
        cursor.close()
    except Error as e:
        print(f"✗ Error creating database: {e}")

def create_tables(connection):
    """Create all tables for the hospital appointment system"""
    
    cursor = connection.cursor()
    
    # Table 1: SPECIALIZATIONS
    table_specializations = """
    CREATE TABLE IF NOT EXISTS specializations (
        specialization_id INT PRIMARY KEY AUTO_INCREMENT,
        specialization_name VARCHAR(100) NOT NULL UNIQUE,
        description TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        INDEX idx_spec_name (specialization_name)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """
    
    # Table 2: PATIENTS
    table_patients = """
    CREATE TABLE IF NOT EXISTS patients (
        patient_id INT PRIMARY KEY AUTO_INCREMENT,
        first_name VARCHAR(50) NOT NULL,
        last_name VARCHAR(50) NOT NULL,
        email VARCHAR(100) NOT NULL UNIQUE,
        phone VARCHAR(15) NOT NULL,
        date_of_birth DATE NOT NULL,
        gender ENUM('Male', 'Female', 'Other') NOT NULL,
        address TEXT,
        password_hash VARCHAR(255) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
        INDEX idx_patient_email (email),
        INDEX idx_patient_phone (phone),
        INDEX idx_patient_name (last_name, first_name)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """
    
    # Table 3: DOCTORS
    table_doctors = """
    CREATE TABLE IF NOT EXISTS doctors (
        doctor_id INT PRIMARY KEY AUTO_INCREMENT,
        first_name VARCHAR(50) NOT NULL,
        last_name VARCHAR(50) NOT NULL,
        email VARCHAR(100) NOT NULL UNIQUE,
        phone VARCHAR(15) NOT NULL,
        specialization_id INT NOT NULL,
        license_number VARCHAR(50) NOT NULL UNIQUE,
        years_of_experience INT DEFAULT 0,
        qualifications TEXT,
        consultation_fee DECIMAL(10, 2) DEFAULT 0.00,
        password_hash VARCHAR(255) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
        FOREIGN KEY (specialization_id) REFERENCES specializations(specialization_id) 
            ON DELETE RESTRICT ON UPDATE CASCADE,
        INDEX idx_doctor_email (email),
        INDEX idx_doctor_spec (specialization_id),
        INDEX idx_doctor_name (last_name, first_name)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """
    
    # Table 4: TIME_SLOTS
    table_time_slots = """
    CREATE TABLE IF NOT EXISTS time_slots (
        time_slot_id INT PRIMARY KEY AUTO_INCREMENT,
        start_time TIME NOT NULL,
        end_time TIME NOT NULL,
        duration_minutes INT NOT NULL DEFAULT 30,
        UNIQUE KEY unique_time_slot (start_time, end_time),
        CHECK (end_time > start_time),
        CHECK (duration_minutes > 0)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """
    
    # Table 5: APPOINTMENT_STATUS
    table_appointment_status = """
    CREATE TABLE IF NOT EXISTS appointment_status (
        status_id INT PRIMARY KEY AUTO_INCREMENT,
        status_name VARCHAR(50) NOT NULL UNIQUE,
        description TEXT,
        INDEX idx_status_name (status_name)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """
    
    # Table 6: APPOINTMENTS
    table_appointments = """
    CREATE TABLE IF NOT EXISTS appointments (
        appointment_id INT PRIMARY KEY AUTO_INCREMENT,
        patient_id INT NOT NULL,
        doctor_id INT NOT NULL,
        time_slot_id INT NOT NULL,
        appointment_date DATE NOT NULL,
        status_id INT NOT NULL DEFAULT 1,
        symptoms TEXT,
        diagnosis TEXT,
        prescription TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
        FOREIGN KEY (patient_id) REFERENCES patients(patient_id) 
            ON DELETE CASCADE ON UPDATE CASCADE,
        FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id) 
            ON DELETE CASCADE ON UPDATE CASCADE,
        FOREIGN KEY (time_slot_id) REFERENCES time_slots(time_slot_id) 
            ON DELETE RESTRICT ON UPDATE CASCADE,
        FOREIGN KEY (status_id) REFERENCES appointment_status(status_id) 
            ON DELETE RESTRICT ON UPDATE CASCADE,
        UNIQUE KEY unique_doctor_slot (doctor_id, appointment_date, time_slot_id),
        INDEX idx_appointment_patient (patient_id),
        INDEX idx_appointment_doctor (doctor_id),
        INDEX idx_appointment_date (appointment_date),
        INDEX idx_appointment_status (status_id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """
    
    # Table 7: DOCTOR_AVAILABILITY
    table_doctor_availability = """
    CREATE TABLE IF NOT EXISTS doctor_availability (
        availability_id INT PRIMARY KEY AUTO_INCREMENT,
        doctor_id INT NOT NULL,
        day_of_week ENUM('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday') NOT NULL,
        time_slot_id INT NOT NULL,
        is_available BOOLEAN DEFAULT TRUE,
        effective_from DATE NOT NULL,
        effective_until DATE,
        FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id) 
            ON DELETE CASCADE ON UPDATE CASCADE,
        FOREIGN KEY (time_slot_id) REFERENCES time_slots(time_slot_id) 
            ON DELETE RESTRICT ON UPDATE CASCADE,
        UNIQUE KEY unique_doctor_schedule (doctor_id, day_of_week, time_slot_id, effective_from),
        INDEX idx_availability_doctor (doctor_id),
        INDEX idx_availability_day (day_of_week),
        CHECK (effective_until IS NULL OR effective_until >= effective_from)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """
    
    tables = {
        'specializations': table_specializations,
        'patients': table_patients,
        'doctors': table_doctors,
        'time_slots': table_time_slots,
        'appointment_status': table_appointment_status,
        'appointments': table_appointments,
        'doctor_availability': table_doctor_availability
    }
    
    try:
        for table_name, table_query in tables.items():
            cursor.execute(table_query)
            print(f"✓ Table '{table_name}' created successfully")
        connection.commit()
    except Error as e:
        print(f"✗ Error creating tables: {e}")
    finally:
        cursor.close()

def insert_initial_data(connection):
    """Insert initial data into lookup tables"""
    
    cursor = connection.cursor()
    
    # Insert Specializations
    specializations = [
        ('General Medicine', 'Primary care and general health issues'),
        ('Cardiology', 'Heart and cardiovascular system'),
        ('Orthopedics', 'Bones, joints, and muscles'),
        ('Pediatrics', 'Medical care for children'),
        ('Dermatology', 'Skin, hair, and nail conditions'),
        ('Neurology', 'Brain and nervous system'),
        ('Gynecology', 'Women health and reproductive system'),
        ('ENT', 'Ear, Nose, and Throat specialist')
    ]
    
    specializations_query = """
    INSERT INTO specializations (specialization_name, description) 
    VALUES (%s, %s)
    ON DUPLICATE KEY UPDATE specialization_name=specialization_name
    """
    
    # Insert Appointment Status
    statuses = [
        ('Scheduled', 'Appointment is confirmed and scheduled'),
        ('Completed', 'Appointment was completed successfully'),
        ('Cancelled', 'Appointment was cancelled'),
        ('No Show', 'Patient did not show up'),
        ('Rescheduled', 'Appointment was rescheduled to another time')
    ]
    
    status_query = """
    INSERT INTO appointment_status (status_name, description) 
    VALUES (%s, %s)
    ON DUPLICATE KEY UPDATE status_name=status_name
    """
    
    # Insert Time Slots (30-minute intervals from 9 AM to 5 PM)
    time_slots = [
        ('09:00:00', '09:30:00', 30),
        ('09:30:00', '10:00:00', 30),
        ('10:00:00', '10:30:00', 30),
        ('10:30:00', '11:00:00', 30),
        ('11:00:00', '11:30:00', 30),
        ('11:30:00', '12:00:00', 30),
        ('12:00:00', '12:30:00', 30),
        ('12:30:00', '13:00:00', 30),
        ('14:00:00', '14:30:00', 30),
        ('14:30:00', '15:00:00', 30),
        ('15:00:00', '15:30:00', 30),
        ('15:30:00', '16:00:00', 30),
        ('16:00:00', '16:30:00', 30),
        ('16:30:00', '17:00:00', 30)
    ]
    
    time_slots_query = """
    INSERT INTO time_slots (start_time, end_time, duration_minutes) 
    VALUES (%s, %s, %s)
    ON DUPLICATE KEY UPDATE start_time=start_time
    """
    
    try:
        # Insert specializations
        cursor.executemany(specializations_query, specializations)
        print(f"✓ Inserted {cursor.rowcount} specializations")
        
        # Insert statuses
        cursor.executemany(status_query, statuses)
        print(f"✓ Inserted {cursor.rowcount} appointment statuses")
        
        # Insert time slots
        cursor.executemany(time_slots_query, time_slots)
        print(f"✓ Inserted {cursor.rowcount} time slots")
        
        connection.commit()
        print("✓ Initial data inserted successfully")
    except Error as e:
        print(f"✗ Error inserting initial data: {e}")
        connection.rollback()
    finally:
        cursor.close()

def create_views(connection):
    """Create useful views for common queries"""
    
    cursor = connection.cursor()
    
    # View 1: Doctor Details with Specialization
    view_doctor_details = """
    CREATE OR REPLACE VIEW vw_doctor_details AS
    SELECT 
        d.doctor_id,
        CONCAT(d.first_name, ' ', d.last_name) AS doctor_name,
        d.email,
        d.phone,
        s.specialization_name,
        d.years_of_experience,
        d.consultation_fee
    FROM doctors d
    JOIN specializations s ON d.specialization_id = s.specialization_id
    """
    
    # View 2: Upcoming Appointments
    view_upcoming_appointments = """
    CREATE OR REPLACE VIEW vw_upcoming_appointments AS
    SELECT 
        a.appointment_id,
        CONCAT(p.first_name, ' ', p.last_name) AS patient_name,
        CONCAT(d.first_name, ' ', d.last_name) AS doctor_name,
        s.specialization_name,
        a.appointment_date,
        t.start_time,
        t.end_time,
        ast.status_name
    FROM appointments a
    JOIN patients p ON a.patient_id = p.patient_id
    JOIN doctors d ON a.doctor_id = d.doctor_id
    JOIN specializations s ON d.specialization_id = s.specialization_id
    JOIN time_slots t ON a.time_slot_id = t.time_slot_id
    JOIN appointment_status ast ON a.status_id = ast.status_id
    WHERE a.appointment_date >= CURDATE()
    ORDER BY a.appointment_date, t.start_time
    """
    
    try:
        cursor.execute(view_doctor_details)
        print("✓ View 'vw_doctor_details' created successfully")
        
        cursor.execute(view_upcoming_appointments)
        print("✓ View 'vw_upcoming_appointments' created successfully")
        
        connection.commit()
    except Error as e:
        print(f"✗ Error creating views: {e}")
    finally:
        cursor.close()

def verify_database_setup(connection):
    """Verify that all tables and data were created successfully"""
    
    cursor = connection.cursor()
    
    print("\n" + "="*50)
    print("DATABASE VERIFICATION")
    print("="*50)
    
    # Check tables
    cursor.execute("SHOW TABLES")
    tables = cursor.fetchall()
    print(f"\n✓ Total tables created: {len(tables)}")
    for table in tables:
        print(f"  - {table[0]}")
    
    # Check specializations count
    cursor.execute("SELECT COUNT(*) FROM specializations")
    spec_count = cursor.fetchone()[0]
    print(f"\n✓ Specializations: {spec_count} records")
    
    # Check appointment statuses count
    cursor.execute("SELECT COUNT(*) FROM appointment_status")
    status_count = cursor.fetchone()[0]
    print(f"✓ Appointment Statuses: {status_count} records")
    
    # Check time slots count
    cursor.execute("SELECT COUNT(*) FROM time_slots")
    slots_count = cursor.fetchone()[0]
    print(f"✓ Time Slots: {slots_count} records")
    
    print("\n" + "="*50)
    print("DATABASE SETUP COMPLETED SUCCESSFULLY!")
    print("="*50)
    
    cursor.close()

def main():
    """Main function to set up the entire database"""
    
    print("\n" + "="*50)
    print("HOSPITAL APPOINTMENT SYSTEM - DATABASE SETUP")
    print("="*50 + "\n")
    
    # Step 1: Connect to MySQL
    connection = create_database_connection()
    if connection is None:
        return
    
    try:
        # Step 2: Create database
        create_database(connection)
        
        # Step 3: Create tables
        print("\nCreating tables...")
        create_tables(connection)
        
        # Step 4: Insert initial data
        print("\nInserting initial data...")
        insert_initial_data(connection)
        
        # Step 5: Create views
        print("\nCreating views...")
        create_views(connection)
        
        # Step 6: Verify setup
        verify_database_setup(connection)
        
    except Error as e:
        print(f"\n✗ An error occurred: {e}")
    finally:
        if connection.is_connected():
            connection.close()
            print("\n✓ MySQL connection closed")

if __name__ == "__main__":
    main()