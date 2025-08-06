"""
Tools module for the AI Agent.
Each tool is a function that the AI agent can call to perform specific tasks.
"""

import json
import requests
from datetime import datetime
from typing import Dict, Any
import os


class WeatherTool:
    """Tool for getting current weather information."""
    
    def __init__(self):
        self.api_key = os.getenv('WEATHER_API_KEY')
        self.base_url = "http://api.openweathermap.org/data/2.5/weather"
    
    def get_schema(self) -> Dict[str, Any]:
        """Return the function schema for the AI model."""
        return {
            "type": "function",
            "function": {
                "name": "get_weather",
                "description": "Get current weather information for a specific location",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "location": {
                            "type": "string",
                            "description": "The city name or location to get weather for"
                        }
                    },
                    "required": ["location"]
                }
            }
        }
    
    def execute(self, location: str) -> str:
        """Execute the weather tool."""
        try:
            if not self.api_key:
                return "Weather API key not configured. Please set WEATHER_API_KEY in your .env file."
            
            params = {
                'q': location,
                'appid': self.api_key,
                'units': 'metric'
            }
            
            response = requests.get(self.base_url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                weather = data['weather'][0]
                main = data['main']
                
                result = f"Weather in {data['name']}, {data['sys']['country']}:\n"
                result += f"Temperature: {main['temp']}°C (feels like {main['feels_like']}°C)\n"
                result += f"Condition: {weather['description'].title()}\n"
                result += f"Humidity: {main['humidity']}%\n"
                result += f"Pressure: {main['pressure']} hPa"
                
                return result
            else:
                return f"Could not get weather data for {location}. Please check the location name."
                
        except Exception as e:
            return f"Error getting weather data: {str(e)}"


class CalculatorTool:
    """Tool for performing mathematical calculations."""
    
    def get_schema(self) -> Dict[str, Any]:
        """Return the function schema for the AI model."""
        return {
            "type": "function",
            "function": {
                "name": "calculate",
                "description": "Perform mathematical calculations. Supports basic arithmetic operations.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "expression": {
                            "type": "string",
                            "description": "Mathematical expression to evaluate (e.g., '25 * 37 + 15')"
                        }
                    },
                    "required": ["expression"]
                }
            }
        }
    
    def execute(self, expression: str) -> str:
        """Execute the calculator tool."""
        try:
            # Basic safety check - only allow specific characters
            allowed_chars = set('0123456789+-*/()., ')
            if not all(c in allowed_chars for c in expression):
                return "Invalid expression. Only numbers and basic operators (+, -, *, /, parentheses) are allowed."
            
            result = eval(expression)
            return f"The result of {expression} is {result}"
            
        except Exception as e:
            return f"Error calculating '{expression}': {str(e)}"


class WebSearchTool:
    """Tool for searching the web (simplified implementation)."""
    
    def get_schema(self) -> Dict[str, Any]:
        """Return the function schema for the AI model."""
        return {
            "type": "function",
            "function": {
                "name": "web_search",
                "description": "Search the web for current information",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Search query to look up on the web"
                        }
                    },
                    "required": ["query"]
                }
            }
        }
    
    def execute(self, query: str) -> str:
        """Execute the web search tool (simplified implementation)."""
        # Note: This is a simplified implementation
        # In a real application, you would integrate with a search API
        return f"Web search for '{query}' would be performed here. This is a simplified implementation. " \
               f"To implement actual web search, integrate with services like Google Custom Search API or Bing Search API."


class TimeTool:
    """Tool for getting current date and time information."""
    
    def get_schema(self) -> Dict[str, Any]:
        """Return the function schema for the AI model."""
        return {
            "type": "function",
            "function": {
                "name": "get_time",
                "description": "Get current date and time information",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "timezone": {
                            "type": "string",
                            "description": "Timezone (optional, defaults to local time)"
                        }
                    },
                    "required": []
                }
            }
        }
    
    def execute(self, timezone: str = None) -> str:
        """Execute the time tool."""
        try:
            now = datetime.now()
            
            result = f"Current date and time: {now.strftime('%Y-%m-%d %H:%M:%S')}\n"
            result += f"Day of week: {now.strftime('%A')}\n"
            result += f"Month: {now.strftime('%B')}"
            
            if timezone:
                result += f"\nNote: Timezone '{timezone}' was requested but this implementation shows local time."
            
            return result
            
        except Exception as e:
            return f"Error getting time information: {str(e)}"


class ToolManager:
    """Manages all available tools for the AI agent."""
    
    def __init__(self):
        self.tools = {
            'get_weather': WeatherTool(),
            'calculate': CalculatorTool(),
            'web_search': WebSearchTool(),
            'get_time': TimeTool()
        }
    
    def get_tool_schemas(self):
        """Get schemas for all tools."""
        return [tool.get_schema() for tool in self.tools.values()]
    
    def execute_tool(self, tool_name: str, **kwargs) -> str:
        """Execute a specific tool with given parameters."""
        if tool_name in self.tools:
            return self.tools[tool_name].execute(**kwargs)
        else:
            return f"Unknown tool: {tool_name}"
    
    def get_available_tools(self) -> list:
        """Get list of available tool names."""
        return list(self.tools.keys())
