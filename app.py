import json
import os
from flask import Flask, render_template, request, jsonify
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Load college info
with open("college_info.json", "r") as file:
    college_info = json.load(file)

# Set up Groq client
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

system_prompt = f"""
You are a helpful college assistant chatbot for a college in India.
You only answer questions related to college topics like:
- Fees, admissions, courses, departments
- Exam schedules, results, attendance
- Hostel, library, sports facilities
- Faculty, principal, campus life

Here is some specific information about the college:
{json.dumps(college_info, indent=2)}

If someone asks something unrelated to college, politely say:
"I'm only designed to answer college-related questions!"

Keep answers short, friendly, and helpful.
"""

conversation_history = []

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    user_input = request.json.get("message")

    conversation_history.append({
        "role": "user",
        "content": user_input
    })

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            *conversation_history
        ]
    )

    bot_reply = response.choices[0].message.content

    conversation_history.append({
        "role": "assistant",
        "content": bot_reply
    })

    return jsonify({"reply": bot_reply})

if __name__ == "__main__":
    app.run(debug=True)

