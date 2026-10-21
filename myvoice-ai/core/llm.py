"""LLM provider abstraction and agentic tool-execution loop."""
import json
import logging
import time
from typing import Dict, Any, List, Tuple
from core.config import AgentConfig
from core.tools import TOOL_DEFINITIONS, execute_tool

logger = logging.getLogger(__name__)


class VoiceAgentEngine:
    """Orchestrates LLM inference, tool execution, and response synthesis."""

    def __init__(self, config: AgentConfig):
        self.config = config
        self._groq_client = None
        self._init_clients()

    def _init_clients(self):
        if self.config.groq_api_key:
            try:
                from groq import Groq
                self._groq_client = Groq(api_key=self.config.groq_api_key)
            except Exception as err:
                logger.error(f"Failed to initialize Groq client: {err}")

    def generate_response(
        self,
        messages: List[Dict[str, str]],
        provider: str = "groq"
    ) -> Tuple[str, str | None, float]:
        """Runs the agent loop with tool-calling support.
        
        Returns:
            Tuple of:
            - response_text: The conversational answer.
            - tool_summary: Description of tool called, if any.
            - latency_seconds: Execution latency in seconds.
        """
        start_time = time.perf_counter()

        if provider == "groq":
            return self._run_groq(messages, start_time)
        elif provider == "ollama":
            return self._run_ollama(messages, start_time)
        else:
            raise ValueError(f"Unknown provider '{provider}'")

    def _run_groq(
        self,
        messages: List[Dict[str, str]],
        start_time: float
    ) -> Tuple[str, str | None, float]:
        if not self._groq_client:
            raise RuntimeError(
                "Groq API key not found. Please set GROQ_API_KEY in your .env file or choose Ollama."
            )

        working_messages = list(messages)
        tool_summary = None

        # Step 1: Initial call with tool definitions
        response = self._groq_client.chat.completions.create(
            model=self.config.groq_model,
            messages=working_messages,
            tools=TOOL_DEFINITIONS,
            tool_choice="auto",
            temperature=self.config.temperature,
            max_tokens=256,
        )

        choice = response.choices[0]
        message = choice.message

        # Step 2: Check for tool calls
        if message.tool_calls:
            first_call = message.tool_calls[0]
            func_name = first_call.function.name
            func_args_str = first_call.function.arguments

            tool_summary = f"{func_name}({func_args_str})"
            logger.info(f"Agent triggered tool: {tool_summary}")

            # Execute tool
            tool_result = execute_tool(func_name, func_args_str)

            # Append assistant message with tool call and tool response
            working_messages.append({
                "role": "assistant",
                "content": message.content or "",
                "tool_calls": [
                    {
                        "id": first_call.id,
                        "type": "function",
                        "function": {
                            "name": func_name,
                            "arguments": func_args_str,
                        },
                    }
                ],
            })
            working_messages.append({
                "role": "tool",
                "tool_call_id": first_call.id,
                "content": tool_result,
            })

            # Step 3: Synthesize final conversational answer
            final_response = self._groq_client.chat.completions.create(
                model=self.config.groq_model,
                messages=working_messages,
                temperature=self.config.temperature,
                max_tokens=256,
            )
            answer = final_response.choices[0].message.content or ""
        else:
            answer = message.content or ""

        latency = time.perf_counter() - start_time
        return answer.strip(), tool_summary, round(latency, 2)

    def _run_ollama(
        self,
        messages: List[Dict[str, str]],
        start_time: float
    ) -> Tuple[str, str | None, float]:
        import ollama

        try:
            # Local Ollama chat
            response = ollama.chat(
                model=self.config.ollama_model,
                messages=messages,
                options={"temperature": self.config.temperature},
            )
            answer = response["message"]["content"]
            latency = time.perf_counter() - start_time
            return answer.strip(), None, round(latency, 2)
        except Exception as err:
            err_msg = str(err)
            if "buffer" in err_msg.lower() or "out-of-memory" in err_msg.lower():
                raise RuntimeError(
                    f"Ollama local model '{self.config.ollama_model}' could not fit in system RAM. "
                    "Switch to the Groq provider in the sidebar for cloud-accelerated inference."
                )
            raise err
