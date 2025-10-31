from flask import Flask, request, jsonify, send_from_directory
from PIL import Image
import os
from datetime import datetime

UPLOAD_DIR = "/data/images"
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = Flask(__name__)

@app.route('/')
def home():
    return jsonify({"message": "Image API running"})

@app.route('/upload', methods=['POST'])
def upload():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files['file']
    filename = datetime.now().strftime("%Y%m%d_%H%M%S_") + file.filename
    path = os.path.join(UPLOAD_DIR, filename)
    file.save(path)

    # Resize and save
    img = Image.open(path)
    img.thumbnail((300, 300))
    resized = f"resized_{filename}"
    img.save(os.path.join(UPLOAD_DIR, resized))

    return jsonify({
        "original": f"http://localhost:8080/images/{filename}",
        "thumbnail": f"http://localhost:8080/images/{resized}"
    })

@app.route('/images/<path:fname>')
def get_image(fname):
    return send_from_directory(UPLOAD_DIR, fname)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
