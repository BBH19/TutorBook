from flask import Blueprint, render_template, session, redirect, url_for

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/admin')
def get_admin_page():
    if session.get("user", {}).get("role") != "admin":
        return redirect(url_for('booking.get_bookings_page'))

    return render_template('admin.html')