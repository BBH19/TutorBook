from celery import Celery
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.config import Config

broker_url = 'amqps://mwrfbrbs:SvxO97NcXBEdZJ6m_sJ6yejrZdSgJbOy@gerbil.rmq.cloudamqp.com/mwrfbrbs'
celery_app = Celery('tasks', broker=broker_url)


@celery_app.task
def send_email_async(student_email, student_name, tutor_name, subject, date, time_window):
    from app.routes.payment import send_confirmation_email
    send_confirmation_email(student_email, student_name, tutor_name, subject, date, time_window)


@celery_app.task
def send_rejection_email_async(student_email, student_name, tutor_name, subject):
    smtp_server = "smtp.gmail.com"
    smtp_port = 587
    sender_email = "bouchra.hanin1912@gmail.com"
    sender_password = "kntz ufql wdfi ljdy"

    msg = MIMEMultipart()
    msg['Subject'] = "Booking Request Update"
    msg['From'] = f"TutorBook Team <{sender_email}>"
    msg['To'] = student_email

    html_content = f"""
    <html>
        <body style="font-family: Arial, sans-serif; color: #1a1a2e;">
            <h2>Hello {student_name},</h2>
            <p>We are sorry to inform you that your booking for <b>{subject}</b> with <b>{tutor_name}</b> has been <b>REJECTED</b>.</p>
            <p>Please contact the admin for further details.</p>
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
        print(f"❌ SMTP error during rejection: {e}")