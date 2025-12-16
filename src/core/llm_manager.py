"""
LLM Manager for JARVIS.
Handles Ollama + Qwen integration for local reasoning.
NO frameworks - pure Python custom implementation.
"""

import json
import requests
from typing import Dict, Any, List, Optional, Callable
from datetime import datetime

from ..utils.logger import logger
from ..utils.config_loader import get_config


class Tool:
    """Represents a callable tool/function."""

    def __init__(
        self,
        name: str,
        description: str,
        parameters: Dict[str, Any],
        function: Callable,
    ):
        """
        Initialize tool.

        Args:
            name: Tool name
            description: Tool description for LLM
            parameters: JSON schema of parameters
            function: Callable function to execute
        """
        self.name = name
        self.description = description
        self.parameters = parameters
        self.function = function

    def to_dict(self) -> Dict[str, Any]:
        """Convert tool to dict for LLM prompt."""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters,
        }


class LLMManager:
    """Manages local LLM (Ollama + Qwen) for reasoning and tool calling."""

    def __init__(self):
        """Initialize LLM manager."""
        self.config = get_config()
        self.base_url = self.config.get("llm.base_url", "http://localhost:11434")
        self.model = self.config.get("llm.model", "qwen3:4b")
        self.temperature = self.config.get("llm.temperature", 0.7)
        self.max_tokens = self.config.get("llm.max_tokens", 2048)
        self.context_window = self.config.get("llm.context_window", 8192)

        # Tool registry
        self.tools: Dict[str, Tool] = {}

        # Conversation context
        self.conversation_history: List[Dict[str, str]] = []

        logger.info(f"LLM Manager initialized with model: {self.model}")

    def register_tool(
        self,
        name: str,
        description: str,
        parameters: Dict[str, Any],
        function: Callable,
    ) -> None:
        """
        Register a tool that LLM can call.

        Args:
            name: Tool name
            description: What the tool does
            parameters: JSON schema for parameters
            function: Function to execute

        Example:
            llm.register_tool(
                name="open_app",
                description="Opens an application on the PC",
                parameters={"app_name": {"type": "string", "required": True}},
                function=automation.open_application
            )
        """
        tool = Tool(name, description, parameters, function)
        self.tools[name] = tool
        logger.debug(f"Registered tool: {name}")

    def _build_system_prompt(self) -> str:
        """Build system prompt with available tools."""
        system_prompt = f"""You are JARVIS, an intelligent AI assistant running locally on the user's PC.

Current date and time: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

You can control the PC, send messages, manage calendar, and help with productivity.

AVAILABLE TOOLS:
"""
        if self.tools:
            for tool in self.tools.values():
                system_prompt += f"\n- {tool.name}: {tool.description}\n"
                system_prompt += (
                    f"  Parameters: {json.dumps(tool.parameters, indent=2)}\n"
                )
        else:
            system_prompt += "\nNo tools currently available.\n"

        system_prompt += """
RESPONSE FORMAT:
When you need to use a tool, respond with JSON in this exact format:
{
  "thought": "your reasoning",
  "action": "tool_name",
  "action_input": {"param1": "value1", "param2": "value2"}
}

When responding to the user without using a tool, respond naturally in plain text.

GUIDELINES:
- Be concise and direct
- Use tools when needed to complete tasks
- Confirm before taking destructive actions
- If uncertain, ask for clarification
"""
        return system_prompt

    def chat(
        self,
        user_message: str,
        use_tools: bool = True,
        max_iterations: int = 5,
    ) -> Dict[str, Any]:
        """
        Send message to LLM and handle tool calling.

        Args:
            user_message: User's message
            use_tools: Whether to allow tool calling
            max_iterations: Max tool calling iterations

        Returns:
            Dict with response, tool calls, and metadata
        """
        logger.info(f"User: {user_message}")

        # Add user message to history
        self.conversation_history.append({"role": "user", "content": user_message})

        # Limit conversation history
        if len(self.conversation_history) > 20:
            self.conversation_history = self.conversation_history[-20:]

        result = {
            "response": "",
            "tool_calls": [],
            "iterations": 0,
            "success": True,
            "error": None,
        }

        iteration = 0
        while iteration < max_iterations:
            iteration += 1
            result["iterations"] = iteration

            # Generate response
            try:
                llm_response = self._generate(self.conversation_history)
            except Exception as e:
                logger.error(f"LLM generation error: {e}")
                result["success"] = False
                result["error"] = str(e)
                result["response"] = "I encountered an error processing your request."
                return result

            # Check if response is a tool call
            if use_tools and self._is_tool_call(llm_response):
                tool_call = self._parse_tool_call(llm_response)

                if tool_call and tool_call["action"] in self.tools:
                    # Execute tool
                    tool_result = self._execute_tool(
                        tool_call["action"], tool_call["action_input"]
                    )

                    result["tool_calls"].append(
                        {
                            "tool": tool_call["action"],
                            "input": tool_call["action_input"],
                            "output": tool_result,
                        }
                    )

                    # Add tool result to conversation
                    self.conversation_history.append(
                        {
                            "role": "assistant",
                            "content": f"Used tool: {tool_call['action']}",
                        }
                    )
                    self.conversation_history.append(
                        {
                            "role": "system",
                            "content": f"Tool result: {json.dumps(tool_result)}",
                        }
                    )

                    # Continue to get final response
                    continue
                else:
                    # Invalid tool call
                    result["response"] = llm_response
                    break
            else:
                # Regular response
                result["response"] = llm_response
                self.conversation_history.append(
                    {"role": "assistant", "content": llm_response}
                )
                break

        logger.info(f"JARVIS: {result['response']}")
        return result

    def _generate(self, messages: List[Dict[str, str]]) -> str:
        """
        Generate response from Ollama.

        Args:
            messages: Conversation history

        Returns:
            Generated text
        """
        # Build prompt from messages
        system_prompt = self._build_system_prompt()

        prompt = system_prompt + "\n\nCONVERSATION:\n"
        for msg in messages:
            role = msg["role"].upper()
            content = msg["content"]
            prompt += f"{role}: {content}\n"

        prompt += "ASSISTANT:"

        # Call Ollama API
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": self.temperature,
                "num_predict": self.max_tokens,
            },
        }

        response = requests.post(url, json=payload, timeout=60)
        response.raise_for_status()

        data = response.json()
        return data.get("response", "").strip()

    def _is_tool_call(self, text: str) -> bool:
        """Check if response is a tool call."""
        text = text.strip()
        # Simple check: starts with { and contains "action"
        return text.startswith("{") and '"action"' in text

    def _parse_tool_call(self, text: str) -> Optional[Dict[str, Any]]:
        """Parse tool call JSON."""
        try:
            # Extract JSON if embedded in text
            start = text.find("{")
            end = text.rfind("}") + 1
            if start != -1 and end > start:
                json_str = text[start:end]
                data = json.loads(json_str)

                if "action" in data:
                    return {
                        "thought": data.get("thought", ""),
                        "action": data.get("action"),
                        "action_input": data.get("action_input", {}),
                    }
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse tool call: {e}")

        return None

    def _execute_tool(self, tool_name: str, params: Dict[str, Any]) -> Any:
        """
        Execute a tool.

        Args:
            tool_name: Name of tool
            params: Tool parameters

        Returns:
            Tool execution result
        """
        if tool_name not in self.tools:
            return {"error": f"Tool '{tool_name}' not found"}

        tool = self.tools[tool_name]

        try:
            logger.info(f"Executing tool: {tool_name} with params: {params}")
            result = tool.function(**params)
            logger.debug(f"Tool result: {result}")
            return result
        except Exception as e:
            logger.error(f"Tool execution error: {e}")
            return {"error": str(e)}

    def clear_history(self) -> None:
        """Clear conversation history."""
        self.conversation_history = []
        logger.debug("Conversation history cleared")

    def get_history(self) -> List[Dict[str, str]]:
        """Get conversation history."""
        return self.conversation_history.copy()

    def simple_query(self, prompt: str) -> str:
        """
        Simple one-shot query without context or tools.

        Args:
            prompt: Query prompt

        Returns:
            LLM response
        """
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": self.temperature,
                "num_predict": self.max_tokens,
            },
        }

        try:
            response = requests.post(url, json=payload, timeout=30)
            response.raise_for_status()
            data = response.json()
            return data.get("response", "").strip()
        except Exception as e:
            logger.error(f"Simple query error: {e}")
            return ""
