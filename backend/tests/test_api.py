import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1]))
from app.main import app, FEATURES

def test_health():
    response = app.test_client().get('/api/health')
    assert response.status_code == 200
    assert response.json['status'] == 'ok'

def test_prediction_validation():
    response = app.test_client().post('/api/predict', json={})
    assert response.status_code == 400
    assert 'Missing fields' in response.json['error']

