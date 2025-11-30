# Self-Healing Autonomous QA Agent

This project is an autonomous QA agent that monitors documentation, generates test cases, and creates Selenium scripts. It features a living knowledge base, visual test mapping, and self-healing capabilities.

## Architecture

- **Backend**: FastAPI (handles logic, RAG, file watching)
- **Frontend**: Streamlit (UI for interaction and visualization)
- **Database**: ChromaDB (Vector store for RAG)
- **Watcher**: Watchdog (Monitors `data/` folder)

## Setup

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Run the Backend**:
    Open a terminal and run:
    ```bash
    uvicorn backend.main:app --reload
    ```

3.  **Run the Frontend**:
    Open a *new* terminal and run:
    ```bash
    streamlit run frontend/app.py
    ```

## Usage

1.  **Dashboard**: Check the system status.
2.  **Knowledge Base**: Upload support documents (txt, md, html). They will be automatically indexed.
    -   *Note*: A sample file `data/sample_requirements.txt` is already provided.
3.  **Test Generation**: Enter a query (e.g., "login functionality") and click "Generate Test Cases".
    -   The system uses RAG to find relevant docs and generates test cases.
    -   Click "Generate Script" to create a Selenium script for a test case.
4.  **Visual Test Map**: View the coverage map (placeholder).

## Features Implemented

-   [x] **Document Watcher**: Monitors `data/` for changes.
-   [x] **Living Knowledge Base**: Updates ChromaDB on file changes.
-   [x] **Test Case Generator**: RAG-based generation (Mock LLM).
-   [x] **Script Generator**: Generates Selenium scripts.
-   [x] **Visual UI**: Streamlit dashboard.
-   [x] **API Testing Support**: Detects API keywords and generates API tests.
# QA-agent
