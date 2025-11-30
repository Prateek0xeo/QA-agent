from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Optional
import os
from .watcher import FolderWatcher
from .rag import KnowledgeBase
from .generator import TestGenerator

app = FastAPI(title="Self-Healing QA Agent API")

# Global Instances
kb = KnowledgeBase()
generator = TestGenerator(kb)

def process_file(file_path):
    print(f"Processing file: {file_path}")
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        kb.add_document(content, metadata={"source": os.path.basename(file_path)})
        print(f"Updated Knowledge Base with {file_path}")
    except Exception as e:
        print(f"Error processing file {file_path}: {e}")

# Scan existing files
data_dir = os.path.abspath("./data")
if not os.path.exists(data_dir):
    os.makedirs(data_dir)

for filename in os.listdir(data_dir):
    file_path = os.path.join(data_dir, filename)
    if os.path.isfile(file_path):
        process_file(file_path)

# Start Watcher
watcher = FolderWatcher(data_dir, process_file)
watcher.start()

class Document(BaseModel):
    filename: str
    content: str

class TestCase(BaseModel):
    id: str
    title: str
    description: str
    source_ref: str
    steps: List[str]
    expected_result: str

@app.get("/")
def read_root():
    return {"message": "QA Agent Backend is running"}

@app.get("/status")
def get_status():
    doc_count = len(kb.get_all_documents()['ids'])
    return {
        "status": "active", 
        "knowledge_base": "ready",
        "documents_indexed": doc_count
    }

@app.post("/upload-doc")
def upload_document(doc: Document):
    # Manually add document via API
    kb.add_document(doc.content, metadata={"source": doc.filename})
    return {"message": f"Document {doc.filename} processed"}

@app.get("/generate-tests")
def generate_tests(query: str = "general functionality", include_edge_cases: bool = False):
    tests = generator.generate_tests_from_context(query, include_edge_cases)
    return {"tests": tests}

@app.on_event("shutdown")
def shutdown_event():
    watcher.stop()

from .healer import ScriptGenerator
script_gen = ScriptGenerator()

@app.post("/generate-script")
def generate_script(test_case: TestCase):
    script = script_gen.generate_selenium_script(test_case.dict())
    return {"script": script}

@app.post("/feedback")
def submit_feedback(test_id: str, success: bool, comments: str):
    # Log feedback (Placeholder for reinforcement learning)
    print(f"Feedback received for {test_id}: Success={success}, Comments={comments}")
    return {"message": "Feedback recorded"}
