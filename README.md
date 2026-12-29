# Voca

Voca helps people with aphasia say what they mean. You tap a few ideas, such as **Friend**, **Coffee** and **Tomorrow**. Voca writes up to three full sentences from them, and you pick one for it to say out loud.

**Live app:** https://voca-opal.vercel.app

[More than 2 million Americans](https://aphasia.org/faq-list/how-common-is-aphasia/) live with aphasia, usually after a stroke. They often know exactly what they want to say but can't find the words. Many communication apps still ask them to build the sentence word by word, which is the hard part. Voca does that step for them.

I built it for the CTRL-V Hackathon in July 2026.

## What it does

- **Turns taps into sentences.** There are 49 ideas in 9 categories. Most sentences need two or more taps, but one is enough for anything in Emergency or Basics (Yes, No, Please and so on).
- **Speaks in different styles.** Voca has two sample users. Jake is casual and Maria is formal, so the same taps give each of them different sentences.
- **Handles emergencies without the internet.** Five buttons, including Chest Pain and Call 911, speak a fixed phrase using the device's own voice. They don't wait for the AI or the server. They speak the words for someone nearby to hear and don't place a phone call.
- **Remembers what you rejected.** Tap 👎 and that sentence won't come back until you change the ideas you picked. The server filters it out, so this doesn't depend on the AI following instructions.
- **Saves phrases.** Star a sentence to keep it on the device for next time.
- **Works on phones.** You can install it as an app. High-contrast mode and buttons at least 44 px tall make it easier to see and tap.

## How it works

1. The React app sends the tapped ideas and the chosen profile to a FastAPI server.
2. The server builds a prompt from the profile's style and sample phrases, then sends it to `gpt-oss-120b` on Groq. If that model fails, it tries `gpt-oss-20b`.
3. Each sentence is sent to the app over server-sent events (SSE) as soon as the model finishes writing it.
4. When you tap Speak, the app uses an ElevenLabs voice if one is available. Otherwise it uses the browser's built-in speech.

## Run it locally

You need Python 3.10+, Node 20+ and a free [Groq API key](https://console.groq.com/keys). An ElevenLabs key is optional.

```bash
# Server
cd backend
pip install -r requirements.txt
cp .env.example .env          # add your GROQ_API_KEY
uvicorn main:app --reload --port 8001
```

```bash
# App, in a second terminal
cd frontend
npm install
cp .env.example .env          # points the app at http://localhost:8001
npm run dev                   # http://localhost:5174
```

Run the server tests:

```bash
cd backend
pip install -r requirements-dev.txt
python -m pytest
```

The tests use a stand-in for the AI, so they don't need any API keys.

## Deployment

The app is on Vercel and the server is on Render's free plan. Render puts the server to sleep when nobody is using it, so the first sentence after a quiet spell can take about a minute.

| Setting | Where | Needed |
|---|---|---|
| `GROQ_API_KEY` | Render | Yes |
| `ELEVENLABS_API_KEY` | Render | No |
| `VITE_API_URL` | Vercel | Yes, the server's address |

`backend/.env.example` lists optional settings for changing the AI model or the voices.

## Limits

- Jake and Maria are built in. There's no screen for adding your own profile yet.
- Voca hasn't been tested with people who have aphasia.
- Writing new sentences needs an internet connection. Emergency buttons and saved phrases work offline if the device has a voice installed.
