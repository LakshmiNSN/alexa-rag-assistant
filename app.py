
from flask import Flask, request, jsonify, render_template_string
from semantic_search import semantic_search

app = Flask(__name__)

HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>Alexa RAG Assistant</title>
</head>
<body>
    <h1>Alexa RAG Assistant</h1>
    <input id="question" type="text" placeholder="Ask a question">
    <button onclick="askQuestion()">Ask</button>
    <p id="answer"></p>
    <p id="sources"></p>

    <script>
        async function askQuestion() {
            const question = document.getElementById("question").value;

            const response = await fetch("/ask", {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({question: question})
            });

            const data = await response.json();

            document.getElementById("answer").textContent =
                data.answer || data.error;

            document.getElementById("sources").textContent =
                "Sources: " + (data.sources || []).join(", ");
        }
    </script>
</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(HTML_PAGE)


@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request body."}), 400

    question = data.get("question")

    if not isinstance(question, str):
        return jsonify({"error": "Question must be text."}), 400

    question = question.strip()

    if not question:
        return jsonify({"error": "No question was provided."}), 400

    try:
        results = semantic_search(question, top_k=3)

        if not results:
            return jsonify({
                "question": question,
                "answer": "I couldn't find relevant information in the documents.",
                "sources": [],
                "status": "success"
            })

        best_match = results[0]

        if best_match["score"] < 0.50:
            return jsonify({
                "question": question,
                "answer": "I couldn't find relevant information in the documents.",
                "sources": [],
                "status": "success"
            })

        sources = list(dict.fromkeys(
            result["filename"]
            for result in results
            if result["score"] >= 0.35
        ))

        return jsonify({
            "question": question,
            "answer": best_match["text"],
            "sources": sources,
            "status": "success"
        })

    except Exception:
        app.logger.exception("Document search failed")
        return jsonify({
            "error": "Document search failed. Check the terminal for details."
        }), 500


if __name__ == "__main__":
    app.run(debug=True)


