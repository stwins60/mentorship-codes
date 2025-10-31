from flask import Flask, render_template, request

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html', message="🚀 Welcome to your Simple Lab!")

@app.route('/hello', methods=['GET', 'POST'])
def hello():
    if request.method == 'POST':
        name = request.form['name']
        return render_template('index.html', message=f"Hello, {name}! 👋")
    return render_template('index.html', message="Say hi by entering your name below:")

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
