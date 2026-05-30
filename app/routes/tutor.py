import sqlite3
from flask import Blueprint, request, jsonify, render_template

tutor_bp = Blueprint('tutor', __name__)

# ==========================================
# 1. ROUTE INTERFACE GRAPHIQUE 
# ==========================================

@tutor_bp.route('/tutors', methods=['GET'])
def get_tutors_page():
    # On renvoie le template HTML
    return render_template('tutors.html')


# ==========================================
# 2. ROUTES API 
# ==========================================

# READ 
@tutor_bp.route('/api/tutors', methods=['GET'])
def get_tutors_data():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("SELECT * FROM tutor")
    tutors = c.fetchall()

    conn.close()
    return jsonify(tutors)

# CREATE TUTOR
@tutor_bp.route('/api/tutors', methods=['POST'])
def create_tutor():
    data = request.json
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("INSERT INTO tutor (name, subject, price) VALUES (?, ?, ?)",
              (data['name'], data['subject'], data['price']))

    conn.commit()
    conn.close()
    return {"message": "Tutor created"}

# UPDATE TUTOR
@tutor_bp.route('/api/tutors/<int:id>', methods=['PUT'])
def update_tutor(id):
    data = request.json
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("UPDATE tutor SET name=?, subject=?, price=? WHERE id=?",
              (data['name'], data['subject'], data['price'], id))

    conn.commit()
    conn.close()
    return {"message": "Tutor updated"}

# DELETE TUTOR
@tutor_bp.route('/api/tutors/<int:id>', methods=['DELETE'])
def delete_tutor(id):
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("DELETE FROM tutor WHERE id=?", (id,))

    conn.commit()
    conn.close()
    return {"message": "Tutor deleted"}