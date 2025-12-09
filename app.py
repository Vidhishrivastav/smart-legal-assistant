from flask import Flask, render_template, request, jsonify
import mysql.connector
import os

app = Flask(__name__)

# ---------------------------
# MySQL Connection
# ---------------------------
db = mysql.connector.connect(
    host=os.environ.get("DB_HOST", "localhost"),
    user=os.environ.get("DB_USER", "root"),
    password=os.environ.get("DB_PASSWORD", "root"),
    database=os.environ.get("DB_NAME", "legal_assistant")
)

# ---------------------------
# Home Route
# ---------------------------
@app.route("/")
def home():
    return render_template("index.html")

# ---------------------------
# Analyze Route
# ---------------------------
@app.route("/analyze", methods=["POST"])
def analyze_case():
    user_text = request.json.get("case", "").lower()
    cursor = db.cursor(dictionary=True)

    # Determine lawyer type and law based on user input
    if "accident" in user_text:
        lawyer_type = "Accident Lawyer"
        law = "IPC 279, 337, 338"
    elif "property" in user_text:
        lawyer_type = "Property Lawyer"
        law = "Transfer of Property Act"
    elif "family" in user_text or "marriage" in user_text:
        lawyer_type = "Family Lawyer"
        law = "Family Law Act"
    elif "criminal" in user_text or "theft" in user_text:
        lawyer_type = "Criminal Lawyer"
        law = "IPC - Criminal Laws"
    else:
        lawyer_type = "General Legal Consultant"
        law = "No exact law found"

    # Fetch all matching lawyers from DB
    cursor.execute(
        "SELECT name, type, city, area_of_work, police_station FROM lawyers WHERE type=%s",
        (lawyer_type,)
    )
    lawyers = cursor.fetchall()
    cursor.close()

    if lawyers:
        lawyer_list = []
        for lawyer in lawyers:
            lawyer_list.append({
                "name": lawyer['name'],
                "type": lawyer['type'],
                "city": lawyer['city'],
                "area_of_work": lawyer['area_of_work'],
                "police_station": lawyer['police_station']
            })
    else:
        lawyer_list = [{"name": "No lawyer found", "type": lawyer_type, "city": "-", "area_of_work": "-", "police_station": "Nearest Police Station"}]

    return jsonify({
        "law": law,
        "lawyers": lawyer_list
    })

# ---------------------------
# Run the App
# ---------------------------
if __name__ == "__main__":
    # Railway provides PORT in environment variable
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
