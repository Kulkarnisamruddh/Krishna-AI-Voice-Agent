# 🎙️ MyVoice AI - Autonomous Voice Agent

An end-to-end AI Voice Agent designed with low-latency tool calling, context-window memory management, and dual-engine inference (Groq Cloud & Local Ollama).

Built to demonstrate modern **AI Voice Engineering** and **Agentic LLM Architectures**.

---

## 🏗️ Architecture

```mermaid
flowchart TD
    subgraph Client ["Frontend & Audio Layer"]
        MIC["🎙️ Microphone / Web Speech STT"] --> UI["Streamlit Presentation Layer"]
        UI --> TTS["🔊 Speech Synthesis (Browser / Web Speech)"]
    end

    subgraph CoreEngine ["Agentic Core"]
        UI --> MEM["🧠 Context Memory Buffer (Sliding Window)"]
        MEM --> ENGINE["⚡ VoiceAgentEngine"]
        
        ENGINE --> PROV{"Provider Router"}
        PROV -->|"Low Latency"| GROQ["⚡ Groq API (Qwen 2.5 / Llama 3)"]
        PROV -->|"Private / Offline"| OLLAMA["💻 Ollama Local (Qwen 3)"]
    end

    subgraph Tools ["Tool Registry (Function Calling)"]
        GROQ -->|"Tool Call (e.g. get_weather)"| REGISTRY["🛠️ Tool Dispatcher"]
        REGISTRY --> T1["🕒 get_current_time()"]
        REGISTRY --> T2["🌤️ get_weather(city)"]
        REGISTRY --> T3["🧮 calculate(expression)"]
        REGISTRY --> T4["💻 get_device_status()"]
        REGISTRY -->|"Tool Observation"| GROQ
    end
```

---

## ✨ Key Features & Engineering Highlights

| Feature | How It's Implemented | Why It Matters to an Interviewer |
| :--- | :--- | :--- |
| **Autonomous Tool Calling** | Function calling schemas (`TOOL_DEFINITIONS`) via Groq/Ollama | Transforms a simple chatbot into an active **agent** capable of retrieving live facts and executing tasks. |
| **Voice-Optimized System Prompting** | Tailored system instructions avoiding markdown tables, raw links, and complex syntax | Voice assistants must sound natural and conversational when spoken aloud. |
| **Sliding Window Memory** | `ConversationMemory` enforces turn limits (`max_turns`) | Prevents context window explosion, token exhaustion, and runaway API costs. |
| **Dual Provider Fallback** | Multi-provider architecture supporting Groq & Ollama | Resilience: Cloud acceleration when internet/speed is prioritized, local offline privacy as fallback. |
| **Safe Math Evaluation** | AST parsing (`ast.BinOp`, `ast.Constant`) without `eval()` | Security best practice preventing arbitrary remote code execution (RCE). |
| **End-to-End Latency Tracking** | Per-response latency timer (`perf_counter`) | Crucial for voice UX where Time-To-First-Audio (TTFA) directly impacts conversational fluidity. |

---

## 📁 Project Structure

```text
AI voice agents/
├── .env                       # Environment secrets (e.g. GROQ_API_KEY)
├── .gitignore                 # Properly excludes virtual environments & caches
├── requirements.txt           # Production dependencies
├── README.md                  # System documentation & interview guide
└── myvoice-ai/
    ├── app.py                 # Streamlit UI & interaction orchestrator
    ├── audio/
    │   ├── __init__.py
    │   └── tts.py             # Web Speech Synthesis bridge & auto-play logic
    └── core/
        ├── __init__.py
        ├── config.py          # Typed agent configuration (models, prompts, rates)
        ├── llm.py             # Multi-provider LLM engine & tool execution loop
        ├── memory.py          # Context window buffer and turn manager
        └── tools.py           # Safe tool implementations & schemas
```

---

## 🚀 Quickstart

### 1. Installation
Clone the repository and install dependencies:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment
Create a `.env` file in the project root:
```env
GROQ_API_KEY=your_groq_api_key_here
```

*(Optional)* If running locally offline, ensure [Ollama](https://ollama.ai) is installed and pull a model:
```bash
ollama run qwen3:4b
```

### 3. Launch the Agent
```bash
cd myvoice-ai
streamlit run app.py
```

---

## 🎯 Interview Talking Points ("How to Explain This Project")

When presenting this project in an AI Engineering interview:

1. **Why not just build a simple chatbot?**
   > *"I engineered this as an autonomous agent rather than a passive chatbot. It uses function calling to interact with real-world tools—such as evaluating math via AST or checking live meteorological APIs—allowing it to ground its responses in factual, real-time data."*

2. **How did you optimize for voice UX?**
   > *"In voice agents, response latency (TTFA) and output formatting are paramount. I wrote custom system prompts that discourage markdown tables and code blocks, which sound awkward in text-to-speech, and implemented a dual-engine architecture capable of leveraging Groq's LPUs for sub-second responses."*

3. **How do you handle conversational memory?**
   > *"Instead of naively appending tokens indefinitely, I implemented a sliding-window `ConversationMemory` manager that maintains the system prompt and the latest $N$ turns, bounding latency and token consumption."*
