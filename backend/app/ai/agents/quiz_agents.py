from fastapi import HTTPException

from app.ai.outputs import QuizDraftOutput, QuizEditOutput, QuizReviewOutput, RecommendationOutput, TutorOutput
from app.settings import get_settings


def _require_openai_key() -> None:
    if not get_settings().openai_api_key:
        raise HTTPException(status_code=503, detail="OPENAI_API_KEY is required for AI features")


async def run_quiz_creator(topic: str, difficulty: str, count: int, question_type: str) -> QuizDraftOutput:
    _require_openai_key()
    try:
        from agents import Agent, Runner
    except ImportError as exc:
        raise HTTPException(status_code=503, detail="OpenAI Agents SDK is not installed") from exc

    agent = Agent(
        name="QuizCreatorAgent",
        instructions="Create a concise quiz draft. Return typed data only.",
        model=get_settings().openai_agent_model,
        output_type=QuizDraftOutput,
    )
    result = await Runner.run(agent, f"Topic={topic}; difficulty={difficulty}; count={count}; type={question_type}")
    return result.final_output


async def run_quiz_editor(title: str, description: str, instruction: str) -> QuizEditOutput:
    _require_openai_key()
    from agents import Agent, Runner

    agent = Agent(
        name="QuizEditorAgent",
        instructions="Improve quiz wording and explain what changed.",
        model=get_settings().openai_agent_model,
        output_type=QuizEditOutput,
    )
    result = await Runner.run(agent, f"{title}\n{description}\nInstruction: {instruction}")
    return result.final_output


async def run_quiz_review(payload: dict) -> QuizReviewOutput:
    _require_openai_key()
    from agents import Agent, Runner

    agent = Agent(
        name="QuizReviewAgent",
        instructions="Review answer correctness, explanation quality, duplication, and unsafe content.",
        model=get_settings().openai_agent_model,
        output_type=QuizReviewOutput,
    )
    result = await Runner.run(agent, str(payload))
    return result.final_output


async def run_tutor(payload: dict) -> TutorOutput:
    _require_openai_key()
    from agents import Agent, Runner

    agent = Agent(
        name="TutorAgent",
        instructions="Give compact study help based on quiz result.",
        model=get_settings().openai_agent_model,
        output_type=TutorOutput,
    )
    result = await Runner.run(agent, str(payload))
    return result.final_output


async def run_recommendations(payload: dict) -> RecommendationOutput:
    _require_openai_key()
    from agents import Agent, Runner

    agent = Agent(
        name="RecommendationAgent",
        instructions="Recommend quiz ids from available candidates using interests and attempts.",
        model=get_settings().openai_agent_model,
        output_type=RecommendationOutput,
    )
    result = await Runner.run(agent, str(payload))
    return result.final_output
