from .rag import KnowledgeBase
import os

class TestGenerator:
    def __init__(self, knowledge_base: KnowledgeBase):
        self.kb = knowledge_base

    def generate_tests_from_context(self, context_query, include_edge_cases=False):
        # 1. Retrieve relevant documents
        results = self.kb.query(context_query)
        documents = results['documents'][0]
        metadatas = results['metadatas'][0]

        context_str = "\n".join(documents)
        
        # 2. Construct Prompt (Simulation)
        prompt = f"""
        Based on the following documentation, generate 3 test cases.
        Include Edge Cases: {include_edge_cases}
        Documentation:
        {context_str}
        
        Format: JSON
        """

        # 3. Call LLM (Placeholder)
        # if os.getenv("OPENAI_API_KEY"):
        #     # Call OpenAI API
        #     pass
        
        # For now, return a simulated response based on retrieval
        return self._mock_llm_response(documents, metadatas, include_edge_cases)

    def _mock_llm_response(self, documents, metadatas, include_edge_cases):
        # Create dummy test cases referencing the found docs
        tests = []
        for i, doc in enumerate(documents):
            source = metadatas[i].get('source', 'unknown')
            
            # Simple heuristic for API testing
            if "endpoint" in doc.lower() or "json" in doc.lower() or "api" in doc.lower():
                tests.append({
                    "id": f"API-TC-{i+1}",
                    "title": f"Verify API Endpoint in {source}",
                    "description": f"API Test based on: {doc[:50]}...",
                    "source_ref": source,
                    "steps": ["Step 1: Send POST request to /api/endpoint", "Step 2: Verify 200 OK", "Step 3: Check JSON response"],
                    "expected_result": "Status 200 and valid JSON"
                })
                if include_edge_cases:
                    tests.append({
                        "id": f"API-EC-{i+1}",
                        "title": f"Edge Case: Invalid Payload for {source}",
                        "description": "Send malformed JSON to API endpoint",
                        "source_ref": source,
                        "steps": ["Step 1: Send POST with invalid JSON", "Step 2: Verify 400 Bad Request"],
                        "expected_result": "Status 400 Error"
                    })
            else:
                tests.append({
                    "id": f"UI-TC-{i+1}",
                    "title": f"Verify functionality described in {source}",
                    "description": f"UI Test based on snippet: {doc[:50]}...",
                    "source_ref": source,
                    "steps": ["Step 1: Open Application", "Step 2: Navigate to relevant section", "Step 3: Verify content"],
                    "expected_result": "Content matches documentation"
                })
                if include_edge_cases:
                    tests.append({
                        "id": f"UI-EC-{i+1}",
                        "title": f"Edge Case: Empty Inputs for {source}",
                        "description": "Attempt to submit forms with empty required fields",
                        "source_ref": source,
                        "steps": ["Step 1: Open Form", "Step 2: Leave fields empty", "Step 3: Click Submit"],
                        "expected_result": "Validation error displayed"
                    })
                    tests.append({
                        "id": f"UI-SEC-{i+1}",
                        "title": f"Security Test: XSS Injection in {source}",
                        "description": "Attempt to inject script tags into input fields",
                        "source_ref": source,
                        "steps": ["Step 1: Enter <script>alert(1)</script>", "Step 2: Submit"],
                        "expected_result": "Input sanitized, no alert shown"
                    })
        return tests
