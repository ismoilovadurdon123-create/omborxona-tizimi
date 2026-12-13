import pytest
from app import app, db, Category

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            if Category.query.count() == 0:
                db.session.add(Category(name="Test Kategoriya"))
                db.session.commit()
        yield client

def test_home_page(client):
    res = client.get('/')
    assert res.status_code == 200

def test_add_product(client):
    res = client.post('/add_product', data={
        'name': 'Test Un',
        'unit': 'kg',
        'quantity': '10',
        'min_limit': '5',
        'category_id': '1'
    }, follow_redirects=True)
    assert res.status_code == 200
    assert b'Test Un' in res.data
