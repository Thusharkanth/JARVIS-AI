"""
Intent Router for JARVIS.
Custom implementation - NO LangChain, NO frameworks.
Routes intents from LLM to appropriate tools/functions.
"""
from typing import Dict, Any, Callable, List, Optional
from dataclasses import dataclass

from ..utils.logger import logger


@dataclass
class ToolDefinition:
    """Definition of a callable tool."""

    name: str
    description: str
    category: str
    parameters: Dict[str, Any]
    function: Callable
    requires_confirmation: bool = False


class IntentRouter:
    """Routes intents to appropriate tools and manages tool execution."""

    def __init__(self):
        """Initialize intent router."""
        self.tools: Dict[str, ToolDefinition] = {}
        self.categories: Dict[str, List[str]] = {}

        logger.info("Intent Router initialized")

    def register_tool(
        self,
        name: str,
        description: str,
        category: str,
        parameters: Dict[str, Any],
        function: Callable,
        requires_confirmation: bool = False,
    ) -> None:
        """
        Register a tool with the router.

        Args:
            name: Tool name
            description: What the tool does
            category: Tool category (automation, communication, productivity, etc.)
            parameters: Parameter schema
            function: Callable function
            requires_confirmation: If True, ask user before executing

        Example:
            router.register_tool(
                name="open_app",
                description="Opens an application",
                category="automation",
                parameters={"app_name": {"type": "string", "required": True}},
                function=automation.open_app,
                requires_confirmation=False
            )
        """
        tool = ToolDefinition(
            name=name,
            description=description,
            category=category,
            parameters=parameters,
            function=function,
            requires_confirmation=requires_confirmation,
        )

        self.tools[name] = tool

        # Add to category
        if category not in self.categories:
            self.categories[category] = []
        self.categories[category].append(name)

        logger.debug(f"Registered tool: {name} (category: {category})")

    def execute_tool(
        self, tool_name: str, params: Dict[str, Any], skip_confirmation: bool = False
    ) -> Dict[str, Any]:
        """
        Execute a tool by name.

        Args:
            tool_name: Name of tool to execute
            params: Tool parameters
            skip_confirmation: Skip confirmation even if required

        Returns:
            Dict with success status and result
        """
        if tool_name not in self.tools:
            logger.warning(f"Tool not found: {tool_name}")
            return {"success": False, "error": f"Tool '{tool_name}' not found"}

        tool = self.tools[tool_name]

        # Check if confirmation required
        if tool.requires_confirmation and not skip_confirmation:
            logger.info(f"Tool '{tool_name}' requires confirmation")
            return {
                "success": False,
                "requires_confirmation": True,
                "message": f"Execute {tool_name} with params: {params}?",
            }

        # Validate parameters
        validation_result = self._validate_params(tool, params)
        if not validation_result["valid"]:
            logger.warning(f"Parameter validation failed: {validation_result['error']}")
            return {"success": False, "error": validation_result["error"]}

        # Execute tool
        try:
            logger.info(f"Executing tool: {tool_name} with params: {params}")
            result = tool.function(**params)

            return {"success": True, "result": result, "tool": tool_name}

        except Exception as e:
            logger.error(f"Tool execution error: {e}")
            return {"success": False, "error": str(e), "tool": tool_name}

    def _validate_params(
        self, tool: ToolDefinition, params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Validate tool parameters.

        Args:
            tool: Tool definition
            params: Parameters to validate

        Returns:
            Dict with valid flag and error message
        """
        # Check required parameters
        for param_name, param_def in tool.parameters.items():
            if param_def.get("required", False) and param_name not in params:
                return {
                    "valid": False,
                    "error": f"Missing required parameter: {param_name}",
                }

        # Basic type checking
        for param_name, value in params.items():
            if param_name in tool.parameters:
                expected_type = tool.parameters[param_name].get("type")

                if expected_type == "string" and not isinstance(value, str):
                    return {
                        "valid": False,
                        "error": f"Parameter '{param_name}' must be a string",
                    }
                elif expected_type == "number" and not isinstance(value, (int, float)):
                    return {
                        "valid": False,
                        "error": f"Parameter '{param_name}' must be a number",
                    }
                elif expected_type == "boolean" and not isinstance(value, bool):
                    return {
                        "valid": False,
                        "error": f"Parameter '{param_name}' must be a boolean",
                    }

        return {"valid": True}

    def get_tool(self, tool_name: str) -> Optional[ToolDefinition]:
        """Get tool definition by name."""
        return self.tools.get(tool_name)

    def get_tools_by_category(self, category: str) -> List[ToolDefinition]:
        """Get all tools in a category."""
        tool_names = self.categories.get(category, [])
        return [self.tools[name] for name in tool_names]

    def get_all_tools(self) -> List[ToolDefinition]:
        """Get all registered tools."""
        return list(self.tools.values())

    def get_tool_schemas(self) -> List[Dict[str, Any]]:
        """
        Get all tool schemas for LLM.

        Returns:
            List of tool schemas in LLM-friendly format
        """
        schemas = []
        for tool in self.tools.values():
            schemas.append(
                {
                    "name": tool.name,
                    "description": tool.description,
                    "category": tool.category,
                    "parameters": tool.parameters,
                }
            )
        return schemas

    def list_categories(self) -> List[str]:
        """List all tool categories."""
        return list(self.categories.keys())

    def unregister_tool(self, tool_name: str) -> bool:
        """
        Unregister a tool.

        Args:
            tool_name: Name of tool to remove

        Returns:
            True if removed, False if not found
        """
        if tool_name in self.tools:
            tool = self.tools[tool_name]
            del self.tools[tool_name]

            # Remove from category
            if tool.category in self.categories:
                self.categories[tool.category].remove(tool_name)

            logger.info(f"Unregistered tool: {tool_name}")
            return True

        return False

    def clear_tools(self) -> None:
        """Clear all registered tools."""
        self.tools = {}
        self.categories = {}
        logger.info("All tools cleared")


class IntentClassifier:
    """Simple rule-based intent classifier (fallback if LLM unavailable)."""

    def __init__(self):
        """Initialize intent classifier."""
        self.intent_patterns = {
            "open_app": ["open", "launch", "start", "run"],
            "close_app": ["close", "quit", "exit", "kill", "stop"],
            "send_message": ["send", "message", "text", "whatsapp"],
            "read_message": ["read", "check", "show message", "messages"],
            "calendar": ["calendar", "schedule", "meeting", "appointment", "event"],
            "add_task": ["task", "todo", "remind", "reminder", "add task"],
            "list_tasks": ["list task", "show task", "my tasks", "what tasks"],
            "weather": ["weather", "temperature", "forecast", "how's the weather"],
            "system_info": ["system", "cpu", "memory", "performance", "usage"],
            "focus_mode": ["focus", "concentrate", "block", "distraction"],
            "log_mood": ["mood", "feeling", "how am i", "sentiment"],
            "time": ["time", "what time", "current time"],
            "date": ["date", "what date", "today"],
            "help": ["help", "what can you do", "commands", "capabilities"],
        }

    def classify(self, text: str) -> str:
        """
        Classify intent from text.

        Args:
            text: User input text

        Returns:
            Intent name or "unknown"
        """
        text_lower = text.lower().strip()

        # Check each intent pattern
        for intent, keywords in self.intent_patterns.items():
            for keyword in keywords:
                if keyword in text_lower:
                    logger.debug(f"Classified intent: {intent}")
                    return intent

        logger.debug("Intent: unknown")
        return "unknown"

    def extract_entities(self, text: str, intent: str) -> Dict[str, Any]:
        """
        Extract entities based on intent.

        Args:
            text: User input text
            intent: Classified intent

        Returns:
            Dict of extracted entities
        """
        entities = {}

        # Simple entity extraction based on intent
        if intent == "open_app":
            # Extract app name after "open/launch/start"
            for trigger in ["open", "launch", "start", "run"]:
                if trigger in text.lower():
                    app_name = text.lower().split(trigger)[-1].strip()
                    entities["app_name"] = app_name
                    break

        elif intent == "send_message":
            # Extract contact and message
            # This is simplified - real implementation would be more sophisticated
            entities["text"] = text

        elif intent == "add_task":
            # Extract task description
            for trigger in ["task", "todo", "remind", "reminder"]:
                if trigger in text.lower():
                    task_desc = text.lower().split(trigger)[-1].strip()
                    entities["title"] = task_desc
                    break

        return entities
