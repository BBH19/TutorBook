import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from flask import Blueprint, request, jsonify
from flask import render_template, request, jsonify

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def home():
    return render_template('index.html')

@main_bp.route('/api/contact', methods=['POST'])
def handle_contact():
    data = request.get_json()
    
    name = data.get('name', '').strip()
    email = data.get('email', '').strip()
    message = data.get('message', '').strip()
    
    if not name or not email or not message:
        return jsonify({"error": "All fields are required."}), 400

    
    sender_email = "bouchra.hanin1912@gmail.com" 
    receiver_email = "bouchra.hanin1912@gmail.com"  
    
    app_password = "kntz ufql wdfi ljdy" 

  
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = receiver_email
    msg['Subject'] = f"[TutorBook] New Contact Form Message from {name}"

    body = f"You received a new message from your TutorBook contact form:\n\n" \
           f"👤 Name: {name}\n" \
           f"📧 Email: {email}\n" \
           f"💬 Message:\n{message}"
    
    msg.attach(MIMEText(body, 'plain', 'utf-8'))

    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.login(sender_email, app_password)
        server.sendmail(sender_email, receiver_email, msg.as_string())
        server.quit()
        
        return jsonify({"message": "Your message has been successfully dispatched to our team inbox!"}), 200

    except Exception as e:
        print(f"❌ SMTP Error: {e}")
        return jsonify({"error": "The email server pipeline encountered an issue. Please try again later."}), 500