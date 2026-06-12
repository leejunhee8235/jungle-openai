from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from app import models, schemas
from app.ai.agents.quiz_agents import (
    run_quiz_creator,
    run_quiz_editor,
    run_quiz_review,
    run_recommendations,
    run_tutor,
)
from app.ai.outputs import QuizDraftOutput
from app.ai.tools.formatters import format_improvement_issue
from app.ai.tools.retrieval import chunk_text, cosine_similarity, deterministic_embedding
from app.db import get_db
from app.security import create_access_token, get_current_user, hash_password, is_admin_user, require_admin, require_owner_or_admin, verify_password

router = APIRouter()

PROFILE_IMAGES = [
    "https://images.unsplash.com/photo-1518531933037-91b2f5f229cc?auto=format&fit=crop&w=320&q=80",
    "https://images.unsplash.com/photo-1501004318641-b39e6451bec6?auto=format&fit=crop&w=320&q=80",
    "https://images.unsplash.com/photo-1533038590840-1cde6e668a91?auto=format&fit=crop&w=320&q=80",
]


def _load_quiz(db: Session, quiz_id: int) -> models.Quiz:
    quiz = db.scalar(
        select(models.Quiz)
        .where(models.Quiz.id == quiz_id)
        .options(selectinload(models.Quiz.author), selectinload(models.Quiz.questions).selectinload(models.QuizQuestion.options))
    )
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    return quiz


def _replace_questions(db: Session, quiz: models.Quiz, questions: list[schemas.QuestionIn]) -> None:
    quiz.questions.clear()
    db.flush()
    for q_index, question_in in enumerate(questions):
        question = models.QuizQuestion(
            quiz=quiz,
            prompt=question_in.prompt,
            question_type=question_in.question_type,
            correct_answer=question_in.correct_answer,
            explanation=question_in.explanation,
            order=q_index,
        )
        for o_index, option_in in enumerate(question_in.options):
            question.options.append(models.QuizOption(text=option_in.text, is_correct=option_in.is_correct, order=o_index))
        quiz.questions.append(question)


