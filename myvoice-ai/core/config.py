"""Configuration settings for the AI Voice Agent."""
from dataclasses import dataclass, field
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from workspace root or current directory
root_dir = Path(__file__).resolve().parent.parent.parent
load_dotenv(dotenv_path=root_dir / ".env")
load_dotenv()


@dataclass
class AgentConfig:
    # API Keys & Providers
    groq_api_key: str = field(default_factory=lambda: os.getenv("GROQ_API_KEY", ""))
    default_provider: str = "groq" if os.getenv("GROQ_API_KEY") else "ollama"
    
    # Models
    groq_model: str = "qwen/qwen3.8-27b"
    ollama_model: str = "qwen3:4b"
    
    # Temperature for conversational balance
    temperature: float = 0.6
    
    # System prompt specifically engineered for voice interaction
    system_prompt: str = (
        "You are an articulate, friendly, and helpful AI voice assistant. "
        "Your responses will be converted directly into spoken audio. "
        "Guidelines for speaking: "
        "1. Keep answers concise, natural, and conversational (1 to 3 sentences by default). "
        "2. Do NOT use markdown tables, code blocks, or raw URLs unless explicitly asked. "
        "3. You have access to real-time tools for time, weather, calculations, and system status. "
        "Use them when relevant to provide accurate, up-to-date answers."
    )
    
    # Voice output settings
    voice_rate: float = 1.0
    auto_speak_default: bool = True
    
    # Memory management
    max_history_turns: int = 10
