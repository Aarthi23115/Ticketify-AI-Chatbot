# 🤖 Ticketify AI Chatbot (RAG)

A Retrieval-Augmented Generation (RAG) chatbot that answers questions about the **Ticketify** event-ticketing project. It splits Ticketify's README and source files into chunks, stores their embeddings in a **FAISS** vector database, retrieves the most relevant chunks for each question, and asks an LLM to answer **only from that context**.

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1-000000?logo=flask&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-RAG-1C3C3C)
![FAISS](https://img.shields.io/badge/Vector%20DB-FAISS-0467DF)

> **Main project:** [Ticketify](https://github.com/Aarthi23115/Ticketify-) is the Django event-booking platform this chatbot explains.

![Chatbot answering a question about Ticketify, with source files listed](docs/screenshots/chatbot-answer.png)

---

## Problem statement

A new developer, reviewer or recruiter who opens a codebase usually asks the same questions first. How does the QR check-in work? Where are bookings stored? Which endpoint validates a ticket?

Reading every file takes time, and a general chatbot often makes up details about code it has never seen. This chatbot answers in plain English using **only Ticketify's real files**, and says the information is not documented when the answer isn't there.

## Features

- **Ask in plain English** through a simple Flask web page.
- **Chunking:** project files are split into 500-character chunks with a 50-character overlap (`RecursiveCharacterTextSplitter`).
- **Embeddings:** each chunk is converted into a vector with the `sentence-transformers/all-MiniLM-L6-v2` model.
- **Vector database:** the vectors are stored in a local **FAISS** index (`ticketify_faiss_index/`).
- **Semantic search:** for each question, the 8 most similar chunks are retrieved with their similarity distance.
- **Grounded answers:** the LLM is told to answer only from the retrieved context, and to say the information is not documented otherwise.
- **Sources:** every answer lists the files it came from.
- **Formatted answers:** bold text, code names and bullet lists are shown properly. The answer is HTML-escaped first, so the LLM cannot inject its own HTML.

## Tech stack

| Part | Technology |
|---|---|
| Language | Python 3.11+ |
| Web framework | Flask |
| RAG framework | LangChain (`langchain-community`, `langchain-text-splitters`) |
| Embeddings | `all-MiniLM-L6-v2` (sentence-transformers / HuggingFace) |
| Vector database | FAISS (`faiss-cpu`) |
| LLM | Google Gemini via the `google-genai` SDK |
| Configuration | `python-dotenv` |

## Architecture and workflow

```mermaid
flowchart LR
    subgraph Build index - build_index.py
      D[Ticketify files] --> S[Split into chunks] --> E[Embeddings<br/>all-MiniLM-L6-v2] --> V[(FAISS index)]
    end
    U[User] -->|question| F[Flask app<br/>app.py]
    F -->|embed question + similarity search| V
    V -->|top 8 chunks| F
    F -->|rules + chunks + question| G[LLM API]
    G -->|answer| F
    F -->|answer + sources| U
```

1. **Build the knowledge base** (`build_index.py`): load the Ticketify files, split them into chunks, create embeddings and save the FAISS index.
2. **Start the app** (`app.py`): load the saved FAISS index once.
3. **On each question** (`rag_pipeline.generate_answer`): retrieve the 8 most similar chunks, build a prompt with the rules + context + question, send it to the LLM, and return the answer with its source files.

## Folder structure

```
Ticketify-AI-Chatbot/
├── app.py                  # Flask web page; loads the FAISS index and answers questions
├── rag_pipeline.py         # load files, chunking, vector store, retrieval + answer
├── build_index.py          # builds and saves the FAISS index
├── ticketify_faiss_index/  # saved FAISS vector database
├── context/                # bundled snapshot of Ticketify's README and source files
├── sync_context.py         # refreshes context/ from a Ticketify checkout
├── requirements.txt
├── .env.example            # environment variables (no real values)
└── .gitignore
```

The files are read from a sibling `../Ticketify` folder if it exists; otherwise the bundled `context/` snapshot is used.

## Installation

**Prerequisites:** Python 3.11+, and a Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey).

```bash
git clone https://github.com/Aarthi23115/Ticketify-AI-Chatbot.git
cd Ticketify-AI-Chatbot
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
pip install -r requirements.txt
```

The first run downloads the `all-MiniLM-L6-v2` embedding model (about 90 MB).

## Environment setup

Copy `.env.example` to `.env` and add your key:

```
GEMINI_API_KEY=your-gemini-api-key
```

`.env` is in `.gitignore`. Never commit a real API key.

## How to run

```bash
# 1. (Re)build the vector database - needed only when Ticketify's files change
python build_index.py

# 2. Start the chatbot
python app.py
```

Then open <http://127.0.0.1:5000> and ask, for example, *"How does the QR code validation work?"*

To refresh the bundled snapshot after Ticketify changes:

```bash
python sync_context.py ../Ticketify-
python build_index.py
```

## Screenshots

| Home | Answer from the retrieved chunks, with sources |
|---|---|
| ![Home](docs/screenshots/chatbot-home.png) | ![Answer](docs/screenshots/chatbot-answer.png) |

Both screenshots come from the running app with a real LLM response.

## Limitations and future improvements

- **No conversation memory:** each question is answered on its own.
- **Manual index rebuild:** `build_index.py` must be run again when Ticketify's files change.
- **Fixed settings:** chunk size, overlap and top-k are fixed in the code; tuning them and adding evaluation is a next step.
- **Not deployed yet:** runs locally.

## Author

**Aarthi Erra:** Python Developer / Generative AI Engineer (fresher)
[LinkedIn](https://www.linkedin.com/in/aarthi-erra-60142a338/) · [GitHub](https://github.com/Aarthi23115)
