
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
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { font-family: "Segoe UI", system-ui, sans-serif; background: #ffffff; color: #111827;
               max-width: 760px; margin: 40px auto; padding: 0 16px; line-height: 1.6; }
        h1 { color: #1d4ed8; margin-bottom: 4px; }
        p.sub { color: #4b5563; margin-top: 0; }
        form { display: flex; gap: 8px; margin: 20px 0; }
        input { flex: 1; padding: 10px 14px; border: 1px solid #e5e7eb; border-radius: 10px; font-size: 15px; }
        input:focus { outline: 2px solid #1d4ed8; }
        button { padding: 10px 20px; border: 0; border-radius: 10px; background: #1d4ed8; color: #fff;
                 font-size: 15px; font-weight: 600; cursor: pointer; }
        .box { border: 1px solid #e5e7eb; border-radius: 12px; padding: 14px 18px; margin-top: 14px; }
        .label { color: #1d4ed8; font-weight: 600; font-size: 13px; text-transform: uppercase; letter-spacing: .04em; }
        .answer { white-space: pre-wrap; }
    </style>
</head>
<body>
    <h1>Ticketify AI Chatbot</h1>
    <p class="sub">Ask me anything about the Ticketify project!</p>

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
        <div class="box"><div class="label">Your question</div>{{ question }}</div>
        <div class="box"><div class="label">AI Answer</div><div class="answer">{{ answer }}</div></div>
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
