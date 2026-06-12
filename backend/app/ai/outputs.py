from pydantic import BaseModel, Field


class QuizDraftQuestion(BaseModel):
    prompt: str
    options: list[str] = Field(default_factory=list)
    correct_answer: str
    explanation: str


class QuizDraftOutput(BaseModel):
    title: str
    description: str
    category: str
    difficulty: str
    questions: list[QuizDraftQuestion]


class QuizEditOutput(BaseModel):
    title: str
    description: str
    changes: list[str]


class QuizReviewOutput(BaseModel):
    approved: bool
    quality_score: int = Field(ge=0, le=100)
    issues: list[str]
    suggestions: list[str]


class TutorOutput(BaseModel):
    summary: str
    next_steps: list[str]


class RecommendationOutput(BaseModel):
    quiz_ids: list[int]
    rationale: str
