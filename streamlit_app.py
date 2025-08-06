"""
Streamlit UI for the AI Agent application.
Provides a web interface for interacting with the AI agent.
"""

import streamlit as st
import os
from dotenv import load_dotenv
from ai_agent import AIAgent
from tools import ToolManager
import time

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="AI Agent Chat",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
        display: flex;
        align-items: flex-start;
    }
    .user-message {
        background-color: #e3f2fd;
        border-left: 4px solid #2196f3;
    }
    .agent-message {
        background-color: #f3e5f5;
        border-left: 4px solid #9c27b0;
    }
    .tool-usage {
        background-color: #fff3e0;
        border-left: 4px solid #ff9800;
        font-style: italic;
        margin: 0.5rem 0;
    }
    .stButton > button {
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables."""
    if 'agent' not in st.session_state:
        st.session_state.agent = None
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    if 'provider' not in st.session_state:
        st.session_state.provider = 'ollama'  # Default to ollama
    if 'model' not in st.session_state:
        st.session_state.model = 'llama3.2:3b'  # Default to llama3.2:3b
    if 'auto_initialized' not in st.session_state:
        st.session_state.auto_initialized = False

def create_agent(provider, model):
    """Create and initialize the AI agent."""
    try:
        agent = AIAgent(provider=provider, model=model)
        return agent, None
    except Exception as e:
        return None, str(e)

def display_message(role, content, is_tool_usage=False):
    """Display a chat message with proper styling."""
    if is_tool_usage:
        st.markdown(f"""
        <div class="chat-message tool-usage">
            <div>🔧 <strong>Tool Usage:</strong> {content}</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        icon = "🧑" if role == "user" else "🤖"
        css_class = "user-message" if role == "user" else "agent-message"
        
        st.markdown(f"""
        <div class="chat-message {css_class}">
            <div style="margin-right: 1rem; font-size: 1.2rem;">{icon}</div>
            <div><strong>{role.title()}:</strong> {content}</div>
        </div>
        """, unsafe_allow_html=True)

def main():
    """Main Streamlit application."""
    initialize_session_state()
    
    # Auto-initialize agent with default settings
    if not st.session_state.auto_initialized and not st.session_state.agent:
        with st.spinner("🚀 Auto-initializing AI Agent with llama3.2:3b..."):
            agent, error = create_agent(st.session_state.provider, st.session_state.model)
            if agent:
                st.session_state.agent = agent
                st.session_state.auto_initialized = True
                st.success("✅ Agent auto-initialized successfully!")
            else:
                st.error(f"❌ Auto-initialization failed: {error}")
                st.info("You can manually initialize the agent using the sidebar.")
        st.rerun()
    
    # Header
    st.markdown('<div class="main-header">🤖 AI Agent Chat</div>', unsafe_allow_html=True)
    st.markdown("**An intelligent AI agent that uses tools to answer your questions**")
    st.markdown("---")
    
    # Sidebar configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Provider selection
        provider = st.selectbox(
            "Choose AI Provider:",
            options=["ollama", "openai"],
            index=0 if st.session_state.provider == "ollama" else 1,
            help="Select Ollama for local models or OpenAI for cloud-based models"
        )
        
        # Model selection based on provider
        if provider == "openai":
            model = st.selectbox(
                "OpenAI Model:",
                options=["gpt-3.5-turbo", "gpt-4", "gpt-4-turbo"],
                index=0,
                help="Choose the OpenAI model to use"
            )
            
            # API key check
            api_key = os.getenv('OPENAI_API_KEY')
            if not api_key:
                st.warning("⚠️ OPENAI_API_KEY not found in environment variables!")
                st.info("Please set your API key in a .env file")
        
        else:  # ollama
            # Available Ollama models from your local installation
            ollama_models = [
                "llama3.2:3b",
                "llama3.2:1b", 
                "gemma3:12b-it-qat",
                "mxbai-embed-large:latest"
            ]
            
            model = st.selectbox(
                "Ollama Model:",
                options=ollama_models,
                index=0,  # Default to llama3.2:3b
                help="Choose from your available Ollama models"
            )
            
            st.info("🔧 Make sure Ollama is running locally")
        
        # Initialize/Update agent button
        if st.button("🔄 Initialize Agent"):
            with st.spinner("Initializing AI Agent..."):
                agent, error = create_agent(provider, model)
                if agent:
                    st.session_state.agent = agent
                    st.session_state.provider = provider
                    st.session_state.model = model
                    st.success(f"✅ Agent initialized with {provider} ({model})")
                else:
                    st.error(f"❌ Failed to initialize agent: {error}")
        
        # Agent status
        if st.session_state.agent:
            st.success(f"🟢 Agent Active: {st.session_state.provider} ({st.session_state.model})")
            
            # Available tools
            tools = st.session_state.agent.get_available_tools()
            st.subheader("🔧 Available Tools")
            for tool in tools:
                st.text(f"• {tool}")
        else:
            st.warning("🔴 No agent initialized")
        
        # Clear conversation
        if st.button("🗑️ Clear Conversation"):
            st.session_state.messages = []
            if st.session_state.agent:
                st.session_state.agent.clear_history()
            st.rerun()
        
        # Example queries
        st.subheader("💡 Example Queries")
        example_queries = [
            "What's the weather in San Francisco?",
            "Calculate 25 * 37 + 15",
            "What time is it?",
            "Search for latest AI news"
        ]
        
        for query in example_queries:
            if st.button(f"📝 {query}", key=f"example_{hash(query)}"):
                if st.session_state.agent:
                    st.session_state.messages.append({"role": "user", "content": query})
                    st.rerun()
    
    # Main chat interface
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.subheader("💬 Chat")
        
        # Display conversation history
        if st.session_state.messages:
            for message in st.session_state.messages:
                display_message(message["role"], message["content"])
        else:
            st.info("👋 Welcome! Start a conversation with the AI agent.")
            st.markdown("**The agent can help with:**")
            st.markdown("• Weather information")
            st.markdown("• Mathematical calculations")  
            st.markdown("• Current time")
            st.markdown("• Web searches (simplified)")
        
        # Chat input
        if st.session_state.agent:
            user_input = st.chat_input("Type your message here...")
            
            if user_input:
                # Add user message
                st.session_state.messages.append({"role": "user", "content": user_input})
                
                # Get agent response
                with st.spinner("🤖 Agent is thinking..."):
                    try:
                        response = st.session_state.agent.chat(user_input)
                        st.session_state.messages.append({"role": "agent", "content": response})
                    except Exception as e:
                        error_msg = f"Error: {str(e)}"
                        st.session_state.messages.append({"role": "agent", "content": error_msg})
                
                st.rerun()
        else:
            st.warning("Please initialize an agent first using the sidebar.")
    
    with col2:
        st.subheader("📊 Agent Info")
        
        if st.session_state.agent:
            st.metric("Provider", st.session_state.provider.upper())
            st.metric("Model", st.session_state.model)
            st.metric("Messages", len(st.session_state.messages))
            
            # Agent architecture explanation
            st.subheader("🏗️ How It Works")
            st.markdown("""
            **AI Agent = LLM + Tools**
            
            1. 📝 Receives user query
            2. 🧠 Analyzes what's needed
            3. 🔧 Selects appropriate tools
            4. ⚡ Executes tool functions
            5. 📤 Combines results in response
            """)
        else:
            st.info("Initialize an agent to see details here.")

if __name__ == "__main__":
    main()
