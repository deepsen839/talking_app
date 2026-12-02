# VoxAI — Streamlit Voice-to-Voice Assistant

Speak into your microphone and hear the AI answer aloud.

## Voice conversation flow

`Browser microphone → Streamlit → Deepgram Nova-3 (speech-to-text) → Groq LLM → Deepgram Aura-2 (text-to-speech) → Audio playback`

This is a turn-based voice-to-voice app: record a message, send it, and listen to the spoken answer. It is not continuous full-duplex streaming.

## Requirements

- Python 3.10+
- Deepgram API key: https://console.deepgram.com/
- Groq API key: https://console.groq.com/keys

## Configure credentials securely

The app does not display API-key input fields. It reads credentials only from environment variables or Streamlit Secrets.

### Local environment

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\\Scripts\\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cp .env.example .env
```

Add the two keys to `.env` (never commit this file):

```env
DEEPGRAM_API_KEY=your_deepgram_key
GROQ_API_KEY=your_groq_key
```

Export them before launching Streamlit:

```bash
set -a
source .env
set +a
streamlit run app.py
```

On Windows PowerShell, set `$env:DEEPGRAM_API_KEY` and `$env:GROQ_API_KEY` in the terminal before running `streamlit run app.py`.

Open http://localhost:8501.

## Streamlit Community Cloud

1. Push this project to a private or public GitHub repository.
2. In Streamlit Community Cloud, open **App settings → Secrets**.
3. Add the following TOML values (replace the placeholders privately in the dashboard):

```toml
DEEPGRAM_API_KEY = "your_deepgram_key"
GROQ_API_KEY = "your_groq_key"
```

4. Ensure `app.py` and `requirements.txt` are in the repository root (or configure the correct app path).
5. Reboot/redeploy the app after saving Secrets.

## Docker

```bash
cp .env.example .env
# Add the keys to .env locally, then:
docker compose up --build -d
```

Open http://localhost:8501. Do not commit `.env`.

## Features

- Microphone recording through Streamlit's audio input component
- Deepgram Nova-3 speech recognition
- Groq-powered conversational responses
- Deepgram Aura-2 speech synthesis
- Automatic audio playback for the generated answer
- Conversation history in Streamlit session state
- English, Hindi and Bengali transcription language choices
- API keys read server-side only; never rendered in the app
- Dockerfile and Docker Compose configuration

## Notes and limitations

- The interface is push-to-talk/turn-based. It does not support continuous simultaneous listening and speaking or interruption while the assistant is speaking.
- The listed Aura-2 voices are English voices. Select them for English spoken output; Hindi/Bengali speech synthesis depends on the TTS provider's currently supported voices and language availability.
- Streamlit microphone access on hosted deployments requires HTTPS.
- Conversation history is stored only in the current Streamlit session, not a database.
- For production, add authentication, usage limits, rate limiting, monitoring, and an explicit audio-retention policy.

## Troubleshooting

- **App says credentials are missing:** check the exact secret names `DEEPGRAM_API_KEY` and `GROQ_API_KEY`, then reboot the app.
- **`ModuleNotFoundError: deepgram`:** confirm `deepgram-sdk` is in the root `requirements.txt` and rebuild/reboot the deployment.
- **No transcript:** grant browser microphone permission, speak clearly, and choose the correct input language.
- **No audio output:** verify the Deepgram account has access to the selected Aura voice and that the browser allows audio playback.
