# Voca: project context

This is the planning document from the CTRL-V Hackathon. For how the app works today, see the [README](README.md).

## Vision

Voca lets someone with aphasia tap a few ideas and get back a natural sentence, in their own style, that they can speak aloud.

Millions of people live with aphasia after a stroke or brain injury. It disrupts how they produce language but leaves their intent intact. They know what they want to say and can't find or assemble the words. Existing AAC (Augmentative and Alternative Communication) tools, such as symbol grids, typing interfaces and word-prediction keyboards, still ask the user to construct a sentence. That is the step aphasia makes difficult.

With Voca, the user taps a few concepts: a person, an action, a time, a need. An LLM writes the full sentence in a style that matches how that person speaks, and text-to-speech says it aloud.

The hackathon's theme is accessibility and access. The scope is narrow on purpose. One working loop that shows real personalization is worth more to judges than a long list of claimed features.

## Problem

- Aphasia affects language processing, most commonly after a stroke or brain injury, and affects a large population worldwide. (Cite a sourced figure, such as one from the National Aphasia Association, in the final write-up and demo.)
- People with aphasia typically keep full comprehension and intent. What fails is *production*.
- Existing AAC tools leave the hardest part to the user: building a grammatical sentence symbol by symbol or word by word. For someone whose main difficulty is constructing language, that design is the barrier.
- Typing doesn't get around this. It moves sentence construction onto a keyboard.

## Target users

**Primary user:** an adult with expressive aphasia after a stroke or brain injury. They know what they want to communicate but struggle to say or write it.

- **What they do now:** type or speak in fragments, rely on caregivers to guess from partial words, or use symbol-based AAC apps that still take several steps to build a sentence.
- **Why that's painful:** asking for water, describing pain or making plans becomes a slow, tiring and sometimes humiliating negotiation. It is also a safety risk when someone can't quickly say "chest pain" in an emergency.

**Secondary user (context only, not built for the hackathon):** a caregiver or family member who interprets the primary user's fragmented speech.

## User journey, as built for submission

1. The user opens Voca. The home screen shows large category icons: People, Food, Places, Needs, Health, Emotions.
2. They tap 2 to 4 concepts across categories, such as Friend, Coffee and Tomorrow.
3. They tap **Generate**. Within about 3 seconds, Voca returns 2 or 3 sentence options.
4. They pick a sentence and tap **Speak**, and the phone says it aloud.
5. If none of the options are right, they tap **👎** for a fresh option or one of the other alternatives already generated.
6. A profile toggle (for example, "Alex" and "Jordan") gives the same concepts different phrasing, which shows that Voca adapts to how a specific person talks.

## Core features at submission

- **Tapping concepts** across six categories, with large targets and high contrast.
- **Sentence generation** by an LLM from 2 to 4 concepts, returning 2 or 3 options.
- **Speech output** for the chosen sentence, using the browser with no paid API.
- **Personalization** from a small stored profile: name, one common contact, and formal or casual phrasing. The profile goes into the prompt, so the same taps produce different sentences for each person.
- **Correction** with a thumbs-down that regenerates or shows another option, so a wrong first guess isn't the end of the interaction.
- **A high-contrast toggle** that changes the whole interface.

**Also built for submission:** an Emergency category that works with one concept (chest pain, can't breathe, fall, help me, call 911), a Quick Emergency panel with 5 pre-written phrases that skip the AI, a Body category (head, chest, back, stomach, arm, leg), saved phrases for each profile, an ElevenLabs HD voice for each profile, high-contrast mode and an onboarding screen.

**Left for later:** Caregiver Mode with editable profiles, offline mode, eye-tracking and switch-control support, long-term memory based on embeddings, emotion detection, and memory across a conversation.

## What makes it different

- **It works from ideas.** Predictive keyboards finish words the user has started typing. Voca takes separate taps with no text at all. `Doctor / Scared / Tomorrow` has no predictive-text completion, but Voca produces "I'm nervous about my doctor's appointment tomorrow."
- **It isn't a chatbot.** The AI turns concepts into a sentence and stops. It never converses with the user. That limits the scope, makes it more reliable, and helps judges see it as a purpose-built accessibility tool.
- **Personalization is shown live.** The profile toggle changes the output from the same input in real time. Most competing AAC projects at the hackathon won't have this working in a demo.
- **It is designed for aphasia.** Tapping first, with little typing or navigation, comes from the specific difficulties of expressive aphasia, not a generic "accessible UI" checklist.

## Technical overview

- **Free-tier stack**, chosen for speed and zero cost: React, FastAPI, the Groq API for the LLM, the browser's Web Speech API, Vercel or Netlify for the frontend, and Render or Railway for the backend.
- **A thin backend.** One main endpoint takes the tapped concepts and active profile and returns 2 or 3 sentences. The submission needs no database. Profiles are stored in the client or as static data on the server.
- **The main technical bet** is that personalization is real. Profile data has to go into the prompt and materially change the output, never be hardcoded or faked. The Innovation and Technical Implementation scores depend on it, so it is the top engineering priority.

## Demo flow

The demo follows the Phase 4 design. It opens cold on someone struggling to type, then shows a tapped sentence being spoken, the profile toggle and the correction flow. It closes on a statistic and the future vision. The word-for-word script is in the Phase 4 output delivered with this document.

## Success metrics

**Technical**

- Tapping, generating and speaking takes under 3 seconds, reliably, across at least 10 test runs in a row before the final demo is recorded.
- The two demo profiles produce measurably different structure or formality from the same input every time.
- The correction flow always returns a different sentence and never repeats the rejected one.

**Judging, against CTRL-V's rubric**

- Impact (30%): after the demo, a judge can say in one sentence who this helps and why it matters.
- Innovation (25%): a judge can tell it apart from a predictive keyboard or chatbot without prompting.
- Technical Implementation (25%): the personalization holds up when someone asks whether it's "real."
- UX (10%) and Presentation (10%): the demo runs under 90 seconds and the core idea is clear with no narration.

## Future expansion

1. **Built into the operating system.** Tap-to-speech would work inside phone calls, messaging and FaceTime, so it follows the user across apps.
2. **Profiles written by caregivers.** Family members or speech-language pathologists (SLPs) could enter names, common phrases and preferred formality, which takes personalization past two demo profiles.
3. **Emergency Mode.** One tap would go from concepts such as Pain and Chest to an emergency sentence and a call to a saved contact, addressing the safety risk described under Problem.
