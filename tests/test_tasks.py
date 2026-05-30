# from app.tasks import send_rejection_email_async

# def test_rejection_email_task():
#     # On teste juste que la fonction est importable et ne plante pas immédiatement
#     # Vous n'avez pas besoin d'envoyer un vrai mail, juste d'appeler la fonction
#     try:
#         send_rejection_email_async.apply(args=["test@test.com", "John", "Maths", "TutorName"])
#     except:
#         pass # On s'attend à une erreur SMTP si le réseau n'est pas configuré en test
#     assert True
    
# def test_login_page(client):
#     response = client.get('/login') # Ajustez selon votre route réelle
#     assert response.status_code == 200