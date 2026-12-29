# Voca: engineering spec

This is the planning document from the CTRL-V Hackathon. It covers design only and contains no code. An engineer should be able to build from it without making further architecture decisions. For how the app works today, see the [README](README.md).

The whole stack is on free tiers, with no paid API keys, hosting or speech.

## 1. Architecture

1. **Browser:** a React single-page app with the concept grid, profile toggle and speech. Speech uses the Web Speech API and runs entirely in the browser.
2. **Backend:** a FastAPI server on Render or Railway's free tier. The browser calls it over HTTPS. It has the `/generate` endpoint, the static profile data and the prompt construction.
3. **Groq API (free tier):** the backend calls it over HTTPS to run a Llama 3.x model.

Everything runs through one chain, from frontend to backend to Groq. Keeping speech in the browser costs nothing and removes a third-party service from the most important moment of the demo, when the sentence is spoken.

**The hackathon version needs no database.** Two demo profiles can live as static data in the backend. That avoids setting up, seeding and connecting a database under time pressure, and removes one more thing that could fail in a live demo.

## 2. Data model

Nothing is stored permanently. Two static structures are defined as backend constants. Only their shape is shown here.

### Profile

```
Profile {
  id: string                 // e.g. "alex", "jordan"
  display_name: string       // e.g. "Alex"
  phrasing_style: string     // "formal" | "casual", drives the prompt instruction
  common_contact: string     // e.g. "my roommate Sam", added as example context
  sample_phrases: string[]   // 2 or 3 short sentences in this profile's voice,
                             // used as few-shot examples in the prompt (see section 5)
}
```

### ConceptTag

```
ConceptTag {
  id: string          // e.g. "friend", "coffee", "tomorrow"
  category: string    // "People" | "Food" | "Places" | "Needs" | "Health" | "Emotions"
  label: string       // display label, e.g. "Friend"
  icon: string        // emoji or icon reference for the frontend
}
```

Concepts are a static list with at least 6 categories of 4 to 6 tags each, or 24 to 36 in total. They can be embedded in the frontend or served from a small `/concepts` endpoint. Embedding is recommended. It is simpler and saves a network call, and concept data doesn't change per user.

The request and response shapes for `/generate` are in section 3. They aren't stored.

## 3. API design

### Base URL

The backend runs on Render or Railway's free tier, for example `https://voca-api.onrender.com`.

### Authentication

**None.** This is a single-user demo with no login. The Groq API key is an environment variable on the backend and is never sent to the browser.

### `POST /generate`

Returns 2 or 3 sentence options for the tapped concepts and active profile.

**Request body:**

```json
{
  "profile_id": "alex",
  "concept_ids": ["friend", "coffee", "tomorrow"],
  "excluded_sentences": []   // optional, filled in when the user rejects a sentence
                             // so it isn't returned again
}
```

**Response (200):**

```json
{
  "sentences": [
    "I'd like to grab coffee with my friend tomorrow.",
    "Could we get coffee together tomorrow?",
    "I was hoping to see my friend for coffee tomorrow."
  ]
}
```

**Error (4xx/5xx):**

```json
{
  "error": "generation_failed",
  "message": "Could not generate a sentence. Please try again."
}
```

The frontend shows the retry state from the edge cases in product_spec.md. It must never leave a blank or frozen screen.

**Validation:**

- `concept_ids` needs at least 2 entries. With fewer, the backend returns a 400 and a clear message. The frontend should stop the request before it is sent (see US-2).
- `profile_id` must match a known profile. If it is missing or invalid, the backend uses a default such as "jordan" so the demo keeps going.

### `GET /concepts` (optional)

Returns the concept list grouped by category. Only needed if the frontend doesn't embed the data. Embedding is recommended, since it removes a network call during the demo.

### `GET /profiles`

Returns each profile's id and display name, without the prompt data, so the frontend can draw the toggle. This is low priority. Hardcoding two names in the frontend is also fine.

## 4. Frontend

**Framework:** React, with Create React App or Vite. Vite is recommended because it is faster to work with during the hackathon.

### Components

```
App
  ProfileToggle            switches between Alex and Jordan
  ContrastModeToggle       switches the high-contrast theme
  CategoryGrid             shows 6 category tiles
    CategoryPanel          opens on tap and shows that category's concepts
      ConceptIcon          one concept, selected or not
  SelectionTray            selected concepts and the Generate button
  GenerationResultPanel
    SentenceOption         one of the 2 or 3 sentences
      SpeakButton          plays it with the Web Speech API
      RejectButton         👎 regenerates
    LoadingState / ErrorState
  ToastOrInlineMessage     e.g. "Select at least 2 ideas"
```

### Routing

None. The app is a single screen, and everything from opening a category to showing results happens in one view. Leaving out React Router reduces complexity and demo risk.

