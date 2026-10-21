"""Text-to-speech bridge using browser-native Web Speech Synthesis."""
import json
import streamlit.components.v1 as components


def render_tts(text: str, auto_play: bool = False, rate: float = 1.0, lang: str = "en-US") -> None:
    """Renders speech synthesis execution script in Streamlit.
    
    Args:
        text: The text string to speak.
        auto_play: Whether to speak immediately on render.
        rate: Speech playback speed (0.8 to 1.5).
        lang: Speech language code (e.g. 'en-US').
    """
    if not text or not text.strip():
        return

    # Safe escaping to prevent JS injection and broken strings
    safe_text = json.dumps(text).replace("</", "<\\/")

    # Only invoke speech if auto_play is enabled
    auto_trigger = "true" if auto_play else "false"

    html_code = f"""
    <script>
    (function() {{
        const textToSpeak = {safe_text};
        const shouldPlay = {auto_trigger};
        
        if (!shouldPlay || !textToSpeak || !('speechSynthesis' in window)) {{
            return;
        }}
        
        // Stop any currently playing utterance
        window.speechSynthesis.cancel();
        
        const utterance = new SpeechSynthesisUtterance(textToSpeak);
        utterance.lang = "{lang}";
        utterance.rate = {rate};
        utterance.pitch = 1.0;
        
        // Pick natural voice if available
        const voices = window.speechSynthesis.getVoices();
        const preferredVoice = voices.find(v => v.lang.startsWith("{lang.split('-')[0]}") && (v.name.includes("Google") || v.name.includes("Natural") || v.name.includes("Enhanced")));
        if (preferredVoice) {{
            utterance.voice = preferredVoice;
        }}
        
        window.speechSynthesis.speak(utterance);
    }})();
    </script>
    """
    components.html(html_code, height=0)
