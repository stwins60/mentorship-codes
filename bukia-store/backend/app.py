from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import json
import os

app = Flask(__name__)
CORS(app)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///products.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ------------------ MODEL ------------------
class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    description = db.Column(db.String(200))
    price = db.Column(db.Float)

    def to_dict(self):
        return {"id": self.id, "name": self.name, "description": self.description, "price": self.price}


# ------------------ SEED FUNCTION ------------------
def load_products_from_json():
    """Load data from product.json into the database if empty."""
    if Product.query.count() == 0:
        file_path = os.path.join(os.path.dirname(__file__), "product.json")
        with open(file_path, "r") as f:
            products = json.load(f)
        for p in products:
            new_product = Product(name=p['name'], description=p['description'], price=p['price'])
            db.session.add(new_product)
        db.session.commit()
        print(f"✅ Loaded {len(products)} products from product.json")
    else:
        print("📦 Products already loaded.")


# ------------------ ROUTES ------------------
@app.route('/api/products', methods=['GET'])
def get_products():
    products = Product.query.all()
    return jsonify([p.to_dict() for p in products])

@app.route('/api/products/<int:id>', methods=['GET'])
def get_product(id):
    product = Product.query.get_or_404(id)
    return jsonify(product.to_dict())

@app.route('/api/products', methods=['POST'])
def add_product():
    data = request.json
    product = Product(name=data['name'], description=data['description'], price=data['price'])
    db.session.add(product)
    db.session.commit()
    return jsonify(product.to_dict()), 201

@app.route('/api/products/<int:id>', methods=['PUT'])
def update_product(id):
    data = request.json
    product = Product.query.get_or_404(id)
    product.name = data['name']
    product.description = data['description']
    product.price = data['price']
    db.session.commit()
    return jsonify(product.to_dict())

@app.route('/api/products/<int:id>', methods=['DELETE'])
def delete_product(id):
    product = Product.query.get_or_404(id)
    db.session.delete(product)
    db.session.commit()
    return jsonify({'message': 'Product deleted'})

# ------------------ MAIN ------------------
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        load_products_from_json()
    app.run(port=5005, debug=True, host="0.0.0.0")
