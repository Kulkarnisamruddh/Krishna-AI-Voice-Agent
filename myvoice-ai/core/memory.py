"""Conversation memory and context window management for the AI Voice Agent."""
from typing import List, Dict, Any


class ConversationMemory:
    """Manages conversational state, turn truncation, and system prompt injection."""

    def __init__(self, system_prompt: str, max_turns: int = 10):
        self.system_prompt = system_prompt
        self.max_turns = max_turns
        self.messages: List[Dict[str, Any]] = []

    def add_user_message(self, content: str) -> None:
        """Appends a user message."""
        self.messages.append({"role": "user", "content": content})
        self._trim_window()

    def add_assistant_message(self, content: str, tool_used: str | None = None) -> None:
        """Appends an assistant response, optionally recording tool metadata."""
        msg: Dict[str, Any] = {"role": "assistant", "content": content}
        if tool_used:
            msg["tool_used"] = tool_used
        self.messages.append(msg)
        self._trim_window()

    def get_context_for_llm(self) -> List[Dict[str, str]]:
        """Prepares a sanitized list of messages formatted for LLM APIs with system prompt."""
        formatted = [{"role": "system", "content": self.system_prompt}]
        for m in self.messages:
            formatted.append({"role": m["role"], "content": m["content"]})
        return formatted

    def _trim_window(self) -> None:
        """Enforces sliding window limit so context size does not grow indefinitely."""
        max_messages = self.max_turns * 2
        if len(self.messages) > max_messages:
            self.messages = self.messages[-max_messages:]

    def clear(self) -> None:
        """Resets conversation history."""
        self.messages = []
