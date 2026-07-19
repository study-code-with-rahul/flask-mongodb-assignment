from flask import Flask, jsonify, render_template, request, redirect, url_for, flash
import json
import os
from pymongo import MongoClient

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Required for flash messages

# MongoDB Connection (Updated for your local setup)
MONGO_URI = "mongodb://localhost:27017/"
DATABASE_NAME = "Mongo-Assingment"
COLLECTION_NAME = "submissions"

# Initialize MongoDB client
try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    db = client[DATABASE_NAME]
    collection = db[COLLECTION_NAME]
    # Test connection
    client.server_info()
    print("✅ Connected to MongoDB successfully!")
except Exception as e:
    print(f"⚠️ MongoDB connection failed: {e}")
    collection = None

DATA_FILE = 'data.json'

@app.route('/api')
def get_data():
    if not os.path.exists(DATA_FILE):
        return jsonify({"error": "Data file not found"}), 404
    try:
        with open(DATA_FILE, 'r') as f:
            data = json.load(f)
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Form Route
@app.route('/', methods=['GET', 'POST'])
def submit_form():
    if request.method == 'POST':
        if collection is None:
            flash("Database connection not available. Check if MongoDB is running.", "error")
            return render_template('form.html')
        
        try:
            name = request.form.get('name')
            email = request.form.get('email')
            message = request.form.get('message')
            
            if not name or not email:
                flash("Name and Email are required!", "error")
                return render_template('form.html')
            
            from datetime import datetime
            # Insert into MongoDB
            data = {
                "name": name,
                "email": email,
                "message": message or "",
                "timestamp": datetime.utcnow()
            }
            
            collection.insert_one(data)
            flash("Data submitted successfully!", "success")
            return redirect(url_for('success'))
            
        except Exception as e:
            flash(f"Error: {str(e)}", "error")
            return render_template('form.html')
    
    return render_template('form.html')

@app.route('/success')
def success():
    return render_template('success.html')

if __name__ == '__main__':
    os.makedirs('templates', exist_ok=True)
    app.run(debug=True, port=5000)