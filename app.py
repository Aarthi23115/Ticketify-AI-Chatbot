
import os
from pathlib import Path

from flask import Flask, render_template_string, request
from dotenv import load_dotenv
from google import genai
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from rag_pipeline import generate_answer

load_dotenv()

app = Flask(__name__)

# Connect to Gemini
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key) if api_key else None

# Load the existing FAISS vector database
INDEX_PATH = Path(__file__).resolve().parent / "ticketify_faiss_index"

embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

vector_store = FAISS.load_local(
    str(INDEX_PATH),
    embedding_model,
    allow_dangerous_deserialization=True
)

print("Ticketify RAG vector database loaded successfully!")

# Webpage design
HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Ticketify AI Chatbot</title>
</head>
<body>
    <h1>Ticketify AI Chatbot</h1>
    <p>Ask me anything about the Ticketify project!</p>

    <form method="POST">
        <input
            type="text"
            name="question"
            placeholder="Ask a question..."
            required
        >
        <button type="submit">Send</button>
    </form>

    {% if question %}
        <p><strong>Your question:</strong> {{ question }}</p>
        <p><strong>AI Answer:</strong> {{ answer }}</p>
    {% endif %}
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def home():
    question = ""
    answer = ""

    if request.method == "POST":
        question = request.form.get("question", "").strip()

        if not client:
            answer = "Gemini API key is missing. Check your .env file."

        elif question:
            try:
                answer = generate_answer(vector_store, question, client)
                print("FINAL CHATBOT ANSWER:", answer)

            except Exception as error:
                print("RAG error:", error)
                answer = "Sorry, something went wrong. Check the VS Code terminal."

    return render_template_string(
        HTML,
        question=question,
        answer=answer
    )

if __name__ == "__main__":
    app.run(debug=True)
