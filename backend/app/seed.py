from app import models
from app.db import Base, SessionLocal, engine
from app.routes import PROFILE_IMAGES
from app.security import hash_password


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(models.User).filter_by(email="admin@example.com").first():
            return
        admin = models.User(
            email="admin@example.com",
            name="정글 관리자",
            hashed_password=hash_password("password"),
            role="admin",
            profile_image=PROFILE_IMAGES[0],
            interests=["운영", "품질"],
        )
        demo = models.User(
            email="demo@example.com",
            name="데모 탐험가",
            hashed_password=hash_password("password"),
            role="user",
            profile_image=PROFILE_IMAGES[1],
            interests=["생물", "역사"],
        )
        db.add_all([admin, demo])
        db.flush()
        quiz = models.Quiz(
            title="정글 캐노피 기본 개념",
            description="열대우림의 층과 생태를 가볍게 확인하는 퀴즈입니다.",
            category="Science",
            difficulty="easy",
            question_type="multiple_choice",
            status="published",
            tags=["정글", "생태"],
            author_id=demo.id,
        )
        question = models.QuizQuestion(
            prompt="열대우림에서 가장 직접적인 햇빛을 받는 층은 어디인가요?",
            correct_answer="돌출층",
            explanation="돌출층은 캐노피 위로 솟아 있어 가장 강한 직사광선을 받습니다.",
            order=0,
        )
        question.options = [
            models.QuizOption(text="숲 바닥", is_correct=False, order=0),
            models.QuizOption(text="하층", is_correct=False, order=1),
            models.QuizOption(text="돌출층", is_correct=True, order=2),
        ]
        quiz.questions = [question]
        db.add(quiz)
        db.flush()
        db.add(models.FavoriteQuiz(user_id=admin.id, quiz_id=quiz.id))
        db.add(models.ReviewQueueItem(quiz_id=quiz.id, source="seed", payload={"note": "데모 검수 항목"}))
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    seed()
