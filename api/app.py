from flask import Flask, jsonify

app = Flask(__name__)

@app.route('/', methods=['GET'])
def index():
    return jsonify({
        'message': 'Welcome to the world of DevOps',
        'status': 200
    }), 200


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)