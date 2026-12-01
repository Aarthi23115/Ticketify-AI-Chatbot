from rag_pipeline import (
    load_documents,
    split_documents,
    create_vector_store
)

from langchain_community.embeddings import HuggingFaceEmbeddings

# Step 1: Load documents
documents = load_documents()

# Step 2: Split documents into chunks
chunks = split_documents(documents)
print(f"Total chunks created: {len(chunks)}")

# Step 3: Initialize embedding model
embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# Step 4: Create and save FAISS index
vector_store = create_vector_store(chunks, embedding_model)

print("Ticketify knowledge base updated successfully!")