### State

React's `useState` or `useReducer` is enough for an app this size. No Redux or other state library is needed. Suggested state in `App`:

```
{
  activeProfileId: string,
  contrastMode: boolean,
  selectedConceptIds: string[],
  generationStatus: "idle" | "loading" | "success" | "error",
  sentenceOptions: string[],
  rejectedSentences: string[]   // kept for each generation cycle and sent as
                                // excluded_sentences when regenerating
}
```

### Speech

Use the browser's `SpeechSynthesis` API. When the user taps SpeakButton, create an utterance from the sentence and play it. Some browsers only allow audio after a tap, so always start speech directly from the tap event and never after an async delay. Otherwise it could fail silently in the live demo.

## 5. Backend

**Framework:** FastAPI (Python), chosen because it is quick to build with and was already in the original concept document.

### Structure

One small service, with no queue or worker processes:

```
main.py                  FastAPI app and route registration
routes/
  generate.py            POST /generate
  profiles.py            GET /profiles (optional)
data/
  profiles.py            static profiles (Alex, Jordan)
  concepts.py            static concepts (only if /concepts is used)
services/
  prompt_builder.py      builds the prompt from concept_ids and the profile
  groq_client.py         calls the Groq API
```

### Building the prompt

This is the most important engineering in the project. It makes the personalization real, and the Technical Implementation and Innovation scores depend on it.

1. Turn `concept_ids` into labels. `["friend", "coffee", "tomorrow"]` becomes `["Friend", "Coffee", "Tomorrow"]`.
2. Look up the full profile for `profile_id`: phrasing style, common contact and sample phrases.
3. Write a system prompt that:
   - Asks the model to reconstruct a natural, complete sentence from separate concept words. It says this is for an augmentative communication tool and isn't open-ended chat.
   - Includes 5 to 10 fixed examples from the original pitch, such as Friend/Coffee/Tomorrow ("I'd like to grab coffee with my friend tomorrow") and Pain/Left Arm/Now ("My left arm hurts right now"), to set the format and tone.
   - States the profile's `phrasing_style` as an instruction, for example "This user prefers formal, polite phrasing such as 'Could you please...'" or "This user prefers direct, casual phrasing such as 'Can you...'".
   - Adds 2 or 3 of the profile's `sample_phrases`, so the model has real examples of the style as well as a word like "formal."
   - When `excluded_sentences` isn't empty, tells the model not to repeat those sentences and to offer a meaningfully different phrasing or interpretation.
4. Ask for 2 or 3 sentences in one call. A single call that returns a small JSON array is better than several round trips, given the target of about 3 seconds.
5. Send the prompt to a fast Llama 3.x model on Groq's free tier, parse the reply into 2 or 3 strings, and return them in the format from section 3.

`phrasing_style` and `sample_phrases` differ between profiles and go into the prompt, so an engineer or judge can read the code and confirm there is no hardcoded table of sentences. That answers the Phase 2 criticism: "if a judge asks a probing question, that unravels fast."

### Error handling

- Catch failures from Groq, including timeouts, rate limits and malformed replies. Return the error format from section 3, never a stack trace or an unhandled 500.
- Set a timeout of about 8 to 10 seconds on the Groq call. If it hangs, show the retry state so the demo can continue.

## 6. External services

| Service | Purpose | Cost | Notes |
|---|---|---|---|
| Groq API | Generates sentences | Free tier | Backend only. The key is an environment variable and never reaches the frontend. |
| Web Speech API (`SpeechSynthesis`) | Speaks sentences | Free, built into browsers | No key and no external call. |
| Vercel or Netlify | Hosts the frontend | Free tier | Deploys from GitHub on every push. |
| Render or Railway | Hosts the backend | Free tier | May sleep when idle. See section 7. |

CTRL-V listed no sponsors in the Phase 1 analysis, so no sponsor APIs apply. Nothing here needs a paid service.

## 7. Deployment

At submission:

- The React app is on Vercel or Netlify's free tier at a public URL, such as `voca-hackathon.vercel.app`, with no login.
- The FastAPI app is on Render or Railway's free tier, with a public URL the frontend calls for `/generate`.
- `GROQ_API_KEY` is set in the backend host's dashboard and never committed.
- CORS on the backend allows requests from the deployed frontend.

**Cold starts:** Render and Railway's free tiers commonly shut down an idle backend, so the first request afterward takes several extra seconds. Send a warm-up request a minute or two before recording or presenting so the demo stays near the 3-second target. Put this step on the pre-demo checklist.

**Repository:** one repo with two folders that deploy separately.

```
/frontend      deployed to Vercel or Netlify
/backend       deployed to Render or Railway
README.md      setup, tech stack and a link to the demo video
```

This covers CTRL-V's required materials: a GitHub link, a list of technologies and a working project link.
