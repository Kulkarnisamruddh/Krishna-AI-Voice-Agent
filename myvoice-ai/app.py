"""MyVoice AI - Autonomous Voice Agent with Tool Calling & Multi-Provider Support."""
import sys
from pathlib import Path
import streamlit as st
from streamlit_mic_recorder import speech_to_text

# Add project root to sys.path for modular imports
app_dir = Path(__file__).resolve().parent
if str(app_dir) not in sys.path:
    sys.path.append(str(app_dir))

from core.config import AgentConfig
from core.llm import VoiceAgentEngine
from core.memory import ConversationMemory
from audio.tts import render_tts

# 1. Page Configuration
st.set_page_config(
    page_title="MyVoice AI - Voice Agent",
    page_icon="🎙️",
    layout="centered"
)

# 2. Session State Initialization
if "config" not in st.session_state:
    st.session_state.config = AgentConfig()

if "engine" not in st.session_state:
    st.session_state.engine = VoiceAgentEngine(st.session_state.config)

if "memory" not in st.session_state:
    st.session_state.memory = ConversationMemory(
        system_prompt=st.session_state.config.system_prompt,
        max_turns=st.session_state.config.max_history_turns,
    )

if "tts_trigger" not in st.session_state:
    st.session_state.tts_trigger = None

# 3. Sidebar: Agent Controls & Diagnostics
with st.sidebar:
    st.header("⚙️ Agent Controls")
    
    # Provider selection
    has_groq = bool(st.session_state.config.groq_api_key)
    provider_options = ["groq", "ollama"] if has_groq else ["ollama"]
    provider_format = {
        "groq": "⚡ Groq Cloud (Ultra-Fast)",
        "ollama": "💻 Ollama (Local Private)"
    }
    
    selected_provider = st.selectbox(
        "Inference Engine",
        options=provider_options,
        index=0 if has_groq else 0,
        format_func=lambda x: provider_format.get(x, x),
        help="Select between cloud low-latency Groq inference or local private Ollama."
    )
    
    # Model display
    active_model = (
        st.session_state.config.groq_model
        if selected_provider == "groq"
        else st.session_state.config.ollama_model
    )
    st.caption(f"**Active Model:** `{active_model}`")
    
    st.divider()
    
    # Audio Settings
    st.subheader("🔊 Audio Settings")
    auto_speak = st.toggle(
        "Auto-Speak Answers",
        value=st.session_state.config.auto_speak_default,
        help="Automatically read out new answers using speech synthesis."
    )
    voice_speed = st.slider("Speech Rate", min_value=0.8, max_value=1.4, value=1.0, step=0.1)
    
    st.divider()
    
    # Agent Tools status
    st.subheader("🛠️ Autonomous Tools")
    st.markdown("""
    - 🕒 `get_current_time` (Date & time)
    - 🌤️ `get_weather` (Live weather)
    - 🧮 `calculate` (Safe math evaluation)
    - 💻 `get_device_status` (Disk & OS stats)
    """)
    
    if st.button("🧹 Clear Conversation", use_container_width=True):
        st.session_state.memory.clear()
        st.session_state.tts_trigger = None
        st.rerun()

# 4. Main UI Header
st.title("🎙️ MyVoice AI Agent")
st.caption("Autonomous voice assistant equipped with real-time tool calling and low-latency speech synthesis.")

# 5. Render Conversation History
for message in st.session_state.memory.messages:
    with st.chat_message(message["role"]):
        if message.get("tool_used"):
            st.info(f"🔧 **Tool executed:** `{message['tool_used']}`", icon="⚡")
        st.markdown(message["content"])

# 6. User Input (Speech or Text)
st.write("---")
col1, col2 = st.columns([1, 4])

with col1:
    spoken_text = speech_to_text(
        language="en",
        start_prompt="🎙️ Record",
        stop_prompt="⏹️ Done",
        just_once=True,
        key="voice_input",
    )

with col2:
    typed_text = st.chat_input("Ask a question, calculate math, or ask for weather...")

user_prompt = spoken_text or typed_text

# 7. Agent Execution Pipeline
if user_prompt:
    # Append user turn
    st.session_state.memory.add_user_message(user_prompt)
    with st.chat_message("user"):
        st.markdown(user_prompt)

    # Process response
    with st.chat_message("assistant"):
        with st.spinner("Agent thinking & executing tools..."):
            try:
                context = st.session_state.memory.get_context_for_llm()
                answer, tool_used, latency = st.session_state.engine.generate_response(
                    context,
                    provider=selected_provider
                )
                
                # Show tool execution pill if a tool was invoked
                if tool_used:
                    st.info(f"🔧 **Tool executed:** `{tool_used}`", icon="⚡")
                
                st.markdown(answer)
                st.caption(f"⏱️ Response latency: `{latency}s` via {selected_provider.upper()}")
                
                # Record to memory
                st.session_state.memory.add_assistant_message(answer, tool_used=tool_used)
                
                # Trigger TTS
                st.session_state.tts_trigger = answer
                
                if auto_speak:
                    render_tts(answer, auto_play=True, rate=voice_speed)

            except Exception as err:
                st.error(f"Execution Error: {err}")

# 8. Manual Replay Controls for Latest Answer
if st.session_state.tts_trigger and not user_prompt:
    col_a, col_b = st.columns([2, 5])
    with col_a:
        if st.button("🔊 Replay Audio"):
            render_tts(st.session_state.tts_trigger, auto_play=True, rate=voice_speed)
