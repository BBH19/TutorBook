import sqlite3
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from flask import Blueprint, request, jsonify, render_template, session, redirect, url_for
import stripe
from app.config import Config
from app.tasks import send_email_async

payment_bp = Blueprint('payment', __name__)
stripe.api_key = Config.STRIPE_SECRET_KEY

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB_PATH = os.path.join(BASE_DIR, 'database.db')
ADMIN_EMAIL = "bouchra.hanin1912@gmail.com"

# =========================================================
# EMAIL FUNCTIONS
# =========================================================
def send_confirmation_email(student_email, student_name, tutor_name, subject, date, time_window):
    smtp_server = "smtp.gmail.com"
    smtp_port = 587
    sender_email = ADMIN_EMAIL
    sender_password = "kntz ufql wdfi ljdy"

    msg = MIMEMultipart("alternative")
    msg['Subject'] = "Booking Approved & Confirmed!"
    msg['From'] = f"TutorBook Team <{sender_email}>"
    msg['To'] = student_email

    html_content = f"""
    <html>
        <body style="font-family: Arial, sans-serif; color: #1a1a2e;">
            <h2>Hello {student_name},</h2>
            <p>Your payment has been verified. Your session is now officially <b>APPROVED</b>.</p>
            <hr>
            <p><b>📚 Subject:</b> {subject}</p>
            <p><b>👤 Tutor:</b> {tutor_name}</p>
            <p><b>⏰ Schedule:</b> {date} at {time_window}</p>
        </body>
    </html>
    """
    msg.attach(MIMEText(html_content, "html", "utf-8"))

    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, student_email, msg.as_string())
        server.quit()
    except Exception as e:
        print(f"❌ SMTP error: {e}")

# =========================================================
# PAYMENT'S ROUTES
# =========================================================

@payment_bp.route('/payment/success', methods=['GET'])
def payment_success():
    booking_id = request.args.get('booking_id')
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("""
            SELECT b.student_name, b.date, b.time, t.name, t.subject, s.email
            FROM booking b
            JOIN tutor t ON b.tutor_id = t.id
            LEFT JOIN student s ON s.name = b.student_name
            WHERE b.id = ?
        """, (booking_id,))
        row = c.fetchone()

        if not row:
            conn.close()
            return redirect(url_for('booking.get_my_bookings_page'))

        student_name, date_slot, time_slot, tutor_name, subject, student_email = row
        target_mail = student_email or (session['user'].get('email') if session.get('user') else ADMIN_EMAIL)

        c.execute("UPDATE booking SET status = 'approved' WHERE id = ?", (booking_id,))
        conn.commit()
        conn.close()

        send_email_async.delay(target_mail, student_name, tutor_name, subject, date_slot, time_slot)
        return redirect(url_for('booking.get_my_bookings_page'))

    except Exception as e:
        print(f"❌ Error: {e}")
        return redirect(url_for('booking.get_my_bookings_page'))

@payment_bp.route('/payment', methods=['GET'])
def get_payment_page():
    booking_id = request.args.get('booking_id')
    amount = request.args.get('amount')
    return render_template('payment.html', booking_id=booking_id, amount=amount)

@payment_bp.route('/payment/create', methods=['POST'])
def create_payment():
    data = request.json
    booking_id = data.get('booking_id')
    amount = int(float(data.get('amount'))) * 100 

    try:
        session_stripe = stripe.checkout.Session.create(
            payment_method_types=['card', 'paypal'],
            line_items=[{
                'price_data': {
                    'currency': 'usd',
                    'unit_amount': amount,
                    'product_data': {'name': f'Booking #{booking_id}'},
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=url_for('payment.payment_success', booking_id=booking_id, _external=True),
            cancel_url=url_for('booking.get_my_bookings_page', _external=True),
        )
        return jsonify({'checkout_url': session_stripe.url})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@payment_bp.route('/payment/offline', methods=['POST'])
def offline_payment():
    data = request.json
    booking_id = data.get('booking_id')
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        SELECT b.student_name, t.name, t.subject, b.date, b.time, s.email
        FROM booking b
        JOIN tutor t ON b.tutor_id = t.id
        LEFT JOIN student s ON s.name = b.student_name
        WHERE b.id = ?
    """, (booking_id,))
    row = c.fetchone()
    conn.close()

    if not row:
        return jsonify({"error": "Réservation introuvable"}), 404

    student_name, tutor_name, subject, date, time, student_email = row

    # 1. Update statut
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE booking SET status = 'pending_offline' WHERE id = ?", (booking_id,))
    conn.commit()
    conn.close()

    try:
        # --- EMAIL POUR L'ADMIN ---
        admin_msg = MIMEMultipart()
        admin_msg['Subject'] = f"Vérification Offline - Booking #{booking_id}"
        admin_msg['From'] = ADMIN_EMAIL
        admin_msg['To'] = ADMIN_EMAIL
        admin_body = f"<h2>Hello Admin,</h2><p>Le client {student_name} a demandé un paiement offline pour le cours {subject}. Veuillez valider.</p>"
        admin_msg.attach(MIMEText(admin_body, "html", "utf-8"))

        # --- EMAIL FOR STUDENT ---
        student_msg = MIMEMultipart()
        student_msg['Subject'] = "Confirmation de votre demande de paiement"
        student_msg['From'] = ADMIN_EMAIL
        student_msg['To'] = student_email
        student_body = f"<h2>Hello {student_name},</h2><p>Votre demande de paiement offline pour le cours <b>{subject}</b> a bien été reçue. Nous attendons la validation de l'administrateur.</p>"
        student_msg.attach(MIMEText(student_body, "html", "utf-8"))
        
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(ADMIN_EMAIL, "kntz ufql wdfi ljdy") 
        
        # Separate email sent to prevent the student from receiving the email addressed to the Admin
        server.sendmail(ADMIN_EMAIL, ADMIN_EMAIL, admin_msg.as_string())
        server.sendmail(ADMIN_EMAIL, student_email, student_msg.as_string())
        
        server.quit()
        
        return jsonify({"message": "Request sent to administrator successfully."}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500