"""
Simple test to check if Flask can start
"""
from flask import Flask

app = Flask(__name__)

@app.route('/')
def home():
    return "Flask is working!"

@app.route('/test')
def test():
    return "Test page works!"

if __name__ == '__main__':
    print("Starting Flask test server...")
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)
