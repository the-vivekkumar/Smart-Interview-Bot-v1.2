from flask import Flask, render_template, request, jsonify, session
import re

app = Flask(__name__)
app.secret_key = "interview_secret"

questions = [
    "Tell me about yourself.",
    "Why should we hire you?",
    "What are your strengths?",
    "What are your weaknesses?",
    "Where do you see yourself in 5 years?"
]

keywords = {
    "Tell me about yourself.": ["mca","student","projects","skills","experience","technology","learning"],
    "Why should we hire you?": ["skills","team","growth","dedicated","value","contribute"],
    "What are your strengths?": ["problem","communication","team","adaptable","hardworking"],
    "What are your weaknesses?": ["improve","learning","time","perfectionist"],
    "Where do you see yourself in 5 years?": ["career","growth","leadership","expertise"]
}

@app.route("/")
def home():
    session["index"] = 0
    session["score"] = 0
    session["answered"] = 0
    session["skipped"] = 0
    return render_template("index.html")

@app.route("/question")
def get_question():
    index = session.get("index", 0)
    if index < len(questions):
        return jsonify({"question": questions[index]})
    return jsonify({"completed": True})

@app.route("/submit", methods=["POST"])
def submit():
    data = request.json
    answer = data["answer"].lower()

    answer = re.sub(r"[^\w\s]", "", answer)
    words = set(answer.split())

    index = session["index"]
    question = questions[index]
    expected = keywords[question]

    matched = sum(1 for word in expected if word in words)

    keyword_score = (matched / len(expected)) * 70
    length_score = min(len(words)/40, 1) * 30
    total = keyword_score + length_score

    session["score"] += total
    session["answered"] += 1
    session["index"] += 1

    if session["index"] >= len(questions):
        return jsonify({"completed": True})

    return jsonify({"next": True})

@app.route("/skip", methods=["POST"])
def skip():
    session["skipped"] += 1
    session["index"] += 1

    if session["index"] >= len(questions):
        return jsonify({"completed": True})

    return jsonify({"next": True})

@app.route("/result")
def result():
    total_questions = len(questions)
    final_score = round(session.get("score", 0) / total_questions)

    return render_template("result.html",
                           total=total_questions,
                           answered=session.get("answered", 0),
                           skipped=session.get("skipped", 0),
                           percentage=final_score)

if __name__ == "__main__":
    app.run(debug=True)