# CTRL-V Hackathon: submission draft

This is the text drafted for the July 2026 submission. Some details have changed since, including the AI model and voices. The [README](README.md) is current.

## Project name

Voca

## One-line description

An AAC app that turns a few tapped concepts into complete, natural sentences for people with expressive aphasia, with no typing and no sentence building.

## Problem

Over **2.5 million Americans** (50 million worldwide) live with expressive aphasia after a stroke or traumatic brain injury. Their comprehension is intact and they know exactly what they want to say, but they can't produce the words or construct sentences.

AAC (Augmentative and Alternative Communication) tools like TouchChat and Proloquo2Go still have users drag, arrange or select words to build a sentence. That is the part aphasia makes impossible.

## Solution

1. **Tap concepts.** There are 49 concept icons in 9 categories: Emergency, Basics, People, Food, Places, Needs, Health, Emotions and Body.
2. **Generate.** Voca sends the concepts and the active profile to Llama 3.3 70B on Groq. The LLM works out what the person *meant* to say and streams back three complete options.
3. **Speak.** Tap an option to hear it in an ElevenLabs HD voice matched to the profile, or in the browser's own voice as a fallback. The sentence sounds like *you*.

## Why it's different

- **It works from ideas, not typed text.** `Chest Pain + Help` becomes "My chest is hurting right now. Please call for help immediately." Autocomplete and word prediction can't do that.
- **Two live personas.** Jake is casual, is recovering from a TBI and uses the Josh voice. Maria is formal, is a stroke survivor and uses the Rachel voice. The same taps give each of them different phrasing in a different voice.
- **Emergencies come first.** Chest Pain, Can't Breathe and Call 911 are always visible and speak instantly without waiting for the AI.
- **Rejected sentences stay out** of later generations.
- **Basics vocabulary.** Yes, No, Please, Thank You, Stop, Wait, More and Repeat cover the words people need most often.
- **It installs as an app** on a phone, and the emergency phrases work offline.

## Tech stack

- **Frontend:** React 18, Vite, Framer Motion, Space Grotesk, neobrutalist design
- **Backend:** FastAPI (Python), Groq streaming over SSE (`stream=True`), ElevenLabs TTS
- **LLM:** Llama 3.3 70B on Groq (free tier, latency under 1 second)
- **TTS:** ElevenLabs Turbo v2, with the Web Speech API as a fallback
- **PWA:** vite-plugin-pwa, a Workbox service worker and an installable manifest

## Accessibility

- High-contrast mode (WCAG)
- `aria-label` attributes on all buttons
- Emergency panel always visible, with no menus to open
- Large tap targets (at least 48×48px)
- Saved phrases for each profile, which trusted caregivers can fill in ahead of time
- Space Grotesk, chosen because it is easy to read

## Impact

Aphasia affects more Americans than Parkinson's disease, muscular dystrophy or cerebral palsy, but has far fewer technology resources. Voca helps people who have lost spontaneous speech get through medical emergencies, describe pain and talk with family.

## Demo path

1. Open the app and read the "my chest hurts" example in the problem card.
2. With Jake selected, tap **Emergency**, then **Chest Pain**.
3. Tap **Generate**. The first sentence streams in under 1 second: *"Chest is killing me. Call 911."*
4. Tap **Speak**. The Josh voice plays, casual and punchy like Jake.
5. Tap **Try Maria's voice** in the result panel. The app regenerates with Maria's phrasing without another tap.
6. Tap **Speak**. The Rachel voice plays, formal and measured like Maria: *"I am experiencing significant chest pain and require immediate medical attention."*
7. Pause here. The same concept now sounds like two different people, and this is the moment most likely to win over the judges.
8. Tap 👎 on any sentence. A new set appears without the rejected one.
9. Tap **Call 911** under Quick Emergency. It speaks instantly, with no AI wait.
10. Star a sentence. It appears in **Saved Phrases** for later.

## GitHub

https://github.com/Sithranjan-Suresh/voca
