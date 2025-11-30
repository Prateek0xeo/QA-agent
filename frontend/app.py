import streamlit as st
import requests
import os
import json

# --- Page Configuration ---
st.set_page_config(
    page_title="QA Agent | Autonomous Testing",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom CSS for Premium UI ---
st.markdown("""
<style>
    /* Main Background & Text */
    .stApp {
        background-color: #0e1117;
        color: #fafafa;
    }
    
    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background-color: #161b22;
        border-right: 1px solid #30363d;
    }
    
    /* Headers */
    h1, h2, h3 {
        font-family: 'Inter', sans-serif;
        font-weight: 600;
        color: #ffffff;
    }
    
    /* Custom Cards/Containers */
    .css-1r6slb0 {
        background-color: #1f242d;
        border: 1px solid #30363d;
        border-radius: 10px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
    }
    
    /* Buttons */
    .stButton>button {
        background: linear-gradient(90deg, #4f46e5 0%, #6366f1 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: 500;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(79, 70, 229, 0.4);
    }
    
    /* Inputs */
    .stTextInput>div>div>input {
        background-color: #0d1117;
        color: white;
        border: 1px solid #30363d;
        border-radius: 8px;
    }
    
    /* Success/Error Messages */
    .stSuccess {
        background-color: rgba(35, 134, 54, 0.2);
        border: 1px solid #238636;
        color: #3fb950;
    }
    .stError {
        background-color: rgba(218, 54, 51, 0.2);
        border: 1px solid #da3633;
        color: #f85149;
    }
</style>
""", unsafe_allow_html=True)

API_URL = "http://localhost:8000"

# --- Sidebar Navigation ---
with st.sidebar:
    st.title("🤖 QA Agent")
    st.markdown("---")
    nav = st.radio(
        "Navigate", 
        ["Dashboard", "Knowledge Base", "Test Generation", "Visual Test Map"],
        index=0
    )
    st.markdown("---")
    st.caption("v1.0.0 | Autonomous Self-Healing System")

# --- Main Content ---

if nav == "Dashboard":
    st.title("🚀 System Dashboard")
    st.markdown("Monitor the health and status of your autonomous QA agent.")
    
    col1, col2, col3 = st.columns(3)
    
    # Check Backend Status
    backend_status = "Unknown"
    status_color = "off"
    try:
        response = requests.get(f"{API_URL}/status", timeout=2)
        if response.status_code == 200:
            backend_status = "Online"
            status_color = "normal"
            data = response.json()
        else:
            backend_status = "Error"
    except:
        backend_status = "Offline"

    with col1:
        st.metric(label="Backend Status", value=backend_status, delta="Connected" if backend_status=="Online" else "Disconnected", delta_color=status_color)
    
    with col2:
        st.metric(label="Active Watchers", value="1", help="Monitoring data/ folder")
        
    with col3:
        st.metric(label="Vector DB", value="Ready", help="ChromaDB is active")

    if backend_status == "Online":
        st.success("✅ System is fully operational.")
        with st.expander("View Raw System Config"):
            st.json(data)
    else:
        st.error("❌ Backend is not reachable. Please check your terminal.")

elif nav == "Knowledge Base":
    st.title("📚 Living Knowledge Base")
    st.markdown("Upload your requirements, design docs, or HTML files. The agent will automatically ingest and index them.")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.info("Supported Formats: .txt, .md, .html")
        uploaded_file = st.file_uploader("Upload Document", type=['txt', 'html', 'md'])
        
        if uploaded_file is not None:
            save_path = os.path.join("data", uploaded_file.name)
            with open(save_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            st.toast(f"File uploaded: {uploaded_file.name}", icon="✅")
            st.success(f"File saved to `{save_path}`. The watcher will index it momentarily.")

    with col2:
        st.subheader("Indexed Documents")
        # Placeholder for listing files in data/
        try:
            files = os.listdir("data")
            if files:
                for f in files:
                    st.text(f"📄 {f}")
            else:
                st.write("No documents found.")
        except FileNotFoundError:
            st.error("Data directory not found.")

elif nav == "Test Generation":
    st.title("⚡ Test Case Generator")
    st.markdown("Generate comprehensive test cases and Selenium scripts using RAG.")
    
    query = st.text_input("Describe the feature to test", placeholder="e.g., 'Login page validation with API requirements'")
    include_edge_cases = st.checkbox("Include Edge Cases & Negative Tests", help="Generate additional scenarios for invalid inputs, security flaws, and boundary conditions.")
    
    if st.button("Generate Test Cases", type="primary"):
        if not query:
            st.warning("Please enter a query first.")
        else:
            with st.spinner("Analyzing knowledge base & generating scenarios..."):
                try:
                    response = requests.get(f"{API_URL}/generate-tests", params={"query": query, "include_edge_cases": include_edge_cases})
                    if response.status_code == 200:
                        tests = response.json().get("tests", [])
                        st.session_state['tests'] = tests
                        st.toast(f"Generated {len(tests)} test cases!", icon="🎉")
                    else:
                        st.error("Failed to generate tests from backend.")
                except Exception as e:
                    st.error(f"Connection Error: {e}")
    
    if 'tests' in st.session_state:
        st.markdown("---")
        st.subheader(f"Generated Scenarios ({len(st.session_state['tests'])})")
        
        for test in st.session_state['tests']:
            with st.expander(f"🧪 {test['id']}: {test['title']}"):
                st.markdown(f"**Description:** {test['description']}")
                st.markdown(f"**Source Context:** `{test['source_ref']}`")
                
                st.markdown("### Test Steps")
                for step in test['steps']:
                    st.markdown(f"- {step}")
                
                st.markdown("---")
                col_act1, col_act2 = st.columns([1, 3])
                
                with col_act1:
                    if st.button(f"📜 Generate Script", key=f"btn_{test['id']}"):
                        with st.spinner("Coding..."):
                            resp = requests.post(f"{API_URL}/generate-script", json=test)
                            if resp.status_code == 200:
                                script = resp.json().get("script")
                                st.session_state[f"script_{test['id']}"] = script
                            else:
                                st.error("Script generation failed.")

                if f"script_{test['id']}" in st.session_state:
                    st.code(st.session_state[f"script_{test['id']}"], language='python')
                
                st.caption("Feedback Loop")
                fb_col1, fb_col2, _ = st.columns([1, 1, 4])
                with fb_col1:
                    if st.button("👍", key=f"good_{test['id']}"):
                        requests.post(f"{API_URL}/feedback", params={"test_id": test['id'], "success": True, "comments": "User liked this test"})
                        st.toast("Feedback recorded!", icon="👍")
                with fb_col2:
                    if st.button("👎", key=f"bad_{test['id']}"):
                        requests.post(f"{API_URL}/feedback", params={"test_id": test['id'], "success": False, "comments": "User disliked this test"})
                        st.toast("Feedback recorded!", icon="👎")

elif nav == "Visual Test Map":
    st.title("🗺️ Visual Test Coverage")
    st.markdown("Visualize how your test cases map to application modules.")
    
    if 'tests' in st.session_state and st.session_state['tests']:
        # Dynamic Graph Generation
        dot_code = 'digraph {\n'
        dot_code += '    bgcolor="#0e1117";\n'
        dot_code += '    node [shape=box, style="filled", fontname="Inter", color="#30363d", fontcolor="white"];\n'
        dot_code += '    edge [color="#58a6ff"];\n'
        dot_code += '    rankdir="LR";\n'  # Left to Right layout for better readability
        dot_code += '    "Application" [fillcolor="#1f6feb"];\n'
        
        # Group by Source
        sources = set()
        for test in st.session_state['tests']:
            sources.add(test.get('source_ref', 'Unknown Source'))
            
        for source in sources:
            safe_source = source.replace('"', '\\"')
            dot_code += f'    "{safe_source}" [fillcolor="#238636", label="{safe_source}"];\n'
            dot_code += f'    "Application" -> "{safe_source}";\n'
        
        for i, test in enumerate(st.session_state['tests']):
            node_name = f"TC-{i+1}"
            safe_title = test["title"].replace('"', '\\"')
            source_ref = test.get('source_ref', 'Unknown Source').replace('"', '\\"')
            
            # Color code based on type
            fill_color = "#161b22"
            if "Edge Case" in safe_title:
                fill_color = "#da3633" # Red for edge cases
            elif "Security" in safe_title:
                fill_color = "#9e6a03" # Orange for security
            
            dot_code += f'    "{source_ref}" -> "{node_name}";\n'
            dot_code += f'    "{node_name}" [label="{safe_title}", fillcolor="{fill_color}", color="#8b949e"];\n'
            
        dot_code += '}'
        try:
            st.graphviz_chart(dot_code)
        except Exception as e:
            st.error(f"Error rendering graph: {e}")
            st.code(dot_code)
    else:
        st.info("Generate some tests first to see the dynamic map.")
        # Fallback static map with dark theme
        st.graphviz_chart("""
            digraph {
                bgcolor="#0e1117";
                node [shape=box, style="filled", fontname="Inter", color="#30363d", fontcolor="white"];
                edge [color="#58a6ff"];
                
                "Login Page" [fillcolor="#1f6feb"];
                "Username Field" [fillcolor="#238636"];
                "Password Field" [fillcolor="#238636"];
                "Submit Button" [fillcolor="#238636"];
                
                "Login Page" -> "Username Field"
                "Login Page" -> "Password Field"
                "Login Page" -> "Submit Button"
                
                "TC-1 (Valid)" [fillcolor="#161b22", color="#3fb950"];
                "TC-2 (Masked)" [fillcolor="#161b22", color="#3fb950"];
                "TC-3 (Click)" [fillcolor="#161b22", color="#3fb950"];
                "TC-4 (Empty)" [fillcolor="#161b22", color="#da3633"];
                
                "Username Field" -> "TC-1 (Valid)"
                "Password Field" -> "TC-2 (Masked)"
                "Submit Button" -> "TC-3 (Click)"
                "Submit Button" -> "TC-4 (Empty)"
            }
        """)
