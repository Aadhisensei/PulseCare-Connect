"""
Hospital Appointment System - Flask Web Application
DBMS Project by Adithyan B, Anjali, Kowsalya K

Main application file - app.py
"""

from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
from mysql.connector import Error
from datetime import datetime, date
import hashlib

app = Flask(__name__)
app.secret_key = 'doctorss'  # Change this to a random secret key

# Database Configuration
DB_CONFIG = {
    'host': 'localhost',
    'database': 'hospital_appointment_system',
    'user': 'root',
    'password': 'root' # Change to your MySQL password
}

def get_db_connection():
    """Create and return database connection"""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except Error as e:
        print(f"Error connecting to database: {e}")
        return None

def hash_password(password):
    """Hash password using SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()

# ============================================================
# HOME & AUTH ROUTES 
# ============================================================

@app.route('/')
def index():
    """Home page"""
    upcoming_appointments = []
    connection = get_db_connection()
    
    if connection:
        cursor = None
        try:
            cursor = connection.cursor(dictionary=True)
            query = """
            SELECT 
                DATE_FORMAT(a.appointment_date, '%b %e') AS display_date,
                DATE_FORMAT(a.appointment_date, '%Y-%m-%d') AS iso_date,
                TIME_FORMAT(t.start_time, '%h:%i %p') AS start_time,
                TIME_FORMAT(t.end_time, '%h:%i %p') AS end_time,
                CONCAT('Dr. ', d.first_name, ' ', d.last_name) AS doctor_name,
                s.specialization_name,
                ast.status_name
            FROM appointments a
            JOIN doctors d ON a.doctor_id = d.doctor_id
            JOIN specializations s ON d.specialization_id = s.specialization_id
            JOIN time_slots t ON a.time_slot_id = t.time_slot_id
            JOIN appointment_status ast ON a.status_id = ast.status_id
            WHERE a.appointment_date >= CURDATE()
              AND ast.status_name IN ('Scheduled', 'Checked-in')
            ORDER BY a.appointment_date ASC, t.start_time ASC
            LIMIT 3
            """
            cursor.execute(query)
            upcoming_appointments = cursor.fetchall()
        except Error as e:
            print(f"Error fetching upcoming appointments: {e}")
        finally:
            if cursor:
                cursor.close()
            connection.close()
    
    return render_template('index.html', upcoming_appointments=upcoming_appointments)

@app.route('/patient/register', methods=['GET', 'POST'])
def patient_register():
    """Patient registration page"""
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        email = request.form['email']
        phone = request.form['phone']
        dob = request.form['dob']
        gender = request.form['gender']
        address = request.form['address']
        password = hash_password(request.form['password'])
        
        connection = get_db_connection()
        if connection:
            try:
                cursor = connection.cursor()
                query = """
                INSERT INTO patients (first_name, last_name, email, phone, date_of_birth, 
                                    gender, address, password_hash)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """
                cursor.execute(query, (first_name, last_name, email, phone, dob, 
                                      gender, address, password))
                connection.commit()
                flash('Registration successful! Please login.', 'success')
                return redirect(url_for('patient_login'))
            except Error as e:
                flash(f'Registration failed: {e}', 'danger')
            finally:
                cursor.close()
                connection.close()
    
    return render_template('patient_register.html')

@app.route('/patient/login', methods=['GET', 'POST'])
def patient_login():
    """Patient login page"""
    if request.method == 'POST':
        email = request.form['email']
        password = hash_password(request.form['password'])
        
        connection = get_db_connection()
        if connection:
            try:
                cursor = connection.cursor(dictionary=True)
                query = "SELECT * FROM patients WHERE email = %s AND password_hash = %s"
                cursor.execute(query, (email, password))
                patient = cursor.fetchone()
                
                if patient:
                    session['user_type'] = 'patient'
                    session['user_id'] = patient['patient_id']
                    session['user_name'] = f"{patient['first_name']} {patient['last_name']}"
                    flash('Login successful!', 'success')
                    return redirect(url_for('patient_dashboard'))
                else:
                    flash('Invalid email or password', 'danger')
            finally:
                cursor.close()
                connection.close()
    
    return render_template('patient_login.html')

@app.route('/doctor/login', methods=['GET', 'POST'])
def doctor_login():
    """Doctor login page"""
    if request.method == 'POST':
        email = request.form['email']
        password = hash_password(request.form['password'])
        
        connection = get_db_connection()
        if connection:
            try:
                cursor = connection.cursor(dictionary=True)
                query = "SELECT * FROM doctors WHERE email = %s AND password_hash = %s"
                cursor.execute(query, (email, password))
                doctor = cursor.fetchone()
                
                if doctor:
                    session['user_type'] = 'doctor'
                    session['user_id'] = doctor['doctor_id']
                    session['user_name'] = f"Dr. {doctor['first_name']} {doctor['last_name']}"
                    flash('Login successful!', 'success')
                    return redirect(url_for('doctor_dashboard'))
                else:
                    flash('Invalid email or password', 'danger')
            finally:
                cursor.close()
                connection.close()
    
    return render_template('doctor_login.html')

@app.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('index'))

# ============================================================
# PATIENT ROUTES
# ============================================================

@app.route('/patient/dashboard')
def patient_dashboard():
    """Patient dashboard"""
    if 'user_type' not in session or session['user_type'] != 'patient':
        flash('Please login as patient', 'warning')
        return redirect(url_for('patient_login'))
    
    patient_id = session['user_id']
    connection = get_db_connection()
    
    appointments = []
    if connection:
        try:
            cursor = connection.cursor(dictionary=True)
            query = """
            SELECT 
                a.appointment_id,
                CONCAT(d.first_name, ' ', d.last_name) AS doctor_name,
                s.specialization_name,
                a.appointment_date,
                t.start_time,
                t.end_time,
                ast.status_name,
                a.symptoms,
                a.diagnosis,
                a.prescription
            FROM appointments a
            JOIN doctors d ON a.doctor_id = d.doctor_id
            JOIN specializations s ON d.specialization_id = s.specialization_id
            JOIN time_slots t ON a.time_slot_id = t.time_slot_id
            JOIN appointment_status ast ON a.status_id = ast.status_id
            WHERE a.patient_id = %s
            ORDER BY a.appointment_date DESC, t.start_time DESC
            """
            cursor.execute(query, (patient_id,))
            appointments = cursor.fetchall()
        finally:
            cursor.close()
            connection.close()
    
    return render_template('patient_dashboard.html', appointments=appointments)

@app.route('/patient/book-appointment', methods=['GET', 'POST'])
def book_appointment():
    """Book new appointment"""
    if 'user_type' not in session or session['user_type'] != 'patient':
        return redirect(url_for('patient_login'))
    
    connection = get_db_connection()
    
    # Get specializations and doctors
    specializations = []
    doctors = []
    time_slots = []
    
    if connection:
        try:
            cursor = connection.cursor(dictionary=True)
            
            # Get specializations
            cursor.execute("SELECT * FROM specializations ORDER BY specialization_name")
            specializations = cursor.fetchall()
            
            # Get doctors
            cursor.execute("""
                SELECT d.*, s.specialization_name 
                FROM doctors d 
                JOIN specializations s ON d.specialization_id = s.specialization_id
                ORDER BY d.first_name
            """)
            doctors = cursor.fetchall()
            
            # Get time slots
            cursor.execute("SELECT * FROM time_slots ORDER BY start_time")
            time_slots = cursor.fetchall()
            
            if request.method == 'POST':
                patient_id = session['user_id']
                doctor_id = request.form['doctor_id']
                appointment_date = request.form['appointment_date']
                time_slot_id = request.form['time_slot_id']
                symptoms = request.form['symptoms']
                
                # Check if slot is available
                cursor.execute("""
                    SELECT * FROM appointments 
                    WHERE doctor_id = %s AND appointment_date = %s AND time_slot_id = %s
                """, (doctor_id, appointment_date, time_slot_id))
                
                if cursor.fetchone():
                    flash('This time slot is already booked. Please choose another.', 'warning')
                else:
                    # Book appointment
                    insert_query = """
                    INSERT INTO appointments (patient_id, doctor_id, appointment_date, 
                                            time_slot_id, symptoms, status_id)
                    VALUES (%s, %s, %s, %s, %s, 1)
                    """
                    cursor.execute(insert_query, (patient_id, doctor_id, appointment_date, 
                                                 time_slot_id, symptoms))
                    connection.commit()
                    flash('Appointment booked successfully!', 'success')
                    return redirect(url_for('patient_dashboard'))
        finally:
            cursor.close()
            connection.close()
    
    return render_template('book_appointment.html', 
                         specializations=specializations,
                         doctors=doctors,
                         time_slots=time_slots,
                         today=date.today().isoformat())

@app.route('/patient/cancel-appointment/<int:appointment_id>')
def cancel_appointment(appointment_id):
    """Cancel an appointment"""
    if 'user_type' not in session or session['user_type'] != 'patient':
        return redirect(url_for('patient_login'))
    
    connection = get_db_connection()
    if connection:
        try:
            cursor = connection.cursor()
            # Update status to Cancelled (status_id = 3)
            query = "UPDATE appointments SET status_id = 3 WHERE appointment_id = %s"
            cursor.execute(query, (appointment_id,))
            connection.commit()
            flash('Appointment cancelled successfully', 'info')
        finally:
            cursor.close()
            connection.close()
    
    return redirect(url_for('patient_dashboard'))

# ============================================================
# DOCTOR ROUTES
# ============================================================

@app.route('/doctor/dashboard')
def doctor_dashboard():
    """Doctor dashboard"""
    if 'user_type' not in session or session['user_type'] != 'doctor':
        flash('Please login as doctor', 'warning')
        return redirect(url_for('doctor_login'))
    
    doctor_id = session['user_id']
    connection = get_db_connection()
    
    appointments = []
    if connection:
        try:
            cursor = connection.cursor(dictionary=True)
            query = """
            SELECT 
                a.appointment_id,
                CONCAT(p.first_name, ' ', p.last_name) AS patient_name,
                p.phone,
                p.date_of_birth,
                p.gender,
                a.appointment_date,
                t.start_time,
                t.end_time,
                ast.status_name,
                a.symptoms,
                a.diagnosis,
                a.prescription
            FROM appointments a
            JOIN patients p ON a.patient_id = p.patient_id
            JOIN time_slots t ON a.time_slot_id = t.time_slot_id
            JOIN appointment_status ast ON a.status_id = ast.status_id
            WHERE a.doctor_id = %s
            ORDER BY a.appointment_date DESC, t.start_time DESC
            """
            cursor.execute(query, (doctor_id,))
            appointments = cursor.fetchall()
        finally:
            cursor.close()
            connection.close()
    
    return render_template('doctor_dashboard.html', appointments=appointments)

@app.route('/doctor/update-appointment/<int:appointment_id>', methods=['GET', 'POST'])
def update_appointment(appointment_id):
    """Update appointment details"""
    if 'user_type' not in session or session['user_type'] != 'doctor':
        return redirect(url_for('doctor_login'))
    
    connection = get_db_connection()
    
    if request.method == 'POST':
        diagnosis = request.form['diagnosis']
        prescription = request.form['prescription']
        status_id = request.form['status_id']
        
        if connection:
            try:
                cursor = connection.cursor()
                query = """
                UPDATE appointments 
                SET diagnosis = %s, prescription = %s, status_id = %s
                WHERE appointment_id = %s
                """
                cursor.execute(query, (diagnosis, prescription, status_id, appointment_id))
                connection.commit()
                flash('Appointment updated successfully', 'success')
                return redirect(url_for('doctor_dashboard'))
            finally:
                cursor.close()
                connection.close()
    
    # Get appointment details
    appointment = None
    statuses = []
    if connection:
        try:
            cursor = connection.cursor(dictionary=True)
            cursor.execute("""
                SELECT a.*, CONCAT(p.first_name, ' ', p.last_name) AS patient_name
                FROM appointments a
                JOIN patients p ON a.patient_id = p.patient_id
                WHERE a.appointment_id = %s
            """, (appointment_id,))
            appointment = cursor.fetchone()
            
            cursor.execute("SELECT * FROM appointment_status")
            statuses = cursor.fetchall()
        finally:
            cursor.close()
            connection.close()
    
    return render_template('update_appointment.html', 
                         appointment=appointment, 
                         statuses=statuses)

# ============================================================
# RUN APPLICATION
# ============================================================

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)