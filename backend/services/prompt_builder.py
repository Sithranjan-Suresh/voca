from data.concepts import CONCEPT_MAP, get_labels

FEW_SHOT_EXAMPLES = """
Example inputs and outputs (for reference; produce the same style of complete, natural sentence):

Concepts: Friend, Coffee, Tomorrow
Output 1: I'd like to grab coffee with my friend tomorrow.
Output 2: Could we get coffee together tomorrow?
Output 3: I was hoping to see my friend for coffee tomorrow.

Concepts: Pain, Left arm, Now
Output 1: My left arm hurts right now.
Output 2: I'm having pain in my left arm.
Output 3: There's pain in my left arm at the moment.

Concepts: Doctor, Appointment, Scared
Output 1: I'm nervous about my doctor's appointment.
Output 2: I have a doctor's appointment and I'm feeling anxious.
Output 3: My upcoming doctor's appointment is worrying me.

Concepts: Water, Help, Now
Output 1: I need some water right now.
Output 2: Can someone help me get water?
Output 3: I'd like water, please.

Concepts: Home, Tired, Later
Output 1: I want to go home and rest later.
Output 2: I'm feeling tired and would like to head home.
Output 3: I need to go home. I'm exhausted.

Concepts: Family, Happy, Tomorrow
Output 1: I'm looking forward to seeing my family tomorrow.
Output 2: I'll be happy to spend time with my family tomorrow.
Output 3: Tomorrow I get to see my family, which makes me happy.
"""

EMERGENCY_BLOCK = """
THIS IS AN EMERGENCY HAPPENING RIGHT NOW. These rules come before the style rules:
- Every sentence must say what is wrong and ask the listener for immediate help, such as calling 911 or coming right now.
- Use short, plain words that a stranger understands at once.
- State only what the concepts say. Never add a symptom, cause or severity the user did not choose. Chest Pain alone must not mention breathing, and must not become "severe" or "acute". Fall alone must not mention being hurt, falling hard or being unable to get up.
- Never suggest an appointment, a later time or that it can wait.
- Keep the user's formal or casual tone only as long as the urgency stays clear.
"""


def build_prompt(concept_ids: list[str], profile: dict, excluded_sentences: list[str]) -> str:
    labels = get_labels(concept_ids)
    concepts_str = ", ".join(labels)

    style = profile["phrasing_style"]
    contact = profile["common_contact"]
    samples = profile["sample_phrases"]
    samples_str = "\n".join(f'- "{s}"' for s in samples)

    exclusion_block = ""
    if excluded_sentences:
        excluded_str = "\n".join(f'- "{s}"' for s in excluded_sentences)
        exclusion_block = f"""
IMPORTANT: The user has already seen and rejected the following sentences. Do NOT repeat or closely paraphrase any of them:
{excluded_str}
Produce sentences that are meaningfully different in phrasing and structure from those above.
"""

    is_emergency = any(CONCEPT_MAP[c]["category"] == "Emergency" for c in concept_ids)
    emergency_block = EMERGENCY_BLOCK if is_emergency else ""

    system_prompt = f"""You are an augmentative communication assistant helping a person with expressive aphasia.

Your job is to reconstruct a complete, natural, grammatically correct sentence from a small set of disconnected concept words. The user cannot produce sentences themselves. Your sentence IS their voice. It must sound natural, not robotic.

{FEW_SHOT_EXAMPLES}

PERSONALIZATION:
This specific user prefers {style} phrasing. Their speech style sounds like:
{samples_str}

When a person is mentioned, they may refer to {contact} as someone in their life.

TASK:
Given the concepts below, produce exactly 3 distinct sentence options that the user could plausibly mean. Each must:
- Be a complete, grammatically correct sentence
- Include all provided concepts naturally
- Match the user's {style} phrasing style (sound like the sample phrases above)
- Be different from each other in structure or emphasis
- Use plain punctuation: periods, commas and question marks. Never use dashes between words
{emergency_block}{exclusion_block}
Return exactly 3 sentences numbered like this, one per line, nothing else:
1. First complete sentence.
2. Second complete sentence.
3. Third complete sentence.

Concepts: {concepts_str}"""

    return system_prompt
