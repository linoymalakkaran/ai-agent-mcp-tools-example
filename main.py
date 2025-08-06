"""
Main entry point for the AI Agent application.
"""

from ai_agent import AIAgent
from tools import ToolManager
import os
from dotenv import load_dotenv

def main():
    """Main function to run the AI Agent."""
    load_dotenv()
    
    print("AI Agent Application")
    print("===================")
    print("Based on the concept: AI Agent = Large Language Model + Tools")
    print()
    
    # Check if API keys are set
    if not os.getenv('OPENAI_API_KEY'):
        print("Warning: OPENAI_API_KEY not found in environment variables.")
        print("Please create a .env file with your API key or set it as an environment variable.")
        print("You can still try the Ollama provider if you have it installed.")
        print()
    
    # Choose provider
    print("Choose your AI provider:")
    print("1. OpenAI (requires API key)")
    print("2. Ollama (requires local installation)")
    
    while True:
        choice = input("\nEnter choice (1 or 2): ").strip()
        if choice == "1":
            provider = "openai"
            model = "gpt-3.5-turbo"
            break
        elif choice == "2":
            provider = "ollama"
            model = input("Enter Ollama model name (e.g., llama3.2:3b, llama3.2:1b): ").strip() or "llama3.2:3b"
            break
        else:
            print("Invalid choice. Please enter 1 or 2.")
    
    try:
        # Initialize the AI agent
        print(f"\nInitializing AI Agent with {provider}...")
        agent = AIAgent(provider=provider, model=model)
        
        print(f"Agent initialized successfully!")
        print(f"Available tools: {', '.join(agent.get_available_tools())}")
        print("\nYou can now chat with the AI agent. It will use tools when needed.")
        print("Try asking about weather, calculations, or current time!")
        print("\nCommands:")
        print("- 'quit' or 'exit' to stop")
        print("- 'clear' to clear conversation history")
        print("- 'tools' to see available tools")
        print("- 'help' for example queries")
        
        # Main chat loop
        while True:
            try:
                user_input = input("\n🧑 You: ").strip()
                
                if user_input.lower() in ['quit', 'exit']:
                    print("Goodbye! 👋")
                    break
                    
                elif user_input.lower() == 'clear':
                    agent.clear_history()
                    print("🗑️ Conversation history cleared.")
                    continue
                    
                elif user_input.lower() == 'tools':
                    tools = agent.get_available_tools()
                    print(f"🔧 Available tools: {', '.join(tools)}")
                    continue
                    
                elif user_input.lower() == 'help':
                    print("💡 Try these example queries:")
                    print("   • What's the weather in San Francisco?")
                    print("   • Calculate 25 * 37 + 15")
                    print("   • What time is it?")
                    print("   • Search for the latest AI news")
                    continue
                    
                elif not user_input:
                    continue
                
                # Get response from agent
                print("🤖 Agent: ", end="")
                response = agent.chat(user_input)
                print(response)
                
            except KeyboardInterrupt:
                print("\n\nGoodbye! 👋")
                break
                
    except Exception as e:
        print(f"Error initializing agent: {e}")
        print("Please check your configuration and try again.")


if __name__ == "__main__":
    main()
