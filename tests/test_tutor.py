def test_get_tutors(client):
    response = client.get('/tutors') 
    assert response.status_code == 200