@router.post("/auth/register", response_model=schemas.Token)
def register(payload: schemas.UserCreate, db: Session = Depends(get_db)) -> schemas.Token:
    if db.scalar(select(models.User).where(models.User.email == payload.email)):
        raise HTTPException(status_code=400, detail="Email already registered")
    user = models.User(
        email=payload.email,
        name=payload.name,
        hashed_password=hash_password(payload.password),
        role="user",
        profile_image=PROFILE_IMAGES[hash(payload.email) % len(PROFILE_IMAGES)],
        interests=payload.interests,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return schemas.Token(access_token=create_access_token(str(user.id)))


@router.post("/auth/login", response_model=schemas.Token)
def login(payload: schemas.LoginRequest, db: Session = Depends(get_db)) -> schemas.Token:
    user = db.scalar(select(models.User).where(models.User.email == payload.email))
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return schemas.Token(access_token=create_access_token(str(user.id)))


@router.get("/auth/me", response_model=schemas.UserOut)
def me(current_user: models.User = Depends(get_current_user)) -> dict:
    return {
        "id": current_user.id,
        "email": current_user.email,
        "name": current_user.name,
        "role": "admin" if is_admin_user(current_user) else "user",
        "profile_image": current_user.profile_image,
        "interests": current_user.interests,
    }


@router.get("/quizzes", response_model=list[schemas.QuizOut])
def list_quizzes(
    q: str = "",
    category: str = "",
    difficulty: str = "",
    db: Session = Depends(get_db),
) -> list[models.Quiz]:
    stmt = (
        select(models.Quiz)
        .where(models.Quiz.status == "published")
        .options(selectinload(models.Quiz.author), selectinload(models.Quiz.questions).selectinload(models.QuizQuestion.options))
        .order_by(models.Quiz.created_at.desc())
    )
    if q:
        like = f"%{q}%"
        stmt = stmt.where(or_(models.Quiz.title.ilike(like), models.Quiz.description.ilike(like)))
    if category:
        stmt = stmt.where(models.Quiz.category == category)
    if difficulty:
        stmt = stmt.where(models.Quiz.difficulty == difficulty)
    return list(db.scalars(stmt))


@router.post("/quizzes", response_model=schemas.QuizOut)
def create_quiz(
    payload: schemas.QuizCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
) -> models.Quiz:
    quiz = models.Quiz(
        title=payload.title,
        description=payload.description,
        category=payload.category,
        difficulty=payload.difficulty,
        question_type=payload.question_type,
        status=payload.status,
        is_ai_generated=payload.is_ai_generated,
        tags=payload.tags,
        author_id=current_user.id,
    )
    db.add(quiz)
    _replace_questions(db, quiz, payload.questions)
    db.commit()
    return _load_quiz(db, quiz.id)


@router.get("/quizzes/{quiz_id}", response_model=schemas.QuizOut)
def get_quiz(quiz_id: int, db: Session = Depends(get_db)) -> models.Quiz:
    quiz = _load_quiz(db, quiz_id)
    if quiz.status != "published":
        raise HTTPException(status_code=404, detail="Quiz not found")
    return quiz


@router.patch("/quizzes/{quiz_id}", response_model=schemas.QuizOut)
def update_quiz(
    quiz_id: int,
    payload: schemas.QuizUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
) -> models.Quiz:
    quiz = _load_quiz(db, quiz_id)
    require_owner_or_admin(quiz.author_id, current_user)
    for field in ["title", "description", "category", "difficulty", "status", "tags"]:
        value = getattr(payload, field)
        if value is not None:
            setattr(quiz, field, value)
    if payload.questions is not None:
        _replace_questions(db, quiz, payload.questions)
    db.commit()
    return _load_quiz(db, quiz_id)


@router.delete("/quizzes/{quiz_id}")
def delete_quiz(
    quiz_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
) -> dict:
    quiz = _load_quiz(db, quiz_id)
    require_owner_or_admin(quiz.author_id, current_user)
    db.delete(quiz)
    db.commit()
    return {"ok": True}


@router.post("/quizzes/{quiz_id}/publish", response_model=schemas.QuizOut)
def publish_quiz(
    quiz_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
) -> models.Quiz:
    quiz = _load_quiz(db, quiz_id)
    require_owner_or_admin(quiz.author_id, current_user)
    quiz.status = "published"
    db.commit()
    return _load_quiz(db, quiz_id)


@router.get("/quizzes/{quiz_id}/solve", response_model=schemas.QuizOut)
def solve_quiz(quiz_id: int, db: Session = Depends(get_db)) -> models.Quiz:
    return get_quiz(quiz_id, db)


@router.post("/quizzes/{quiz_id}/submit", response_model=schemas.AttemptOut)
def submit_quiz(
    quiz_id: int,
    payload: schemas.SubmitRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
) -> dict:
    quiz = _load_quiz(db, quiz_id)
    submitted = {answer.question_id: answer.answer.strip() for answer in payload.answers}
    answers: list[models.QuizAnswer] = []
    correct_count = 0
    for question in quiz.questions:
        is_correct = submitted.get(question.id, "").lower() == question.correct_answer.strip().lower()
        correct_count += int(is_correct)
        answers.append(
            models.QuizAnswer(
                question_id=question.id,
                submitted_answer=submitted.get(question.id, ""),
                is_correct=is_correct,
                feedback=question.explanation,
            )
        )
    total = max(1, len(quiz.questions))
    score = round(correct_count / total * 100, 2)
    attempt = models.QuizAttempt(user_id=current_user.id, quiz_id=quiz_id, score=score, total_questions=len(quiz.questions), answers=answers)
    quiz.average_score = round(((quiz.average_score * quiz.times_taken) + score) / (quiz.times_taken + 1), 2)
    quiz.times_taken += 1
    db.add(attempt)
    db.commit()
    db.refresh(attempt)
    return {
        "id": attempt.id,
        "quiz_id": quiz_id,
        "score": score,
        "total_questions": len(quiz.questions),
        "answers": [
            {"question_id": answer.question_id, "submitted_answer": answer.submitted_answer, "is_correct": answer.is_correct, "feedback": answer.feedback}
            for answer in attempt.answers
        ],
    }


@router.get("/attempts/{attempt_id}/result", response_model=schemas.AttemptOut)
def get_result(
    attempt_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
) -> dict:
    attempt = db.get(models.QuizAttempt, attempt_id)
    if not attempt:
        raise HTTPException(status_code=404, detail="Attempt not found")
    require_owner_or_admin(attempt.user_id, current_user)
    return {
        "id": attempt.id,
        "quiz_id": attempt.quiz_id,
        "score": attempt.score,
        "total_questions": attempt.total_questions,
        "answers": [
            {"question_id": answer.question_id, "submitted_answer": answer.submitted_answer, "is_correct": answer.is_correct, "feedback": answer.feedback}
            for answer in attempt.answers
        ],
    }


@router.get("/users/me/quizzes", response_model=list[schemas.QuizOut])
def my_quizzes(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)) -> list[models.Quiz]:
    return list(
        db.scalars(
            select(models.Quiz)
            .where(models.Quiz.author_id == current_user.id)
            .options(selectinload(models.Quiz.author), selectinload(models.Quiz.questions).selectinload(models.QuizQuestion.options))
        )
    )


