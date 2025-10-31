from flask import Flask, request, Response
import os
import redis
import mysql.connector
import json
import decimal

app = Flask(__name__)

# --- Environment Variables ---
DB_HOST = os.getenv("DB_HOST", "mysql-db")
DB_USER = os.getenv("DB_USER", "root")
DB_PASS = os.getenv("DB_PASS", "root123")
DB_NAME = os.getenv("DB_NAME", "ordersdb")
REDIS_HOST = os.getenv("REDIS_HOST", "redis-cache")

# --- Redis Setup ---
cache = redis.Redis(host=REDIS_HOST, port=6379, decode_responses=True)

# --- MySQL Setup ---
def get_db_connection():
    return mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASS,
        database=DB_NAME
    )

# --- Custom JSON Encoder for Decimal ---
class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, decimal.Decimal):
            return float(obj)
        return super(DecimalEncoder, self).default(obj)

# --- JSON response helper ---
def json_response(data, status=200):
    return Response(
        json.dumps(data, cls=DecimalEncoder),
        status=status,
        mimetype="application/json"
    )

# --- Create Table at Startup ---
def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INT AUTO_INCREMENT PRIMARY KEY,
            customer_name VARCHAR(100),
            product VARCHAR(100),
            quantity INT,
            price DECIMAL(10,2),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    conn.commit()
    cur.close()
    conn.close()

@app.route('/')
def home():
    return json_response({"message": "Order Tracker API running!"})

@app.route('/order', methods=['POST'])
def create_order():
    data = request.get_json()
    customer = data.get('customer_name')
    product = data.get('product')
    quantity = data.get('quantity')
    price = data.get('price')

    if not all([customer, product, quantity, price]):
        return json_response({"error": "Missing fields"}, status=400)

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO orders (customer_name, product, quantity, price) VALUES (%s, %s, %s, %s)",
        (customer, product, quantity, price)
    )
    conn.commit()
    cur.close()
    conn.close()

    # Invalidate Redis cache after new insert
    cache.delete("latest_orders")

    return json_response({"status": "Order created"}, status=201)

@app.route('/orders', methods=['GET'])
def get_orders():
    cached = cache.get("latest_orders")
    if cached:
        return json_response({"cached": True, "data": json.loads(cached)})

    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM orders ORDER BY created_at DESC LIMIT 10")
    rows = cur.fetchall()
    cur.close()
    conn.close()

    # Store in cache using DecimalEncoder
    cache.setex("latest_orders", 60, json.dumps(rows, cls=DecimalEncoder))

    return json_response({"cached": False, "data": rows})

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000)
