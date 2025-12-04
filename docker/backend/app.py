from flask import Flask, jsonify
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
import random

app = Flask(__name__)

REQUESTS = Counter('http_requests_total', 'Total HTTP requests', ['endpoint', 'method', 'status'])


@app.route('/api')
def api():
    REQUESTS.labels(endpoint='/api', method='GET', status='200').inc()
    return jsonify({"message": "Hello from backend", "value": random.randint(1, 100)})


@app.route('/healthz')
def healthz():
    return 'ok', 200


@app.route('/ready')
def ready():
    return 'ready', 200


@app.route('/metrics')
def metrics():
    resp = generate_latest()
    return resp, 200, {"Content-Type": CONTENT_TYPE_LATEST}


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