@router.get("/favorites", response_model=list[schemas.QuizOut])
def favorites(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)) -> list[models.Quiz]:
    stmt = (
        select(models.Quiz)
        .join(models.FavoriteQuiz, models.FavoriteQuiz.quiz_id == models.Quiz.id)
        .where(models.FavoriteQuiz.user_id == current_user.id)
        .options(selectinload(models.Quiz.author), selectinload(models.Quiz.questions).selectinload(models.QuizQuestion.options))
    )
    return list(db.scalars(stmt))


@router.post("/favorites/{quiz_id}")
def add_favorite(quiz_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)) -> dict:
    _load_quiz(db, quiz_id)
    existing = db.scalar(select(models.FavoriteQuiz).where(models.FavoriteQuiz.user_id == current_user.id, models.FavoriteQuiz.quiz_id == quiz_id))
    if not existing:
        db.add(models.FavoriteQuiz(user_id=current_user.id, quiz_id=quiz_id))
        db.commit()
    return {"ok": True}


@router.delete("/favorites/{quiz_id}")
def remove_favorite(quiz_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)) -> dict:
    existing = db.scalar(select(models.FavoriteQuiz).where(models.FavoriteQuiz.user_id == current_user.id, models.FavoriteQuiz.quiz_id == quiz_id))
    if existing:
        db.delete(existing)
        db.commit()
    return {"ok": True}


@router.post("/quizzes/{quiz_id}/report")
def report_quiz_for_quiz(
    quiz_id: int,
    payload: schemas.QuizReportCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
) -> dict:
    _load_quiz(db, quiz_id)
    db.add(models.QuizReport(quiz_id=quiz_id, reporter_id=current_user.id, reason=payload.reason))
    db.commit()
    return {"ok": True}


@router.post("/reports")
def report_quiz(quiz_id: int, reason: str, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)) -> dict:
    _load_quiz(db, quiz_id)
    db.add(models.QuizReport(quiz_id=quiz_id, reporter_id=current_user.id, reason=reason))
    db.commit()
    return {"ok": True}


