from flask import Flask, jsonify, render_template, request
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

API_KEY = os.getenv("API_KEY")
if not API_KEY:
    raise EnvironmentError("❌ Missing required environment variable: API_KEY")

app = Flask(
    __name__,
    template_folder="../frontend/templates",
    static_folder="../frontend/static"
)

@app.route("/")
def home():
    """Serve the frontend page"""
    return render_template("index.html")

@app.route("/api/data", methods=["GET"])
def api_data():
    """Protected backend endpoint requiring API key"""
    client_key = request.headers.get("x-api-key")
    if client_key != API_KEY:
        return jsonify({"error": "Unauthorized"}), 401

    return jsonify({
        "message": "Secure data access successful!",
        "values": ["Cloud", "Security", "DevOps", "AI"]
    })

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
