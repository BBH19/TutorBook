import pytest
import json

def test_get_payment_page(client):
    
    response = client.get('/payment?booking_id=1&amount=50')
    assert response.status_code == 200

def test_offline_payment_invalid_booking(client):
    
    payload = {"booking_id": 99999}
    response = client.post('/payment/offline', 
                           data=json.dumps(payload), 
                           content_type='application/json')
  
    assert response.status_code == 404

def test_create_payment_stripe(client):
    
    payload = {"booking_id": 1, "amount": 50}
    response = client.post('/payment/create', 
                           data=json.dumps(payload), 
                           content_type='application/json')
    
    assert response.status_code == 200
    assert 'checkout_url' in response.get_json()