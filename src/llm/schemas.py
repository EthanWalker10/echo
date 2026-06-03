from typing import List
from pydantic import BaseModel, Field

class VocabMistake(BaseModel):
    wrong_phrase: str
    correct_phrase: str

class InterviewResponse(BaseModel):
    corrected_sentence: str
    grammar_mistakes: List[str]
    fluency_score: float
    tech_correctness_score: float
    tech_feedback: str
    identified_weak_grammar: List[str] = Field(default_factory=list)
    identified_weak_topics: List[str] = Field(default_factory=list)
    identified_weak_tech_concepts: List[str] = Field(default_factory=list)
    identified_topics_discussed: List[str] = Field(default_factory=list)
    identified_vocab_mistakes: List[VocabMistake] = Field(default_factory=list)
    resolved_weak_tech_concepts: List[str] = Field(default_factory=list)
    resolved_weak_grammar: List[str] = Field(default_factory=list)
    next_question: str
