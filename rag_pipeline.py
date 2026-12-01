
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_community.embeddings import HuggingFaceEmbeddings

# Locate the main Ticketify project.
# Use a sibling ../Ticketify folder if it exists; otherwise use the
# snapshot of Ticketify's files bundled in context/.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
TICKETIFY_ROOT = PROJECT_ROOT / "Ticketify"
if not (TICKETIFY_ROOT / "events" / "models.py").exists():
    TICKETIFY_ROOT = Path(__file__).resolve().parent / "context"

# Files we want the chatbot to understand
DOCUMENT_PATHS = [
    TICKETIFY_ROOT / "README.md",
    TICKETIFY_ROOT / "events" / "models.py",
    TICKETIFY_ROOT / "events" / "views.py",
    TICKETIFY_ROOT / "events" / "services" / "qr_service.py",
    TICKETIFY_ROOT / "events" / "api_views.py",
]


def load_documents():
    documents = []

    for file_path in DOCUMENT_PATHS:
        if file_path.exists():
            text = file_path.read_text(
                encoding="utf-8",
                errors="replace"
            )

            documents.append({
                "source": file_path.relative_to(TICKETIFY_ROOT).as_posix(),
                "content": text
            })

            print(f"Loaded: {file_path.name}")
        else:
            print(f"Not found: {file_path}")

    return documents

def split_documents(documents):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        separators=["\n\n", "\n", " ", ""]
    )

    chunks = []

    for document in documents:
        text_chunks = splitter.split_text(document["content"])

        for index, chunk in enumerate(text_chunks):
            chunks.append({
                "source": document["source"],
                "chunk_id": index,
                "content": chunk
            })

    return chunks

def generate_embeddings(chunks):
    model = SentenceTransformer("all-MiniLM-L6-v2")

    texts = [chunk["content"] for chunk in chunks]

    embeddings = model.encode(texts)

    print("Embeddings generated:", embeddings.shape)

    return model, embeddings

def create_vector_store(chunks, model):
    documents = [
        Document(
            page_content=chunk["content"],
            metadata={
                "source": chunk["source"],
                "chunk_id": chunk["chunk_id"]
            }
        )
        for chunk in chunks
    ]

    vector_store = FAISS.from_documents(
        documents,
        embedding=model
    )

    INDEX_PATH = Path(__file__).resolve().parent / "ticketify_faiss_index"
    vector_store.save_local(str(INDEX_PATH))

    print("FAISS vector store created successfully!")

    return vector_store


def search_documents(vector_store, question):
    results = vector_store.similarity_search(
        question,
        k=5
    )

    print("\nRelevant documents:")

    for index, result in enumerate(results, start=1):
        print(f"\nResult {index}")
        print("Source:", result.metadata["source"])
        print("Content:", result.page_content)
def generate_answer(vector_store, question, client):
    results = vector_store.similarity_search_with_score(
        question, k=8
    )

    print("\n--- Retrieved Chunks ---")

    for doc, score in results:
        print("Source:", doc.metadata.get("source"))
        print("Similarity Distance:", score)
        print("Content:", doc.page_content)
        print("-------------------")

    context = "\n\n".join(
        [doc.page_content for doc, score in results]
    )

    prompt = f"""
    Answer the question using only the context below.

    If the answer is not available in the context,
    say that the information is not documented.

    Context:
    {context}

    Question:
    {question}
    """

    response = client.models.generate_content(
        model="gemini-flash-lite-latest",
        contents=prompt
    )

    answer = response.text or "No answer was returned."

    sources = sorted(set(
        Path(doc.metadata["source"]).name
        for doc, score in results
    ))

    source_text = ", ".join(sources)

    return f"{answer}\n\nSources: {source_text}"