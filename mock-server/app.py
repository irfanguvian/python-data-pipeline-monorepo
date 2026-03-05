import json
import os
from flask import Flask, jsonify, request, abort

app = Flask(__name__)
DATA_FILE = "data/customers.json"


def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return []


@app.route("/api/customers", methods=["GET"])
def get_customers():
    data = load_data()
    page = request.args.get("page", 1, type=int)
    limit = request.args.get("limit", 10, type=int)

    start = (page - 1) * limit
    end = start + limit
    paginated = data[start:end]

    return jsonify({
        "data": paginated,
        "total": len(data),
        "page": page,
        "limit": limit
    })


@app.route("/api/customers/<string:customer_id>", methods=["GET"])
def get_customer(customer_id):
    data = load_data()
    for c in data:
        if c["customer_id"] == customer_id:
            return jsonify(c)
    abort(404, description=f"Customer {customer_id} not found")


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
