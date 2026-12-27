from flask import Flask, render_template, request, redirect, url_for
from pymongo import MongoClient
from pymongo.errors import PyMongoError

app = Flask(__name__)

# Replace with your actual MongoDB Atlas connection string
MONGO_URI = "mongodb+srv://meghnabekal_db_user:mb58197git@cluster0.wkinwms.mongodb.net/?retryWrites=true&w=majority"

# Connect to MongoDB Atlas (5-second timeout so errors surface quickly)
client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
db = client["mydatabase"]          # Database name
collection = db["submissions"]     # Collection name

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()

        # Basic validation check
        if not name or not email:
            return render_template(
                "index.html",
                error="Both Name and Email are required.",
                name=name,
                email=email
            )

        try:
            # Insert document into MongoDB Atlas
            collection.insert_one({"name": name, "email": email})
            # Redirect to success page on successful insert
            return redirect(url_for("success"))
        except PyMongoError as e:
            # Stay on the same page and display the database error
            return render_template(
                "index.html",
                error=f"Database error: {str(e)}",
                name=name,
                email=email
            )

    return render_template("index.html")

@app.route("/success")
def success():
    return render_template("success.html")

if __name__ == "__main__":
    app.run(debug=True)