@router.get("/admin/stats")
def admin_stats(db: Session = Depends(get_db), _: models.User = Depends(require_admin)) -> dict:
    return {
        "users": db.scalar(select(func.count(models.User.id))) or 0,
        "quizzes": db.scalar(select(func.count(models.Quiz.id))) or 0,
        "reports": db.scalar(select(func.count(models.QuizReport.id))) or 0,
        "reviewQueue": db.scalar(select(func.count(models.ReviewQueueItem.id)).where(models.ReviewQueueItem.status == "pending")) or 0,
    }


@router.get("/admin/users", response_model=list[schemas.UserOut])
def admin_users(db: Session = Depends(get_db), _: models.User = Depends(require_admin)) -> list[models.User]:
    return list(db.scalars(select(models.User).order_by(models.User.created_at.desc())))


@router.patch("/admin/users/{user_id}", response_model=schemas.UserOut)
def admin_update_user(user_id: int, role: str | None = None, is_active: bool | None = None, db: Session = Depends(get_db), _: models.User = Depends(require_admin)) -> models.User:
    user = db.get(models.User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if role:
        if role not in {"user", "admin"}:
            raise HTTPException(status_code=400, detail="Invalid role")
        user.role = role
    if is_active is not None:
        user.is_active = is_active
    db.commit()
    db.refresh(user)
    return user


@router.get("/admin/quizzes", response_model=list[schemas.QuizOut])
def admin_quizzes(db: Session = Depends(get_db), _: models.User = Depends(require_admin)) -> list[models.Quiz]:
    return list(db.scalars(select(models.Quiz).options(selectinload(models.Quiz.author), selectinload(models.Quiz.questions).selectinload(models.QuizQuestion.options))))


@router.patch("/admin/quizzes/{quiz_id}", response_model=schemas.QuizOut)
def admin_update_quiz(quiz_id: int, status: str, db: Session = Depends(get_db), _: models.User = Depends(require_admin)) -> models.Quiz:
    quiz = _load_quiz(db, quiz_id)
    quiz.status = status
    db.commit()
    return _load_quiz(db, quiz_id)


@router.get("/admin/reports")
def admin_reports(db: Session = Depends(get_db), _: models.User = Depends(require_admin)) -> list[dict]:
    stmt = (
        select(models.QuizReport, models.Quiz.title, models.User.email)
        .join(models.Quiz, models.Quiz.id == models.QuizReport.quiz_id)
        .join(models.User, models.User.id == models.QuizReport.reporter_id)
        .order_by(models.QuizReport.created_at.desc())
    )
    return [
        {
            "id": report.id,
            "quiz_id": report.quiz_id,
            "quiz_title": quiz_title,
            "reporter_email": reporter_email,
            "reason": report.reason,
            "status": report.status,
            "created_at": report.created_at,
        }
        for report, quiz_title, reporter_email in db.execute(stmt)
    ]


@router.patch("/admin/reports/{report_id}")
def admin_update_report(report_id: int, status: str, db: Session = Depends(get_db), _: models.User = Depends(require_admin)) -> dict:
    report = db.get(models.QuizReport, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    report.status = status
    db.commit()
    return {"ok": True}


@router.get("/admin/review-queue")
def review_queue(db: Session = Depends(get_db), _: models.User = Depends(require_admin)) -> list[dict]:
    return [{"id": item.id, "quiz_id": item.quiz_id, "source": item.source, "payload": item.payload, "status": item.status} for item in db.scalars(select(models.ReviewQueueItem))]


@router.patch("/admin/review-queue/{item_id}")
def update_review_queue(item_id: int, status: str, db: Session = Depends(get_db), _: models.User = Depends(require_admin)) -> dict:
    item = db.get(models.ReviewQueueItem, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Review item not found")
    item.status = status
    db.commit()
    return {"ok": True}


@router.post("/admin/improvement-requests")
def create_improvement_request(
    payload: schemas.ImprovementRequestIn,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_admin),
) -> dict:
    issue_spec = format_improvement_issue(payload.request, payload.priority)
    item = models.AdminImprovementRequest(requester_id=current_user.id, raw_request=payload.request, issue_spec=issue_spec, priority=payload.priority)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"id": item.id, "issue_spec": issue_spec}


@router.post("/ai/quizzes/draft")
async def ai_draft(payload: schemas.AIDraftRequest, current_user: models.User = Depends(get_current_user)) -> QuizDraftOutput:
    return await run_quiz_creator(payload.topic, payload.difficulty, payload.count, payload.question_type)


@router.post("/ai/quizzes/{quiz_id}/edit")
async def ai_edit(quiz_id: int, payload: schemas.AIEditRequest, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    quiz = _load_quiz(db, quiz_id)
    require_owner_or_admin(quiz.author_id, current_user)
    return await run_quiz_editor(quiz.title, quiz.description, payload.instruction)


@router.post("/ai/quizzes/review")
async def ai_review(payload: schemas.AIReviewRequest, current_user: models.User = Depends(get_current_user)):
    return await run_quiz_review(payload.model_dump())


@router.post("/ai/tutor/explain")
async def ai_tutor(payload: schemas.TutorRequest, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    attempt = db.get(models.QuizAttempt, payload.attempt_id)
    if not attempt:
        raise HTTPException(status_code=404, detail="Attempt not found")
    require_owner_or_admin(attempt.user_id, current_user)
    return await run_tutor({"quiz_id": payload.quiz_id, "attempt_id": payload.attempt_id, "score": attempt.score})


@router.get("/ai/recommendations")
async def ai_recommendations(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    candidates = [{"id": quiz.id, "title": quiz.title, "category": quiz.category} for quiz in db.scalars(select(models.Quiz).where(models.Quiz.status == "published"))]
    return await run_recommendations({"interests": current_user.interests, "candidates": candidates})


@router.post("/documents")
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)) -> dict:
    raw = await file.read()
    if file.filename.lower().endswith(".pdf"):
        try:
            from io import BytesIO
            from pypdf import PdfReader

            reader = PdfReader(BytesIO(raw))
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as exc:
            raise HTTPException(status_code=400, detail="Could not extract PDF text") from exc
    else:
        text = raw.decode("utf-8", errors="ignore")
    document = models.Document(owner_id=current_user.id, filename=file.filename, content_type=file.content_type or "text/plain")
    for index, chunk in enumerate(chunk_text(text)):
        document.chunks.append(models.DocumentChunk(text=chunk, embedding=deterministic_embedding(chunk), source_label=f"{file.filename}#{index + 1}", order=index))
    db.add(document)
    db.commit()
    db.refresh(document)
    return {"id": document.id, "filename": document.filename, "chunks": len(document.chunks)}


@router.get("/documents")
def list_documents(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)) -> list[dict]:
    return [{"id": doc.id, "filename": doc.filename, "status": doc.status} for doc in db.scalars(select(models.Document).where(models.Document.owner_id == current_user.id))]


@router.get("/documents/{document_id}")
def get_document(document_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)) -> dict:
    doc = db.get(models.Document, document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    require_owner_or_admin(doc.owner_id, current_user)
    return {"id": doc.id, "filename": doc.filename, "chunks": [{"id": chunk.id, "text": chunk.text, "source_label": chunk.source_label} for chunk in doc.chunks]}


@router.post("/ai/quizzes/from-document")
async def ai_from_document(payload: schemas.DocumentQuizRequest, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    doc = db.get(models.Document, payload.document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    require_owner_or_admin(doc.owner_id, current_user)
    query = deterministic_embedding(payload.topic)
    ranked = sorted(doc.chunks, key=lambda chunk: cosine_similarity(query, chunk.embedding), reverse=True)[:3]
    draft = await run_quiz_creator(payload.topic + "\nSources:\n" + "\n".join(chunk.text for chunk in ranked), "medium", payload.count, "multiple_choice")
    return {"draft": draft, "sources": [{"chunk_id": chunk.id, "source_label": chunk.source_label, "text": chunk.text[:240]} for chunk in ranked]}
