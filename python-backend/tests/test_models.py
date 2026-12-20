from app.models import IncidentIn

def test_incident_validation():
    item = IncidentIn(title='Connection pool exhausted', service='payments-api', severity='high', symptoms='Requests time out waiting for database connections')
    assert item.service == 'payments-api'
    assert item.severity == 'high'
