import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'default_key')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///ombor.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    products = db.relationship('Product', backref='category', lazy=True)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    unit = db.Column(db.String(20), default='dona')
    quantity = db.Column(db.Float, default=0)
    min_limit = db.Column(db.Float, default=5)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    transactions = db.relationship('Transaction', backref='product', cascade="all, delete", lazy=True)

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    type = db.Column(db.String(10), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)

with app.app_context():
    db.create_all()
    if Category.query.count() == 0:
        db.session.add_all([
            Category(name="Oziq-ovqat"),
            Category(name="Qurilish mollari"),
            Category(name="Xo'jalik tovarlari")
        ])
        db.session.commit()

@app.route('/')
def index():
    q = request.args.get('q', '')
    if q:
        products = Product.query.filter(Product.name.ilike(f'%{q}%')).all()
    else:
        products = Product.query.all()
    categories = Category.query.all()
    transactions = Transaction.query.order_by(Transaction.date.desc()).limit(10).all()
    low_stock = [p for p in products if p.quantity <= p.min_limit]
    return render_template('index.html', products=products, categories=categories,
                           transactions=transactions, low_stock=low_stock, q=q)

@app.route('/add_product', methods=['POST'])
def add_product():
    new_prod = Product(
        name=request.form['name'],
        unit=request.form['unit'],
        quantity=float(request.form['quantity']),
        min_limit=float(request.form['min_limit']),
        category_id=int(request.form['category_id'])
    )
    db.session.add(new_prod)
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/transaction', methods=['POST'])
def add_transaction():
    product_id = int(request.form['product_id'])
    t_type = request.form['type']
    amount = float(request.form['amount'])
    product = Product.query.get_or_404(product_id)
    if t_type == 'kirim':
        product.quantity += amount
    elif t_type == 'chiqim' and product.quantity >= amount:
        product.quantity -= amount
    else:
        return "Omborda yetarli mahsulot yo'q!", 400
    db.session.add(Transaction(product_id=product_id, type=t_type, amount=amount))
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/delete/<int:id>')
def delete_product(id):
    product = Product.query.get_or_404(id)
    db.session.delete(product)
    db.session.commit()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
