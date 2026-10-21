"""Tool definitions and registry for the AI Voice Agent."""
import ast
import operator
from datetime import datetime
import json
import logging
import platform
import shutil
import urllib.parse
import requests

logger = logging.getLogger(__name__)


def get_current_time(timezone: str = "local") -> str:
    """Returns the current date, time, and day of the week.
    
    Args:
        timezone: The requested timezone (e.g., 'local', 'UTC').
    """
    now = datetime.now()
    return now.strftime("Today is %A, %B %d, %Y, and the current local time is %I:%M %p.")


def get_weather(city: str) -> str:
    """Gets the current weather condition and temperature for a given city.
    
    Args:
        city: The name of the city (e.g., 'London', 'New York', 'Tokyo').
    """
    clean_city = urllib.parse.quote(city.strip())
    url = f"https://wttr.in/{clean_city}?format=%C,+%t"
    try:
        response = requests.get(url, timeout=4, headers={"User-Agent": "curl/7.68.0"})
        if response.status_code == 200:
            result = response.text.strip().replace("\n", " ")
            return f"The current weather in {city.title()} is {result}."
        return f"Could not retrieve weather for {city}. Service returned status {response.status_code}."
    except Exception as exc:
        logger.warning(f"Weather lookup failed for {city}: {exc}")
        return f"Unable to check live weather for {city} right now due to a network timeout."


# Safe arithmetic operators for expression evaluator
_ALLOWED_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}


def _safe_eval_node(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp):
        op_type = type(node.op)
        if op_type in _ALLOWED_OPERATORS:
            left = _safe_eval_node(node.left)
            right = _safe_eval_node(node.right)
            return _ALLOWED_OPERATORS[op_type](left, right)
    if isinstance(node, ast.UnaryOp):
        op_type = type(node.op)
        if op_type in _ALLOWED_OPERATORS:
            return _ALLOWED_OPERATORS[op_type](_safe_eval_node(node.operand))
    raise ValueError(f"Unsupported math operation or invalid expression: {ast.dump(node)}")


def calculate(expression: str) -> str:
    """Safely evaluates a basic mathematical calculation (addition, subtraction, multiplication, division, powers).
    
    Args:
        expression: A math string like '25 * 4 + 10' or '2 ** 8'.
    """
    try:
        parsed = ast.parse(expression.strip(), mode="eval")
        result = _safe_eval_node(parsed.body)
        return f"The result of {expression} is {result}."
    except Exception as err:
        return f"Could not calculate '{expression}': {err}"


def get_device_status() -> str:
    """Returns local system and disk status."""
    try:
        total, used, free = shutil.disk_usage("C:\\" if platform.system() == "Windows" else "/")
        free_gb = free // (2**30)
        return (
            f"Operating System: {platform.system()} {platform.release()}. "
            f"Primary storage has approximately {free_gb} GB of free space available."
        )
    except Exception as err:
        return f"Could not fetch device status: {err}"


# Registry of callable tools
AVAILABLE_TOOLS = {
    "get_current_time": get_current_time,
    "get_weather": get_weather,
    "calculate": calculate,
    "get_device_status": get_device_status,
}

# Standard OpenAI/Groq Tool Calling Schemas
TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Returns the current date, day of week, and local time.",
            "parameters": {
                "type": "object",
                "properties": {
                    "timezone": {
                        "type": "string",
                        "description": "Timezone name, defaults to local",
                    }
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Fetches current weather condition and temperature for any city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "City name, e.g., 'Paris', 'Tokyo', 'San Francisco'",
                    }
                },
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Evaluates a mathematical expression like arithmetic, percentages, or powers.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "Math expression string to evaluate, e.g., '14 * 12 + 50'",
                    }
                },
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_device_status",
            "description": "Returns current operating system and disk storage status.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
]


def execute_tool(tool_name: str, arguments: dict | str) -> str:
    """Safely dispatches and executes a registered tool."""
    if isinstance(arguments, str):
        try:
            arguments = json.loads(arguments)
        except Exception:
            arguments = {}
            
    func = AVAILABLE_TOOLS.get(tool_name)
    if not func:
        return f"Error: Tool '{tool_name}' is not recognized."
        
    try:
        return str(func(**arguments))
    except Exception as exc:
        logger.error(f"Error executing tool {tool_name} with {arguments}: {exc}", exc_info=True)
        return f"Error executing tool {tool_name}: {exc}"
