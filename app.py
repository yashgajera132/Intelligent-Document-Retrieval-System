#!/usr/bin/env python3
"""
Streamlit GUI for Intelligent Document Retrieval System
"""

import streamlit as st
import tempfile
import os
import json
from datetime import datetime
from knowledge_base import KnowledgeBase
import pandas as pd

# Page configuration
st.set_page_config(
    page_title="Document Retrieval System",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'kb' not in st.session_state:
    st.session_state.kb = KnowledgeBase()
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'current_page' not in st.session_state:
    st.session_state.current_page = "🏠 Home"

def main():
    """Main application function."""
    
    # Title and description
    st.title("📚 Intelligent Document Retrieval System")
    st.markdown("Upload PDF documents and ask questions to get intelligent answers powered by AI.")
    
    # Sidebar
    with st.sidebar:
        st.header("📋 Navigation")
        page = st.selectbox(
            "Choose a page:",
            ["🏠 Home", "📤 Upload Documents", "💬 Chat & Query", "📊 Statistics", "📖 Help"],
            index=["🏠 Home", "📤 Upload Documents", "💬 Chat & Query", "📊 Statistics", "📖 Help"].index(st.session_state.current_page)
        )
        
        # Update current page if changed
        if page != st.session_state.current_page:
            st.session_state.current_page = page
        
        st.markdown("---")
        
        # Quick stats in sidebar
        try:
            stats = st.session_state.kb.get_stats()
            st.metric("Documents", stats['total_documents'])
            st.metric("Text Chunks", stats['total_chunks'])
        except:
            st.metric("Documents", 0)
            st.metric("Text Chunks", 0)
    
    # Main content based on selected page
    if page == "🏠 Home":
        show_home_page()
    elif page == "📤 Upload Documents":
        show_upload_page()
    elif page == "💬 Chat & Query":
        show_chat_page()
    elif page == "📊 Statistics":
        show_statistics_page()
    elif page == "📖 Help":
        show_help_page()

def show_home_page():
    """Display the home page."""
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("Welcome to the Document Retrieval System")
        
        st.markdown("""
        This system allows you to:
        
        🔹 **Upload PDF documents** and extract their content  
        🔹 **Ask questions** about your documents in natural language  
        🔹 **Get intelligent answers** powered by AI and vector search  
        🔹 **View statistics** about your document collection  
        
        ### How it works:
        1. **Upload** your PDF documents using the upload page
        2. **Ask questions** using the chat interface
        3. **Get answers** based on document content or general knowledge
        """)
        
        # Quick action buttons
        st.markdown("### Quick Actions")
        col_a, col_b, col_c = st.columns(3)
        
        with col_a:
            if st.button("📤 Upload Document", use_container_width=True):
                st.session_state.current_page = "📤 Upload Documents"
                st.rerun()
        
        with col_b:
            if st.button("💬 Start Chatting", use_container_width=True):
                st.session_state.current_page = "💬 Chat & Query"
                st.rerun()
        
        with col_c:
            if st.button("📊 View Statistics", use_container_width=True):
                st.session_state.current_page = "📊 Statistics"
                st.rerun()
    
    with col2:
        st.header("📈 System Status")
        
        try:
            stats = st.session_state.kb.get_stats()
            
            # Status indicators
            if stats['total_documents'] > 0:
                st.success("✅ System Ready")
                st.info(f"📚 {stats['total_documents']} documents loaded")
                st.info(f"📄 {stats['total_chunks']} text chunks indexed")
            else:
                st.warning("⚠️ No documents uploaded yet")
                st.info("Upload some PDF documents to get started!")
                
        except Exception as e:
            st.error(f"❌ System Error: {str(e)}")

def show_upload_page():
    """Display the document upload page."""
    
    st.header("📤 Upload Documents")
    st.markdown("Upload PDF documents to add them to your knowledge base.")
    
    # File uploader
    uploaded_files = st.file_uploader(
        "Choose PDF files",
        type=['pdf'],
        accept_multiple_files=True,
        help="Select one or more PDF files to upload"
    )
    
    if uploaded_files:
        st.markdown(f"**Selected {len(uploaded_files)} file(s):**")
        
        # Process each uploaded file
        for uploaded_file in uploaded_files:
            with st.expander(f"📄 {uploaded_file.name}", expanded=True):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write(f"**File:** {uploaded_file.name}")
                    st.write(f"**Size:** {uploaded_file.size / 1024:.1f} KB")
                
                with col2:
                    if st.button(f"Process", key=f"process_{uploaded_file.name}"):
                        process_uploaded_file(uploaded_file)

def process_uploaded_file(uploaded_file):
    """Process an uploaded PDF file."""
    
    with st.spinner(f"Processing {uploaded_file.name}..."):
        try:
            # Save uploaded file temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                tmp_file.write(uploaded_file.read())
                tmp_file_path = tmp_file.name
            
            # Process the document
            result = st.session_state.kb.ingest_document(tmp_file_path, uploaded_file.name)
            
            # Clean up temporary file
            os.unlink(tmp_file_path)
            
            if result["status"] == "success":
                st.success(f"✅ Successfully processed {uploaded_file.name}")
                st.info(f"📊 Created {result['chunks_processed']} text chunks from {result['total_characters']} characters")
                
                # Show processing details
                with st.expander("Processing Details"):
                    st.json(result)
                    
            else:
                st.error(f"❌ Error processing {uploaded_file.name}: {result['error']}")
                
        except Exception as e:
            st.error(f"❌ Unexpected error: {str(e)}")
            # Clean up temporary file if it exists
            if 'tmp_file_path' in locals() and os.path.exists(tmp_file_path):
                os.unlink(tmp_file_path)

def show_chat_page():
    """Display the chat and query page."""
    
    st.header("💬 Chat & Query")
    st.markdown("Ask questions about your documents or any topic.")
    
    # Chat interface
    col1, col2 = st.columns([3, 1])
    
    with col1:
        # Display chat history
        st.subheader("Chat History")
        
        # Chat container
        chat_container = st.container()
        
        with chat_container:
            if st.session_state.chat_history:
                for i, chat in enumerate(st.session_state.chat_history):
                    # User message
                    with st.chat_message("user"):
                        st.write(chat['question'])
                    
                    # Assistant response
                    with st.chat_message("assistant"):
                        st.write(chat['answer'])
                        
                        # Show metadata
                        col_a, col_b, col_c = st.columns(3)
                        with col_a:
                            st.caption(f"Source: {chat['source']}")
                        with col_b:
                            st.caption(f"Confidence: {chat['confidence']}")
                        with col_c:
                            if chat.get('relevant_chunks_found', 0) > 0:
                                st.caption(f"Chunks: {chat['relevant_chunks_found']}")
            else:
                st.info("💡 Start a conversation by asking a question below!")
        
        # Query input
        st.markdown("---")
        
        # Use a form to handle the input properly
        with st.form("question_form", clear_on_submit=True):
            question = st.text_input(
                "Ask a question:",
                placeholder="What would you like to know about your documents?"
            )
            
            col_send, col_clear = st.columns([1, 1])
            
            with col_send:
                submitted = st.form_submit_button("🚀 Send", use_container_width=True)
                if submitted and question:
                    process_question(question)
            
            with col_clear:
                if st.form_submit_button("🗑️ Clear History", use_container_width=True):
                    st.session_state.chat_history = []
                    st.rerun()
    
    with col2:
        st.subheader("💡 Query Tips")
        
        st.markdown("""
        **Good questions:**
        - "What is the main topic of the document?"
        - "Summarize the key findings"
        - "What are the recommendations?"
        - "Explain the methodology used"
        
        **The system will:**
        - Search your documents first
        - Provide answers with confidence scores
        - Fall back to general knowledge if needed
        """)
        
        # Sample questions
        st.markdown("**Quick Questions:**")
        sample_questions = [
            "What is this document about?",
            "What are the key points?",
            "Summarize the content",
            "What are the main findings?"
        ]
        
        for q in sample_questions:
            if st.button(q, key=f"sample_{q}", use_container_width=True):
                process_question(q)

def process_question(question):
    """Process a user question."""
    
    with st.spinner("🤔 Thinking..."):
        try:
            result = st.session_state.kb.query(question)
            
            if "error" in result:
                st.error(f"❌ Error: {result['error']}")
            else:
                # Add to chat history
                chat_entry = {
                    'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'question': question,
                    'answer': result['answer'],
                    'source': result['source'],
                    'confidence': result['confidence'],
                    'relevant_chunks_found': result.get('relevant_chunks_found', 0)
                }
                
                st.session_state.chat_history.append(chat_entry)
                
                # Rerun to update the chat
                st.rerun()
                
        except Exception as e:
            st.error(f"❌ Unexpected error: {str(e)}")

def show_statistics_page():
    """Display system statistics."""
    
    st.header("📊 System Statistics")
    
    try:
        stats = st.session_state.kb.get_stats()
        documents = st.session_state.kb.list_documents()
        
        # Overview metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("📚 Total Documents", stats['total_documents'])
        
        with col2:
            st.metric("📄 Text Chunks", stats['total_chunks'])
        
        with col3:
            st.metric("🔢 Embedding Dimension", stats['embedding_dimension'])
        
        with col4:
            st.metric("💾 Database Size", stats['database_size'])
        
        st.markdown("---")
        
        # Document list
        if documents:
            st.subheader("📋 Document List")
            
            # Create a DataFrame for better display
            doc_data = []
            for i, doc in enumerate(documents, 1):
                doc_data.append({
                    "No.": i,
                    "Document Name": doc,
                    "Status": "✅ Processed"
                })
            
            df = pd.DataFrame(doc_data)
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("📭 No documents uploaded yet")
        
        # Chat statistics
        if st.session_state.chat_history:
            st.markdown("---")
            st.subheader("💬 Chat Statistics")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Total Queries", len(st.session_state.chat_history))
            
            with col2:
                knowledge_base_answers = sum(1 for chat in st.session_state.chat_history 
                                           if chat['source'] == 'knowledge_base')
                st.metric("Knowledge Base Answers", knowledge_base_answers)
            
            # Recent queries
            st.subheader("🕒 Recent Queries")
            recent_queries = st.session_state.chat_history[-5:]  # Last 5 queries
            
            for chat in reversed(recent_queries):
                with st.expander(f"Q: {chat['question'][:50]}..." if len(chat['question']) > 50 else f"Q: {chat['question']}"):
                    st.write(f"**Answer:** {chat['answer'][:200]}..." if len(chat['answer']) > 200 else chat['answer'])
                    st.write(f"**Source:** {chat['source']} | **Confidence:** {chat['confidence']} | **Time:** {chat['timestamp']}")
        
    except Exception as e:
        st.error(f"❌ Error loading statistics: {str(e)}")

def show_help_page():
    """Display the help page."""
    
    st.header("📖 Help & Documentation")
    
    tab1, tab2, tab3, tab4 = st.tabs(["🚀 Getting Started", "📤 Uploading", "💬 Querying", "⚙️ Configuration"])
    
    with tab1:
        st.markdown("""
        ## Getting Started
        
        Welcome to the Intelligent Document Retrieval System! Here's how to get started:
        
        ### Step 1: Upload Documents
        1. Go to the **Upload Documents** page
        2. Select one or more PDF files
        3. Click **Process** to add them to your knowledge base
        
        ### Step 2: Ask Questions
        1. Go to the **Chat & Query** page
        2. Type your question in the input field
        3. Click **Send** to get an answer
        
        ### Step 3: View Results
        - Answers are sourced from your documents when possible
        - The system shows confidence levels and source information
        - Fallback answers use general AI knowledge
        """)
    
    with tab2:
        st.markdown("""
        ## Uploading Documents
        
        ### Supported Formats
        - **PDF files only** (text-based, not scanned images)
        - Multiple files can be uploaded at once
        
        ### Processing
        - Documents are automatically chunked into smaller sections
        - Vector embeddings are generated for semantic search
        - All data is stored locally in the vector database
        
        ### Tips
        - Ensure PDFs contain extractable text
        - Larger documents may take longer to process
        - Document names should be descriptive
        """)
    
    with tab3:
        st.markdown("""
        ## Querying Documents
        
        ### Question Types
        - **Factual questions**: "What is the main topic?"
        - **Summarization**: "Summarize the key findings"
        - **Analysis**: "What are the recommendations?"
        - **Comparison**: "How do these approaches differ?"
        
        ### Answer Sources
        - **Knowledge Base**: Answers from your documents (high confidence)
        - **LLM Fallback**: General AI knowledge (low confidence)
        
        ### Tips for Better Results
        - Be specific in your questions
        - Use keywords from your documents
        - Ask follow-up questions for clarification
        """)
    
    with tab4:
        st.markdown("""
        ## Configuration
        
        ### System Settings
        The system uses the following configuration:
        
        - **Embedding Model**: all-MiniLM-L6-v2 (384 dimensions)
        - **Chunk Size**: 500 characters with 50 character overlap
        - **Similarity Threshold**: 0.3 (lower = more results)
        - **LLM Model**: GPT-3.5-turbo via OpenRouter
        
        ### API Configuration
        - OpenRouter API key is configured in the `.env` file
        - Internet connection required for LLM responses
        
        ### Troubleshooting
        - **No answers found**: Try lowering similarity threshold
        - **API errors**: Check your OpenRouter API key
        - **Memory issues**: Process smaller documents
        """)

if __name__ == "__main__":
    main()