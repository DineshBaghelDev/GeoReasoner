from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route('/', methods=['GET'])
def test():
    # Testoing endpoint
    data = {"message": "Server is live"}
    return jsonify(data)
    
if __name__ == '__main__':
    app.run(host="127.0.0.1", port=5000, debug=True)