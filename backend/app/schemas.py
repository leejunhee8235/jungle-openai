from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    email: EmailStr
    name: str
    password: str = Field(min_length=6)
    interests: list[str] = []


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    name: str
    role: str
    profile_image: str
    interests: list[str]


class OptionIn(BaseModel):
    text: str
    is_correct: bool = False


class QuestionIn(BaseModel):
    prompt: str
    question_type: str = "multiple_choice"
    correct_answer: str
    explanation: str = ""
    options: list[OptionIn] = []


class QuizCreate(BaseModel):
    title: str
    description: str = ""
    category: str = "General"
    difficulty: str = "medium"
    question_type: str = "multiple_choice"
    tags: list[str] = []
    status: str = "published"
    is_ai_generated: bool = False
    questions: list[QuestionIn]


class QuizUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    category: str | None = None
    difficulty: str | None = None
    status: str | None = None
    tags: list[str] | None = None
    questions: list[QuestionIn] | None = None


class OptionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    text: str
    is_correct: bool
    order: int


class QuestionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    prompt: str
    question_type: str
    correct_answer: str
    explanation: str
    order: int
    options: list[OptionOut]


class QuizOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    category: str
    difficulty: str
    question_type: str
    status: str
    is_ai_generated: bool
    tags: list[str]
    times_taken: int
    average_score: float
    author: UserOut
    questions: list[QuestionOut] = []


class SubmitAnswer(BaseModel):
    question_id: int
    answer: str


class SubmitRequest(BaseModel):
    answers: list[SubmitAnswer]


class QuizReportCreate(BaseModel):
    reason: str = Field(min_length=3, max_length=500)


class AttemptOut(BaseModel):
    id: int
    quiz_id: int
    score: float
    total_questions: int
    answers: list[dict]


class AIDraftRequest(BaseModel):
    topic: str
    difficulty: str = "medium"
    count: int = Field(default=3, ge=1, le=10)
    question_type: str = "multiple_choice"


class AIEditRequest(BaseModel):
    instruction: str = "Improve clarity and explanations."


class AIReviewRequest(BaseModel):
    quiz: QuizCreate


class TutorRequest(BaseModel):
    quiz_id: int
    attempt_id: int


class DocumentQuizRequest(BaseModel):
    document_id: int
    topic: str = "Uploaded material"
    count: int = Field(default=3, ge=1, le=10)


class ImprovementRequestIn(BaseModel):
    request: str
    priority: str = "medium"
