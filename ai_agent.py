"""
AI Agent implementation that combines Large Language Models with tools.

This demonstrates the core concept: AI Agent = LLM + Tools
"""

import json
import os
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv
import openai
from tools import ToolManager

# Load environment variables
load_dotenv()


class AIAgent:
    """
    AI Agent that combines a Large Language Model with tools.
    
    The agent can intelligently decide which tools to use based on user queries
    and provide comprehensive responses using both its knowledge and tool results.
    """
    
    def __init__(self, provider: str = "openai", model: str = None):
        """
        Initialize the AI Agent.
        
        Args:
            provider: "openai" or "ollama"
            model: Model name (optional, uses defaults)
        """
        self.provider = provider
        self.model = model or self._get_default_model()
        self.tool_manager = ToolManager()
        self.conversation_history = []
        
        # Initialize the LLM client
        if provider == "openai":
            self.client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        elif provider == "ollama":
            try:
                import ollama
                self.client = ollama.Client()
            except ImportError:
                raise ImportError("Please install ollama package: pip install ollama")
        else:
            raise ValueError(f"Unsupported provider: {provider}")
    
    def _get_default_model(self) -> str:
        """Get default model based on provider."""
        if self.provider == "openai":
            return "gpt-3.5-turbo"
        elif self.provider == "ollama":
            return "llama3.2:3b"
        return "gpt-3.5-turbo"
    
    def _create_system_message(self) -> str:
        """Create the system message that defines the agent's behavior."""
        available_tools = self.tool_manager.get_available_tools()
        
        return f"""You are an intelligent AI agent with access to tools that extend your capabilities.

Your role is to:
1. Understand user queries and determine if tools are needed
2. Use available tools when necessary to get current information or perform actions
3. Provide comprehensive and helpful responses based on your knowledge and tool results

Available tools: {', '.join(available_tools)}

When you need to use a tool, call the appropriate function. You can use multiple tools if needed.
Always provide clear, helpful responses and explain your reasoning when using tools.

Key principle: You are a Large Language Model enhanced with tools to become a truly capable AI agent."""
    
    def _should_use_tools(self, query: str) -> bool:
        """Improved heuristic to determine if tools might be needed."""
        query_lower = query.lower()
        
        # Weather keywords
        weather_keywords = ['weather', 'temperature', 'forecast', 'rain', 'sunny', 'cloudy', 'hot', 'cold']
        
        # Math keywords
        math_keywords = ['calculate', 'math', 'compute', 'multiply', 'divide', 'add', 'subtract']
        math_operators = ['+', '-', '*', '/', '=', 'plus', 'minus', 'times', 'divided']
        
        # Time keywords
        time_keywords = ['time', 'date', 'when', 'today', 'now', 'current', 'clock']
        
        # Search keywords
        search_keywords = ['search', 'find', 'look up', 'google', 'what is', 'who is', 'latest']
        
        # Check for any matching keywords
        if any(keyword in query_lower for keyword in weather_keywords):
            return True
        if any(keyword in query_lower for keyword in math_keywords):
            return True
        if any(operator in query_lower for operator in math_operators):
            return True
        if any(keyword in query_lower for keyword in time_keywords):
            return True
        if any(keyword in query_lower for keyword in search_keywords):
            return True
        
        # Check for numbers (might indicate calculation)
        import re
        if re.search(r'\d+(?:\.\d+)?\s*[+\-*/]\s*\d+', query):
            return True
        
        return False
    
    def chat(self, message: str) -> str:
        """
        Chat with the AI agent.
        
        Args:
            message: User's message/query
            
        Returns:
            Agent's response
        """
        # Add user message to conversation history
        self.conversation_history.append({"role": "user", "content": message})
        
        try:
            if self.provider == "openai":
                return self._chat_openai(message)
            elif self.provider == "ollama":
                return self._chat_ollama(message)
        except Exception as e:
            return f"Error processing your request: {str(e)}"
    
    def _chat_openai(self, message: str) -> str:
        """Handle chat using OpenAI API."""
        messages = [
            {"role": "system", "content": self._create_system_message()},
            *self.conversation_history
        ]
        
        # First, try with tools if they might be needed
        if self._should_use_tools(message):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    tools=self.tool_manager.get_tool_schemas(),
                    tool_choice="auto"
                )
                
                assistant_message = response.choices[0].message
                
                # Check if the model wants to use tools
                if assistant_message.tool_calls:
                    return self._handle_tool_calls_openai(assistant_message, messages)
                else:
                    # No tools needed, return the response
                    response_content = assistant_message.content
                    self.conversation_history.append({"role": "assistant", "content": response_content})
                    return response_content
                    
            except Exception as e:
                # Fallback to regular chat without tools
                print(f"Tool usage failed, falling back to regular chat: {e}")
        
        # Regular chat without tools
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages
        )
        
        response_content = response.choices[0].message.content
        self.conversation_history.append({"role": "assistant", "content": response_content})
        return response_content
    
    def _handle_tool_calls_openai(self, assistant_message, messages: List[Dict]) -> str:
        """Handle tool calls for OpenAI."""
        # Add the assistant's message with tool calls to conversation
        messages.append({
            "role": "assistant",
            "content": assistant_message.content,
            "tool_calls": [
                {
                    "id": call.id,
                    "type": call.type,
                    "function": {
                        "name": call.function.name,
                        "arguments": call.function.arguments
                    }
                } for call in assistant_message.tool_calls
            ]
        })
        
        # Execute each tool call
        for tool_call in assistant_message.tool_calls:
            function_name = tool_call.function.name
            function_args = json.loads(tool_call.function.arguments)
            
            # Execute the tool
            tool_result = self.tool_manager.execute_tool(function_name, **function_args)
            
            # Add tool result to messages
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": tool_result
            })
        
        # Get final response with tool results
        final_response = self.client.chat.completions.create(
            model=self.model,
            messages=messages
        )
        
        response_content = final_response.choices[0].message.content
        
        # Update conversation history
        self.conversation_history.append({
            "role": "assistant", 
            "content": response_content
        })
        
        return response_content
    
    def _chat_ollama(self, message: str) -> str:
        """Handle chat using Ollama with improved tool calling."""
        # Check if tools might be needed and try to execute them
        if self._should_use_tools(message):
            # Try to determine which tool to use based on the message
            tool_result = self._execute_tools_for_ollama(message)
            if tool_result:
                # Create a prompt that includes the tool result
                system_prompt = self._create_system_message()
                full_prompt = f"""{system_prompt}

User: {message}

Tool Result: {tool_result}

Based on the tool result above, provide a comprehensive response to the user's question."""
                
                try:
                    response = self.client.generate(
                        model=self.model,
                        prompt=full_prompt,
                        stream=False
                    )
                    
                    response_content = f"I used the appropriate tool to get this information:\n\n{tool_result}\n\n{response['response']}"
                    self.conversation_history.append({"role": "assistant", "content": response_content})
                    return response_content
                    
                except Exception as e:
                    return f"Error with Ollama: {str(e)}. Make sure Ollama is running and the model '{self.model}' is available."
        
        # Regular chat without tools
        system_prompt = self._create_system_message()
        full_prompt = f"{system_prompt}\n\nUser: {message}\nAssistant:"
        
        try:
            response = self.client.generate(
                model=self.model,
                prompt=full_prompt,
                stream=False
            )
            
            response_content = response['response']
            self.conversation_history.append({"role": "assistant", "content": response_content})
            return response_content
            
        except Exception as e:
            return f"Error with Ollama: {str(e)}. Make sure Ollama is running and the model '{self.model}' is available."
    
    def _execute_tools_for_ollama(self, message: str) -> str:
        """Execute tools for Ollama based on message content."""
        message_lower = message.lower()
        
        # Weather queries
        if "weather" in message_lower or "temperature" in message_lower:
            # Try to extract location
            import re
            location_match = re.search(r'weather.*?in\s+([^?]+)', message_lower)
            if location_match:
                location = location_match.group(1).strip()
                return self.tool_manager.execute_tool('get_weather', location=location)
            else:
                return self.tool_manager.execute_tool('get_weather', location="current location")
        
        # Math/calculation queries
        elif any(op in message for op in ['+', '-', '*', '/', 'calculate', 'math', 'compute']):
            # Try to extract mathematical expression
            import re
            # Look for mathematical expressions
            math_pattern = r'(\d+(?:\.\d+)?\s*[+\-*/]\s*\d+(?:\.\d+)?(?:\s*[+\-*/]\s*\d+(?:\.\d+)?)*)'
            match = re.search(math_pattern, message)
            if match:
                expression = match.group(1).strip()
                return self.tool_manager.execute_tool('calculate', expression=expression)
            else:
                # Look for specific numbers and operations in the message
                numbers = re.findall(r'\d+(?:\.\d+)?', message)
                if len(numbers) >= 2:
                    # Simple heuristic for basic operations
                    if 'multiply' in message_lower or '*' in message:
                        expr = f"{numbers[0]} * {numbers[1]}"
                        if len(numbers) > 2:
                            expr += f" + {numbers[2]}"  # Handle "multiply X by Y plus Z"
                        return self.tool_manager.execute_tool('calculate', expression=expr)
        
        # Time queries
        elif "time" in message_lower or "date" in message_lower or "when" in message_lower:
            return self.tool_manager.execute_tool('get_time')
        
        # Web search queries
        elif "search" in message_lower or "find" in message_lower or "look up" in message_lower:
            # Extract search query
            search_terms = message.replace("search for", "").replace("find", "").replace("look up", "").strip()
            return self.tool_manager.execute_tool('web_search', query=search_terms)
        
        return None
    
    def clear_history(self):
        """Clear the conversation history."""
        self.conversation_history = []
    
    def get_available_tools(self) -> List[str]:
        """Get list of available tools."""
        return self.tool_manager.get_available_tools()
    
    def add_tool(self, tool_name: str, tool_instance):
        """Add a custom tool to the agent."""
        self.tool_manager.tools[tool_name] = tool_instance


def main():
    """Main function to demonstrate the AI agent."""
    print("AI Agent Demo")
    print("=============")
    print("This demonstrates how an AI Agent works: LLM + Tools")
    print("The agent can use tools like weather lookup, calculator, etc.")
    print("\nType 'quit' to exit, 'clear' to clear history, 'tools' to see available tools")
    print("\nTry asking:")
    print("- What's the weather in London?")
    print("- Calculate 25 * 37 + 15")
    print("- What time is it?")
    print()
    
    # Initialize agent (you can change provider to "ollama" if you have it set up)
    agent = AIAgent(provider="openai")
    
    while True:
        try:
            user_input = input("\nYou: ").strip()
            
            if user_input.lower() == 'quit':
                break
            elif user_input.lower() == 'clear':
                agent.clear_history()
                print("Conversation history cleared.")
                continue
            elif user_input.lower() == 'tools':
                tools = agent.get_available_tools()
                print(f"Available tools: {', '.join(tools)}")
                continue
            elif not user_input:
                continue
            
            print("\nAgent:", end=" ")
            response = agent.chat(user_input)
            print(response)
            
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}")


if __name__ == "__main__":
    main()
