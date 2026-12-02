import os
from typing import Any

import streamlit as st
from deepgram import DeepgramClient
from groq import Groq

st.set_page_config(
    page_title="VoxAI · Voice to Voice",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
:root { --ink:#eaf0ff; --muted:#9ba8c7; --line:#263451; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp { background:radial-gradient(ellipse at 15% 0%,#1d2a4c 0%,#0b1020 42%,#080d19 100%); color:var(--ink); }
h1,h2,h3 { font-family:'Space Grotesk',sans-serif !important; letter-spacing:-.03em; }
h1 { font-size:2.55rem !important; }
.block-container { max-width:1180px; padding-top:2rem; }
section[data-testid="stSidebar"] { background:#0d1527; border-right:1px solid var(--line); }
div[data-testid="stVerticalBlockBorderWrapper"] { background:rgba(17,26,46,.82); border:1px solid var(--line); border-radius:18px; }
.stButton>button { border-radius:12px; min-height:2.8rem; font-weight:700; border:1px solid #6578d9; }
.stButton>button[kind="primary"] { background:linear-gradient(110deg,#6678ee,#9b78ed); color:white; }
div[data-testid="stAudioInput"] { border:1px dashed #6578d9; border-radius:14px; padding:1rem; }
.small-note { color:#9ba8c7; font-size:.9rem; }
.pill { display:inline-block; padding:.28rem .65rem; border-radius:999px; background:#202d50; color:#c8d2ff; font-size:.78rem; }
</style>
""", unsafe_allow_html=True)


def get_secret(name: str) -> str:
    """Read credentials only from Streamlit Secrets or environment variables."""
    try:
        value = st.secrets.get(name, "")
    except Exception:
        value = ""
    return str(value or os.getenv(name, "")).strip()


def transcribe_audio(audio_bytes: bytes, api_key: str, language: str) -> str:
    client = DeepgramClient(api_key=api_key)
    params: dict[str, Any] = {
        "model": "nova-3",
        "smart_format": True,
        "punctuate": True,
    }
    language_codes = {"English": "en", "Hindi": "hi", "Bengali": "bn"}
    if language != "Auto-detect":
        params["language"] = language_codes[language]
    result = client.listen.v1.media.transcribe_file(request=audio_bytes, **params)
    return result.results.channels[0].alternatives[0].transcript or ""


def get_ai_reply(messages: list[dict[str, str]], api_key: str, model: str, system_prompt: str) -> str:
    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "system", "content": system_prompt}, *messages],
        temperature=0.4,
        max_tokens=700,
    )
    return (response.choices[0].message.content or "").strip()


def synthesize_speech(text: str, api_key: str, voice: str) -> bytes:
    client = DeepgramClient(api_key=api_key)
    response = client.speak.v1.audio.generate(text=text, model=voice)
    audio = b"".join(response)
    if not audio:
        raise RuntimeError("The speech service returned an empty audio response.")
    return audio


st.sidebar.markdown("## 🎛️ VoxAI settings")
st.sidebar.caption("Credentials are read privately from Streamlit Secrets or server environment variables.")
groq_model = st.sidebar.selectbox(
    "Groq model",
    ["openai/gpt-oss-20b", "llama-3.3-70b-versatile"],
    index=0,
)
voice = st.sidebar.selectbox(
    "Deepgram voice (English)",
    ["aura-2-thalia-en", "aura-2-asteria-en", "aura-2-luna-en", "aura-2-orion-en"],
    index=0,
)
language = st.sidebar.selectbox("Your spoken language", ["Auto-detect", "English", "Hindi", "Bengali"])
system_prompt = st.sidebar.text_area(
    "Assistant instructions",
    "You are a helpful voice assistant. Answer naturally, warmly, and concisely. "
    "Use spoken-friendly language. Avoid markdown, tables, and long lists.",
    height=115,
)
st.sidebar.markdown("---")
st.sidebar.caption("Never paste keys into the app or share them in chat. Configure them in Streamlit Secrets.")

# Credentials are intentionally never rendered in the UI.
deepgram_key = get_secret("DEEPGRAM_API_KEY")
groq_key = get_secret("GROQ_API_KEY")

for key, default in {
    "messages": [],
    "last_transcript": "",
    "last_reply": "",
    "last_audio": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

st.markdown('<span class="pill">VOICE INPUT · GROQ AI · SPOKEN RESPONSE</span>', unsafe_allow_html=True)
st.title("Talk to VoxAI")
st.markdown('<p class="small-note">Speak naturally. VoxAI listens, thinks, and answers out loud.</p>', unsafe_allow_html=True)

st.markdown("""
<div style="display:flex;gap:12px;flex-wrap:wrap;margin:12px 0 22px 0">
  <div style="flex:1;min-width:150px;padding:14px;border:1px solid #263451;border-radius:14px;background:#111a2e"><b>🎙️ Listen</b><br><span style="color:#9ba8c7;font-size:.85rem">Deepgram Nova-3</span></div>
  <div style="flex:1;min-width:150px;padding:14px;border:1px solid #263451;border-radius:14px;background:#111a2e"><b>🧠 Think</b><br><span style="color:#9ba8c7;font-size:.85rem">Groq LLM</span></div>
  <div style="flex:1;min-width:150px;padding:14px;border:1px solid #263451;border-radius:14px;background:#111a2e"><b>🔊 Speak</b><br><span style="color:#9ba8c7;font-size:.85rem">Deepgram Aura-2</span></div>
</div>
""", unsafe_allow_html=True)

left, right = st.columns([1, 1], gap="large")
with left:
    with st.container(border=True):
        st.subheader("🎤 Your turn")
        st.caption("Record a message, then tap the button. Your reply will be generated as audio.")
        recording = st.audio_input("Press to record your voice", sample_rate=16000)
        if recording:
            st.audio(recording, format="audio/wav")
        if st.button("Send voice message", type="primary", use_container_width=True, disabled=recording is None):
            if not deepgram_key or not groq_key:
                st.error("The app is not configured yet. Add DEEPGRAM_API_KEY and GROQ_API_KEY in Streamlit Secrets.")
            else:
                try:
                    with st.spinner("Listening to your voice…"):
                        transcript = transcribe_audio(recording.getvalue(), deepgram_key, language)
                    if not transcript.strip():
                        st.warning("I couldn't detect speech. Please try recording again.")
                    else:
                        st.session_state.last_transcript = transcript
                        st.session_state.messages.append({"role": "user", "content": transcript})
                        with st.spinner("Thinking of a response…"):
                            reply = get_ai_reply(st.session_state.messages, groq_key, groq_model, system_prompt)
                        if not reply:
                            raise RuntimeError("The AI returned an empty response.")
                        st.session_state.messages.append({"role": "assistant", "content": reply})
                        st.session_state.last_reply = reply
                        with st.spinner("Speaking the answer…"):
                            st.session_state.last_audio = synthesize_speech(reply, deepgram_key, voice)
                        st.rerun()
                except Exception:
                    # Deliberately avoid printing exception details, which could contain sensitive request data.
                    st.error("The voice request failed. Check that your API credentials, account access, model and voice settings are valid, then try again.")
        if st.session_state.last_transcript:
            with st.expander("View latest transcription"):
                st.write(st.session_state.last_transcript)

with right:
    with st.container(border=True):
        st.subheader("🔊 VoxAI's spoken reply")
        if st.session_state.last_reply:
            st.write(st.session_state.last_reply)
            if st.session_state.last_audio:
                st.audio(st.session_state.last_audio, format="audio/mpeg", autoplay=True)
        else:
            st.markdown('<p class="small-note">Your spoken answer will appear here after you send a voice message.</p>', unsafe_allow_html=True)

with st.container(border=True):
    col_title, col_clear = st.columns([3, 1])
    with col_title:
        st.subheader("💬 Conversation history")
    with col_clear:
        if st.button("Clear conversation", use_container_width=True):
            st.session_state.messages = []
            st.session_state.last_transcript = ""
            st.session_state.last_reply = ""
            st.session_state.last_audio = None
            st.rerun()
    if st.session_state.messages:
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.write(message["content"])
    else:
        st.caption("No conversation yet. Record your first voice message above.")

st.caption("VoxAI · Turn-based voice-to-voice · Audio is processed by Deepgram; AI responses are generated by Groq.")
