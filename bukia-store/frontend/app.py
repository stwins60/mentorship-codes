from flask import Flask, render_template, request, redirect, url_for
import requests
from dotenv import load_dotenv
import os

app = Flask(__name__)
load_dotenv()

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:5000/api/products")

@app.route('/')
def home():
    products = requests.get(BACKEND_URL).json()
    return render_template('index.html', products=products)

@app.route('/product/<int:id>')
def product_detail(id):
    product = requests.get(f"{BACKEND_URL}/{id}").json()
    return render_template('product_detail.html', product=product)

@app.route('/add', methods=['POST'])
def add_product():
    data = {
        "name": request.form['name'],
        "description": request.form['description'],
        "price": float(request.form['price'])
    }
    requests.post(BACKEND_URL, json=data)
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(port=5008, debug=True, host="0.0.0.0")
