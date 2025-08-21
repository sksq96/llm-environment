import os
import json
from flask import Flask, jsonify, request, render_template_string
from flask_cors import CORS
from dotenv import load_dotenv
from chat import chat   

from html import HTML_TEMPLATE

load_dotenv()

app = Flask(__name__)
CORS(app)

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/<path:endpoint>', methods=['GET', 'POST', 'PUT', 'DELETE'])
def handle_api(endpoint):
    data = request.json if request.method in ['POST', 'PUT'] else None
    full_endpoint = f"/api/{endpoint}"
    request_data = f'''{{"endpoint": "{full_endpoint}", "request": {json.dumps(data)}}}'''
    response = chat(request_data)
    return jsonify(response)

@app.route('/health')
def health():
    return jsonify({
        "status": "healthy",
        "message": "DoorDash API is running",
        "logs_available": os.path.exists("logs.jsonl"),
        "ai_logs": os.path.exists("ai_logs.jsonl")
    })

if __name__ == '__main__':
    app.run(debug=True, port=5003)