import sqlite3
import os
from flask import Blueprint, redirect, url_for, session, request, render_template, flash
from authlib.integrations.flask_client import OAuth

auth_bp = Blueprint('auth', __name__)
oauth = OAuth()

ADMIN_EMAIL = 'bouchra.hanin1912@gmail.com'


BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB_PATH = os.path.join(BASE_DIR, 'database.db')

def init_oauth(app):
    oauth.init_app(app)
    oauth.register(
        name='google',
        client_id=app.config['GOOGLE_CLIENT_ID'],
        client_secret=app.config['GOOGLE_CLIENT_SECRET'],
        server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
        client_kwargs={'scope': 'openid email profile'}
    )

# ==========================================
# HTML DISPLAY ROUTES
# ==========================================

@auth_bp.route('/login', methods=['GET'])
def show_login():
    return render_template('login.html', is_register=False)

@auth_bp.route('/register', methods=['GET'])
def show_register():
    return render_template('login.html', is_register=True)

# ==========================================
# GOOGLE OAuth Authentication Flow
# ==========================================

@auth_bp.route('/auth/login')
def login():
    action = request.args.get('action', 'login')
    session['auth_action'] = action
    redirect_uri = url_for('auth.callback', _external=True)
    return oauth.google.authorize_redirect(redirect_uri)

@auth_bp.route('/auth/callback')
def callback():
    try:
        token = oauth.google.authorize_access_token()
        google_user = token['userinfo']
        user_email = google_user['email']
        
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        # Ensure the table exists
        c.execute("""
            CREATE TABLE IF NOT EXISTS student (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL
            )
        """)
        
        c.execute("SELECT id, name, email FROM student WHERE email = ?", (user_email,))
        existing_user = c.fetchone()
        
        original_action = session.pop('auth_action', 'login')

        # Redirection logic based on action
        if original_action == 'register' and existing_user:
            conn.close()
            flash("Account already exists. Please login.", "info")
            return redirect(url_for('auth.show_login'))

        if original_action == 'login' and not existing_user and user_email != ADMIN_EMAIL:
            conn.close()
            flash("No account found. Please register first!", "error")
            return redirect(url_for('auth.show_register'))

        user_id = None
        if original_action == 'register' and not existing_user:
            c.execute("INSERT INTO student (name, email) VALUES (?, ?)", (google_user['name'], user_email))
            conn.commit()
            user_id = c.lastrowid
        elif existing_user:
            user_id = existing_user[0]
            
        conn.close()

        # Role allocation
        user_role = 'admin' if user_email == ADMIN_EMAIL else 'student'
            
        session['user'] = {
            'id': user_id,
            'name': google_user['name'],
            'email': user_email,
            'role': user_role
        }
        
        return redirect(url_for('booking.admin_dashboard')) if user_role == 'admin' else redirect(url_for('tutor.get_tutors_page'))

    except Exception as e:
        print(f"OAuth Error: {e}")
        return redirect(url_for('auth.show_login'))

@auth_bp.route('/auth/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('main.home'))