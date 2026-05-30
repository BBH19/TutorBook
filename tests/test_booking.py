# import pytest
# import json
# import sqlite3

# # Cette fixture prépare une base de données temporaire pour le test
# @pytest.fixture
# def db_setup():
#     # Remplacez DB_PATH par le chemin vers votre base de test ou un fichier temporaire
#     conn = sqlite3.connect('database.db') 
#     c = conn.cursor()
#     # On ajoute un tuteur avec l'ID 1 pour que le test fonctionne
#     c.execute("INSERT OR IGNORE INTO tutor (id, name, subject, price) VALUES (1, 'Test Tutor', 'Maths', 50)")
#     conn.commit()
#     conn.close()
#     yield # Le test s'exécute ici
#     # Optionnel: supprimer le tuteur après le test si besoin

# def test_create_booking_success(client, db_setup):
#     payload = {
#         "student_name": "John Doe",
#         "tutor_id": 1,
#         "date": "2026-06-15",
#         "time": "14:00"
#     }
    
#     response = client.post('/book', json=payload, content_type='application/json')
    
#     # Maintenant, cela devrait renvoyer 201
#     assert response.status_code == 201
    
#     data = json.loads(response.data)
#     assert data['message'] == "Booking created successfully!"
    
# def test_create_booking_tutor_not_found(client):
#     payload = {"student_name": "John", "tutor_id": 999, "date": "2026-06-15", "time": "14:00"}
#     response = client.post('/book', json=payload)
#     assert response.status_code == 404
    
    
# def test_create_booking_conflict(client, db_setup):
#     # Créer une réservation
#     payload = {"student_name": "John", "tutor_id": 1, "date": "2026-06-15", "time": "14:00"}
#     client.post('/book', json=payload)
#     # Tenter la même réservation
#     response = client.post('/book', json=payload)
#     assert response.status_code == 400
    
# def test_get_all_bookings_unauthorized(client):
#     # Sans session admin, cette route doit renvoyer 401
#     response = client.get('/api/bookings')
#     assert response.status_code == 401
    
# def test_update_status_not_found(client):
#     # On simule une session admin (ajustez selon votre gestion de session)
#     with client.session_transaction() as sess:
#         sess['user'] = {'role': 'admin'}
    
#     payload = {"booking_id": 999, "status": "approved"}
#     response = client.post('/api/bookings/update-status', json=payload)
#     assert response.status_code == 404
    
# @pytest.fixture
# def db_setup():
#     conn = sqlite3.connect('database.db') 
#     c = conn.cursor()
#     # 1. Nettoyer les anciennes données pour ne pas avoir de conflits
#     c.execute("DELETE FROM booking") 
#     # 2. Ajouter le tuteur
#     c.execute("INSERT OR IGNORE INTO tutor (id, name, subject, price) VALUES (1, 'Test Tutor', 'Maths', 50)")
#     conn.commit()
#     conn.close()
#     yield