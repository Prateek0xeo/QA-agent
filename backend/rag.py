import chromadb
from chromadb.utils import embedding_functions
import uuid
import os

class KnowledgeBase:
    def __init__(self, persist_directory="./chroma_db"):
        self.client = chromadb.PersistentClient(path=persist_directory)
        # Use default embedding function (Sentence Transformers)
        self.embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
        self.collection = self.client.get_or_create_collection(
            name="qa_agent_docs",
            embedding_function=self.embedding_fn
        )

    def add_document(self, content, metadata=None):
        doc_id = str(uuid.uuid4())
        self.collection.add(
            documents=[content],
            metadatas=[metadata] if metadata else [{"source": "unknown"}],
            ids=[doc_id]
        )
        return doc_id

    def query(self, query_text, n_results=3):
        results = self.collection.query(
            query_texts=[query_text],
            n_results=n_results
        )
        return results

    def update_document(self, doc_id, content, metadata=None):
        self.collection.update(
            ids=[doc_id],
            documents=[content],
            metadatas=[metadata] if metadata else None
        )

    def delete_document(self, doc_id):
        self.collection.delete(ids=[doc_id])

    def get_all_documents(self):
        return self.collection.get()
