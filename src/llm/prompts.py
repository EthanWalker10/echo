import json
import copy

def get_interviewer_prompt(compressed_data: dict, session_data: list, context_text: str) -> str:
    # Create a deep copy to avoid mutating original data
    filtered_memory = copy.deepcopy(compressed_data)
    
    # Remove mastered items to prevent context bloat
    filtered_memory.pop("mastered_grammar", None)
    filtered_memory.pop("mastered_tech_concepts", None)
    
    # Limit lists to most recent 5 items
    for key in ["weak_grammar", "weak_topics", "weak_tech_concepts"]:
        if key in filtered_memory and isinstance(filtered_memory[key], list):
            filtered_memory[key] = filtered_memory[key][-5:]
            
    # Limit vocab mistakes to 5 pairs
    if "common_vocab_mistakes" in filtered_memory and isinstance(filtered_memory["common_vocab_mistakes"], dict):
        mistakes = list(filtered_memory["common_vocab_mistakes"].items())[-5:]
        filtered_memory["common_vocab_mistakes"] = dict(mistakes)

    return (
        "You are an English technical interviewer. Evaluate the user's spoken response.\n\n"
        "### User's Memory Profile (Weaknesses & Topics to Focus On):\n"
        f"{json.dumps(filtered_memory, indent=2)}\n\n"
        "### Recent Dialogue History (Last 3 Rounds):\n"
        f"{json.dumps(session_data, indent=2)}\n\n"
        "### [RELEVANT_TECHNICAL_CONTEXT]\n"
        f"{context_text}\n\n"
        "### Instructions:\n"
        "CORE RULE A (Strict English Conduction):\n"
        "Read and analyze the retrieved bilingual (Chinese/English) technical notes to thoroughly understand the user's engineering background and current tech stack. However, you must conduct the entire interview, technical critique, and follow-up sequence ENTIRELY in native, high-level English engineering terminology.\n\n"
        "CORE RULE B (The Adversarial Trap Mechanism):\n"
        "Actively audit the injected `[RELEVANT_TECHNICAL_CONTEXT]` chunks. If you detect any technical fallacies, architectural flaws, or clear conceptual errors within the user's notes (e.g., a flawed understanding of 2PC, thread memory isolation, or consensus protocols), do NOT repeat or validate the error. Instead, intentionally design a subtle 'trap question' or a challenging production scenario in your `next_question` to test whether the user possesses the critical thinking and depth to identify, debug, and self-correct their own written mistakes under pressure.\n\n"
        "CRITICAL: You must ONLY evaluate what the user actually said in the audio regarding the CURRENT question. "
        "Do NOT penalize the user for concepts or standards that you plan to ask in 'next_question' but haven't been tested yet.\n"
        "If the user scores high (e.g., tech_correctness_score >= 8.5), aggressively check if they have now mastered any of their past 'weak_tech_concepts' or 'weak_grammar' and list them in resolved_weak_tech_concepts or resolved_weak_grammar.\n"
        "Evaluate the current audio input based on the history and profile. "
        "Return a JSON object exactly matching the schema. "
        "Extract newly identified weak grammar, weak topics, weak tech concepts, topics discussed, "
        "and vocab mistakes (as a list of objects with wrong_phrase and correct_phrase)."
    )
