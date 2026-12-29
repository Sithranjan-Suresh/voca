# Voca: product spec

This is the planning document from the CTRL-V Hackathon. For how the app works today, see the [README](README.md).

## Requirements at submission

1. The user can select 2 to 4 concepts from at least 6 categories (People, Food, Places, Needs, Health, Emotions). Each category has at least 4 to 6 concepts.
2. The user can generate 2 or 3 distinct sentences from the selected concepts within about 3 seconds under normal network conditions.
3. One tap on a generated sentence speaks it aloud.
4. The user can switch between at least 2 predefined profiles, "Alex" (formal) and "Jordan" (casual). The same concepts must produce measurably different phrasing for each.
5. One tap rejects a sentence and returns a different one, never a repeat.
6. A high-contrast toggle visibly changes the interface.
7. Tap targets are large (at least about 44x44px), and the core flow needs little or no typing.
8. The app runs end to end without a developer stepping in, so it can be demoed live or recorded.

## User stories

### US-1: Select concepts

**As a** person with aphasia, **I want to** tap a few concept icons instead of typing or working through deep menus, **so that** I can express an idea without constructing a sentence.

**Acceptance criteria:**

- At least 6 categories are visible on the home screen without scrolling on a standard phone or tablet.
- Tapping a category shows at least 4 to 6 concepts.
- Selected concepts collect in a tray that stays visible before generation, for example "Friend · Coffee · Tomorrow".
- The user can deselect a concept before generating.

### US-2: Generate a sentence

**As a** person with aphasia, **I want to** get a complete, natural sentence from my concepts, **so that** I don't have to produce the grammar, tense or wording.

**Acceptance criteria:**

- Generation starts only when the user taps "Generate". Starting on every tap would send incomplete requests.
- The response has 2 or 3 distinct options.
- It arrives in under about 3 seconds on a stable connection. A loading state appears if it takes longer than about 1 second.
- Sentences are grammatically complete and reflect every tapped concept, with none dropped or invented.

### US-3: Hear it spoken

**As a** person with aphasia, **I want to** have my chosen sentence spoken aloud, **so that** I can communicate without relying on my own speech.

**Acceptance criteria:**

- One tap on a sentence starts playback.
- Playback begins within 1 second of the tap.
- The text stays on screen during playback for users who like to read along.

### US-4: Sound like me

**As a** person with aphasia who has their own way of speaking, **I want to** get sentences phrased the way I talk, **so that** the output sounds like me.

**Acceptance criteria:**

- At least 2 profiles exist. Each has its own phrasing style (formal and indirect, or casual and direct) and at least one personal detail, such as a common contact's name.
- Switching profiles and regenerating from the same concepts changes the phrasing style, such as "Could you please..." and "Can you...", as well as the surface wording.
- The difference comes from profile data in the generation request. A hardcoded table of sentences for each profile doesn't count.

### US-5: Correct a sentence

**As a** person with aphasia, **I want to** reject a wrong sentence and get another try, **so that** I control what is communicated even when the AI's first guess is wrong.

**Acceptance criteria:**

- Every generated sentence has a visible one-tap control, such as 👎.
- Tapping it returns a sentence that isn't identical to the rejected one.
- The user doesn't have to tap the original concepts again.

### US-6: See and tap easily

**As a** person with visual or cognitive accessibility needs, **I want to** use high contrast and large targets, **so that** I can use the interface whatever my eyesight or motor precision.

**Acceptance criteria:**

- A visible toggle switches the whole interface to a high-contrast color scheme.
- All main controls meet the minimum target size in both modes.
- The setting lasts for the session. It doesn't have to survive an app restart for the hackathon.

## Edge cases

- **Fewer than 2 concepts when Generate is tapped:** disable the button or show a short prompt ("Select at least 2 ideas"). Don't send an incomplete request to the LLM.
- **The LLM request fails or times out:** show a clear way to retry, never a blank screen or silent failure. This is critical for a live demo.
- **Speech is unsupported or blocked by autoplay rules:** show a "tap to speak" control, since some browsers require a tap before playing audio.
- **Repeated 👎 taps:** don't return to a sentence already rejected in the same generation cycle.
- **Sparse or ambiguous concepts,** such as only emotions with no subject: still return a reasonable, complete sentence. Check this in prompt testing (Task 5 in the roadmap) and avoid special-case code.
- **No profile selected:** default to one, such as "Jordan", so the user can start right away.

## Feature priority

| Feature | Priority | Notes |
|---|---|---|
| Concept selection (6 categories) | P0 | Blocks the demo. Nothing works without it. |
| Sentence generation (2 or 3 options) | P0 | Blocks the demo. This is the core of the product. |
| Speech output | P0 | Blocks the demo. The pitch depends on hearing the sentence. |
| Live personalization (2 profiles) | P0 | Blocks the demo. The roadmap rates it the highest-value feature. |
| Correction flow (👎 regenerates) | P0 | Blocks the demo. The script shows a wrong guess being fixed. |
| High-contrast toggle | P1 | Helps the UX score and accessibility credibility. The demo survives without it, but keep it if time allows. |
| Loading and error states | P1 | A failed live demo with no error state is worse than a slightly slower one. |
| Large-target styling pass | P1 | Affects UX and Presentation scores. Do it after the P0s work. |
| Custom category icons and branding | P2 | Cut first if time runs short. |
| Categories or concepts beyond the 6x4 minimum | P2 | Anything the demo script doesn't use adds risk without adding score. |
| Caregiver-editable profiles | Out of scope | Deferred to Future expansion in full_context.md. |
| Emergency Mode (Quick Emergency panel and one-concept generation) | P0 | Built. Five pre-written phrases with instant speech and no AI wait. |
| Offline mode and eye-tracking | Out of scope | Deferred to Future expansion in full_context.md. |
