import json
import os
from flask import Flask, render_template, request, redirect, url_for, jsonify
from pymongo import MongoClient
from pymongo.errors import PyMongoError

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data.json")

# Replace with your actual MongoDB Atlas connection string
MONGO_URI = "mongodb+srv://<username>:<password>@<cluster-url>/?retryWrites=true&w=majority"
client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
db = client["mydatabase"]
collection = db["submissions"]
todo_collection = db["todo_items"]

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        if not name or not email:
            return render_template("index.html", error="Both Name and Email are required.", name=name, email=email)
        try:
            collection.insert_one({"name": name, "email": email})
            return redirect(url_for("success"))
        except PyMongoError as e:
            return render_template("index.html", error=f"Database error: {str(e)}", name=name, email=email)
    return render_template("index.html")

@app.route("/success")
def success():
    return render_template("success.html")

@app.route("/api", methods=["GET"])
def get_data():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
        return jsonify(data), 200
    except FileNotFoundError:
        return jsonify({"error": "Data file not found"}), 404

@app.route("/todo", methods=["GET"])
def todo_page():
    return render_template("todo.html")

@app.route("/submittodoitem", methods=["POST"])
def submit_todo_item():
    # Support both HTML form submissions and JSON API payloads
    data = request.get_json(silent=True) or request.form
    item_name = data.get("itemName", "").strip()
    item_description = data.get("itemDescription", "").strip()

    if not item_name or not item_description:
        return jsonify({"error": "Both itemName and itemDescription are required"}), 400

    try:
        todo_collection.insert_one({
            "itemName": item_name,
            "itemDescription": item_description
        })
        return jsonify({"message": "To-Do item stored successfully"}), 201
    except PyMongoError as e:
        return jsonify({"error": f"Database error: {str(e)}"}), 500

if __name__ == "__main__":
    app.run(debug=True)
