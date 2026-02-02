"""
Streamlit Web UI for Endee RAG Document Assistant
"""

import streamlit as st
from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from rag import RAGPipeline
from endee_client import EndeeClient
from config import Config


def initialize_session_state():
    """Initialize Streamlit session state"""
    if "rag_pipeline" not in st.session_state:
        try:
            st.session_state.rag_pipeline = RAGPipeline()
            st.session_state.initialized = True
        except Exception as e:
            st.session_state.initialized = False
            st.session_state.error = str(e)


def check_endee_health():
    """Check if Endee server is healthy"""
    client = EndeeClient()
    return client.health_check()


def main():
    """Main Streamlit app"""
    
    # Page configuration
    st.set_page_config(
        page_title="Endee RAG Assistant",
        page_icon="🔍",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS
    st.markdown("""
    <style>
        .header-container {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            border-radius: 10px;
            color: white;
            margin-bottom: 20px;
        }
        .result-box {
            background-color: #f0f2f6;
            color: #1f2937;
            padding: 15px;
            border-radius: 8px;
            border-left: 4px solid #667eea;
            margin-top: 10px;
            font-size: 16px;
            line-height: 1.6;
            white-space: pre-wrap;
            overflow-wrap: break-word;
        }
        .context-box {
            background-color: #fff3cd;
            color: #856404;
            padding: 15px;
            border-radius: 8px;
            border-left: 4px solid #ffc107;
            margin-top: 10px;
            white-space: pre-wrap;
            overflow-wrap: break-word;
        }
        .source-box {
            background-color: #e7f3ff;
            padding: 10px;
            border-radius: 5px;
            border-left: 4px solid #2196F3;
            margin: 5px 0;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown("""
    <div class="header-container">
        <h1>🔍 Endee RAG Document Assistant</h1>
        <p>Retrieve and Generate Answers from Your Documents using AI</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize session state
    initialize_session_state()
    
    # Sidebar
    with st.sidebar:
        st.title("⚙️ Settings & Info")
        
        # Configuration info
        st.subheader("Configuration")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Endee URL", Config.ENDEE_URL)
            st.metric("LLM Provider", Config.LLM_PROVIDER.upper())
        with col2:
            st.metric("Top-K Results", Config.TOP_K_CHUNKS)
            st.metric("Model", 
                     Config.OPENAI_MODEL if Config.LLM_PROVIDER == "openai" 
                     else Config.GROQ_MODEL if Config.LLM_PROVIDER == "groq"
                     else Config.GEMINI_MODEL)
        
        st.divider()
        
        # Health status
        st.subheader("Health Check")
        if check_endee_health():
            st.success("✓ Endee Server is healthy", icon="✅")
        else:
            st.error("✗ Endee Server is not reachable", icon="❌")
            st.info("Make sure to run: `docker-compose up -d` in the endee directory")
        
        st.divider()
        
        # Instructions
        st.subheader("How to Use")
        st.markdown("""
        1. **Ingest Documents**: Run `python ingest.py` to load documents
        2. **Ask Questions**: Enter your question in the text box
        3. **Get Answers**: The AI will retrieve relevant documents and generate an answer
        4. **View Sources**: See which documents were used in the response
        """)
    
    # Main content
    if not st.session_state.initialized:
        st.error(f"❌ Error initializing RAG pipeline: {st.session_state.get('error', 'Unknown error')}")
        st.info("Make sure all configuration is correct in the .env file")
        return
    
    # Query section
    st.subheader("💬 Ask Your Question")
    
    col1, col2 = st.columns([4, 1])
    with col1:
        user_query = st.text_input(
            "Enter your question:",
            placeholder="e.g., What is the main topic of these documents?",
            label_visibility="collapsed"
        )
    with col2:
        search_button = st.button("🔍 Search", use_container_width=True)
    
    # Process query
    if search_button and user_query:
        with st.spinner("Processing your query..."):
            try:
                result = st.session_state.rag_pipeline.query(user_query)
                
                # Display results
                st.divider()
                
                # Answer
                st.markdown("### 📋 Answer")
                st.markdown(f"""
                <div class="result-box">
                    {result['answer']}
                </div>
                """, unsafe_allow_html=True)
                
                # Number of sources
                st.markdown(f"**Sources Used:** {result['num_sources']} document(s)")
                
                # Context (collapsible)
                with st.expander("📚 Show Retrieved Context", expanded=False):
                    if result['context']:
                        st.markdown(f"""
                        <div class="context-box">
                            {result['context']}
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.info("No context available")
                
            except Exception as e:
                st.error(f"Error processing query: {str(e)}")
    
    elif search_button:
        st.warning("Please enter a question first!")
    
    # Example queries section
    st.divider()
    st.markdown("### 💡 Example Queries")
    st.info("""
    Try asking questions like:
    - "What are the main topics covered?"
    - "Summarize the key points"
    - "What details are provided about [topic]?"
    """)


if __name__ == "__main__":
    main()
