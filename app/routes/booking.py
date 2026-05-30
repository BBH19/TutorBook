import sqlite3
import os
from flask import Blueprint, request, jsonify, render_template, session, redirect, url_for
from app.tasks import send_email_async, send_rejection_email_async

booking_bp = Blueprint('booking', __name__)

# SECURE DATABASE CONFIGURATION
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB_PATH = os.path.join(BASE_DIR, 'database.db')
ADMIN_EMAIL = "bouchra.hanin1912@gmail.com"

# ==========================================
# 1. STUDENT PAGES
# ==========================================

@booking_bp.route('/bookings-dashboard', methods=['GET'])
def get_bookings_page():
    return render_template('booking.html')

@booking_bp.route('/my-bookings', methods=['GET'])
def get_my_bookings_page():
    if not session.get('user'):
        return redirect(url_for('auth.show_login'))
    return render_template('my_bookings.html')


# ==========================================
# 2. ADMIN DASHBOARD PAGE
# ==========================================

@booking_bp.route('/admin/dashboard', methods=['GET'])
def admin_dashboard():
    user = session.get('user')
    if not user or user.get('role') != 'admin':
        return redirect(url_for('auth.show_login'))
    return render_template('dashboard.html')


# ==========================================
# 3. CREATE BOOKING API 
# ==========================================

@booking_bp.route('/book', methods=['POST'])
def create_booking():
    data = request.json
    student_name = data['student_name']
    tutor_id = data['tutor_id']
    date = data['date']
    time = data['time']

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    #1. Verification: Does the tutor exist?
    c.execute("SELECT * FROM tutor WHERE id=?", (tutor_id,))
    if not c.fetchone():
        conn.close()
        return jsonify({"error": "Tutor not found"}), 404

    #2. Verification: Is the tutor already booked for this time slot?
    c.execute("SELECT * FROM booking WHERE tutor_id=? AND date=? AND time=? AND status != 'rejected'", 
              (tutor_id, date, time))
    if c.fetchone():
        conn.close()
        return jsonify({"error": "Tutor is already booked at this time"}), 400

    #3. NEW: Verification: Does the student already have a reservation for this time slot?
    c.execute("SELECT * FROM booking WHERE student_name=? AND date=? AND time=? AND status != 'rejected'", 
              (student_name, date, time))
    if c.fetchone():
        conn.close()
        return jsonify({"error": "You already have another session booked at this time"}), 400

    #4. Inserting the reservation
    c.execute("""
        INSERT INTO booking (student_name, tutor_id, date, time, status)
        VALUES (?, ?, ?, ?, ?)
    """, (student_name, tutor_id, date, time, "pending"))

    conn.commit()
    conn.close()

   # Sending the asynchronous notification
    send_email_async.delay("admin@tutorbook.com", student_name, "Tutor #" + str(tutor_id), 
                           "New booking request pending", date, time)

    return jsonify({"message": "Booking created successfully!"}), 201


# ==========================================
# 4. STREAM APIs (Admin & Student)
# ==========================================

@booking_bp.route('/api/bookings', methods=['GET'])
def get_all_bookings():
    if not session.get('user') or session['user'].get('role') != 'admin':
        return jsonify({"error": "Unauthorized"}), 401
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        SELECT b.id, b.student_name, t.name, b.date, b.time, b.status, t.price
        FROM booking b
        LEFT JOIN tutor t ON b.tutor_id = t.id
    """)
    bookings = c.fetchall()
    conn.close()
    return jsonify(bookings)

@booking_bp.route('/api/my-bookings', methods=['GET'])
def get_my_bookings_api():
    if not session.get('user'):
        return jsonify({"error": "Unauthorized"}), 401
        
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        SELECT b.id, b.student_name, t.name, b.date, b.time, b.status, t.price
        FROM booking b
        LEFT JOIN tutor t ON b.tutor_id = t.id
        WHERE b.student_name = ?
    """, (session['user']['name'],))
    
    my_bookings = c.fetchall()
    conn.close()
    return jsonify(my_bookings)


# ==========================================
# 5. ADMIN STATUS UPDATE API (Approve/Reject)
# ==========================================

@booking_bp.route('/api/bookings/update-status', methods=['POST'])
def update_booking_status():
    data = request.json
    booking_id = data.get('booking_id')
    new_status = data.get('status')

    if not session.get('user') or session['user'].get('role') != 'admin':
        return jsonify({"error": "Unauthorized"}), 401

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    c.execute("""
        SELECT b.student_name, t.name, t.subject, b.date, b.time, s.email 
        FROM booking b
        LEFT JOIN tutor t ON b.tutor_id = t.id
        LEFT JOIN student s ON s.name = b.student_name
        WHERE b.id = ? AND (s.email != ? OR s.email IS NULL)
        LIMIT 1
    """, (booking_id, ADMIN_EMAIL))
    row = c.fetchone()

    if row:
        student_name, tutor_name, subject, date, time, student_email = row
        
        c.execute("UPDATE booking SET status = ? WHERE id = ?", (new_status, booking_id))
        conn.commit()
        conn.close()

        if new_status == 'approved':
            send_email_async.delay(student_email, student_name, tutor_name, subject, date, time)
        elif new_status == 'rejected':
            send_rejection_email_async.delay(student_email, student_name, tutor_name, subject)

        return jsonify({"message": f"Status updated successfully to {new_status}"})
    
    conn.close()
    return jsonify({"error": "Booking not found or student email mismatch"}), 404