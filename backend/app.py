from flask import Flask, request, jsonify
from flask_cors import CORS

from agent import Agent
from config import Config

app = Flask(__name__)
CORS(app)

# MAIN CODE
agent = Agent(Config.model, Config.url)

@app.route('/', methods=['GET'])
def test():
    # Testoing endpoint
    data = {"message": "Server is live"}
    return jsonify(data)


@app.route('/plan', methods=['POST'])
def plan():
    global agent
    query = request.get_json()['query']
    plan_data = agent.plan_workflow(query)
    
    return jsonify({
        "success": True,
        "plan": plan_data
    })
    
if __name__ == '__main__':
    app.run(host="127.0.0.1", port=5000, debug=True)