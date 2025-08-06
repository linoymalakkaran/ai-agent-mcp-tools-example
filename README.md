# AI Agent Project

A Python implementation of an AI agent that demonstrates how Large Language Models work with tools to create intelligent agents.

## Core Concept
**AI Agent = Large Language Model + Tools**

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Launch the web interface:**
   ```bash
   streamlit run streamlit_app.py
   ```

3. **Or use the command line:**
   ```bash
   python main.py
   ```

## Features

- **Multiple LLM Support**: Works with OpenAI API and local models via Ollama
- **Calculator Tool**: Perform mathematical calculations
- **Time Tool**: Get current date and time information
- **Weather Tool**: Get current weather information (requires API key)
- **Web Search Tool**: Search for information (simplified implementation)
- **Clean Web Interface**: Easy-to-use Streamlit UI
- **Command Line Interface**: Terminal-based interaction

## Usage Examples

- "What time is it?"
- "Calculate 25 * 37 + 15"
- "What's the weather in London?" (needs weather API key)

## Setup for Local Models (Ollama)

If you want to use local models instead of OpenAI:

1. Install Ollama from https://ollama.ai
2. Pull a model: `ollama pull llama3.2:3b`
3. Run the agent and select "Ollama" as provider

## Files

- `ai_agent.py` - Main AI agent implementation
- `tools.py` - Tool implementations (calculator, time, weather, etc.)
- `main.py` - Command line interface
- `streamlit_app.py` - Web interface
- `launch_ui.py` - Easy launcher for web interface
- `requirements.txt` - Python dependencies
- `.env.example` - Environment variables template
# ai-agent-mcp-tools-example
