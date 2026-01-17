from flask import Flask, jsonify, request, render_template
import socket
import os
from pymongo import MongoClient
import datetime

app = Flask(__name__)

# MongoDB Baglantisi
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
    db = client.dnsdb
    print(f"MongoDB baglantisi basarili: {MONGO_URI}")
except Exception as e:
    print(f"MongoDB hatasi: {e}")

@app.route('/')
def index():
    return "DNS Lookup App Calisiyor v1.0"

@app.route('/health')
def health():
    try:
        client.admin.command('ping')
        return jsonify({"status": "healthy", "db": "connected"}), 200
    except:
        return jsonify({"status": "unhealthy", "db": "disconnected"}), 500

@app.route('/lookup/<domain>', methods=['GET'])
def lookup(domain):
    try:
        ip_address = socket.gethostbyname(domain)
        # Veritabanina kayit
        record = {
            "domain": domain,
            "ip": ip_address,
            "timestamp": datetime.datetime.utcnow()
        }
        db.queries.insert_one(record)
        return jsonify({"domain": domain, "ip": ip_address, "saved": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 400

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5889)