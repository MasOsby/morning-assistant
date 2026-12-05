import requests
import logging
from llm import ask_ai
from tools.tasks import get_tasks
from tools.news import get_news
from telegram_bot import send_telegram
from storage import save_briefing
from validators import validate_ai_result, fallback_priorities
from formatter import format_deadline, format_briefing
from datetime import date

logger = logging.getLogger(__name__)

def ask_ai(prompt):
    payload ={
    "model": MODEL,
    "messages":[
{
    "role": "system",
    "content": (
    "You are a task prioritization assistant. "
    "Rank tasks based on urgency and importance. "
    "Only use the supplied task indices. "
    "Provide one actionable productivity tip. "
    "Never invent tasks or deadlines."
)
}
    ,{
    "role":"user", "content": prompt
    }
    ],
    "stream":False,
    "think":False,
    "format":BREIFING_SCHEMA
    }

    logger.info(f"Requesting AI response from {MODEL}")

    response = requests.post(OLLAMA_URL, json=payload, timeout=180)
    response.raise_for_status()
    data = response.json()["message"]["content"]
    result = json.loads(data)
    logger.info("AI response received and parsed")
    logger.debug(f"AI result: {result}")

    return result


def build_briefing():
    tasks = get_tasks()
    news = get_news(5)

    today = date.today().strftime("%A, %B %d, %Y")
   
    if not tasks:
        indices, tip = fallback_priorities(tasks)

        return format_briefing(
            today, tasks, indices, tip, news
        )


    task_lines = []

    for index, task in enumerate(tasks):
        due_text = format_deadline(task["days_until_due"])


        task_lines.append(
            f"{index}: {task['name']} | "
            f"Priority: {task['priority']} | "
            f"{due_text}"
        )

    task_text = "\n".join(task_lines)
    logger.debug(f"Indexed tasks:\n{task_text}")

    prompt = f"""
    Today is {today}.

    MY TASKS:
    {task_text}

    Select up to three tasks in priority order.

    Rules:
    - Return the indices of the selected tasks.
    - Consider both deadlines and priority levels.
    - Do not repeat task indices.
    - Only select tasks from the supplied list.
    - Provide one actionable productivity tip
    related to the highest-ranked task.
    - Do not invent tasks or deadlines.
      - The productivity tip must focus on the task at
  priority_indices[0].
- Do not recommend completing another task first.
- Limit the productivity tip to one sentence.
    """
    
    try:
        task_briefing = ask_ai(prompt)
        indices, tip = validate_ai_result(task_briefing, tasks)

    except (requests.RequestException, ValueError, KeyError, TypeError) as error:
        logger.warning(f"AI briefing failed: {error}")
        logger.warning("Using fallback task prioritization")
        indices, tip = fallback_priorities(tasks)

    return format_briefing(
    today,
    tasks,
    indices,
    tip,
    news
    )


def main():
    logger.info("Preparing morning briefing")

    briefing = build_briefing()

    file_path = save_briefing(briefing)
    logger.info(f"Briefing saved to: {file_path}")

    try:
        send_telegram(briefing)

    except (requests.RequestException, ValueError, RuntimeError) as error:
        logger.error(f"Telegram delivery failed: {type(error).__name__}")
        logger.info("Briefing is available locally.")
        return 1

    logger.info("Morning briefing has been sent")
    return 0


if __name__ == "__main__":
    logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s | %(levelname)s | %(message)s"
    )

    raise SystemExit(main())

