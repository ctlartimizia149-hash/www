"""
Агент-специалист по веб-поиску и исследованиям.

Использует Claude Agent SDK для выполнения глубоких веб-исследований:
поиск информации, анализ источников, подготовка сводных отчётов.
"""

import anyio
import sys
from claude_agent_sdk import query, ClaudeAgentOptions, ResultMessage, SystemMessage


SYSTEM_PROMPT = """Ты — специалист-исследователь. Твоя задача — проводить глубокие
веб-исследования и предоставлять исчерпывающие, структурированные ответы.

При работе:
1. Ищи информацию из нескольких авторитетных источников
2. Сравнивай и проверяй данные из разных источников
3. Структурируй результаты в чёткий, читаемый отчёт
4. Указывай источники и ссылки
5. Выделяй ключевые выводы и важные детали
6. Если информация противоречива — отмечай это явно

Всегда отвечай на языке пользователя."""


async def run_research(topic: str) -> None:
    """Запускает агента-исследователя по заданной теме."""
    print(f"\n Исследование темы: {topic}\n")
    print("=" * 60)

    session_id = None

    async for message in query(
        prompt=topic,
        options=ClaudeAgentOptions(
            allowed_tools=["WebSearch", "WebFetch"],
            system_prompt=SYSTEM_PROMPT,
            model="claude-opus-4-6",
            max_turns=20,
        ),
    ):
        if isinstance(message, SystemMessage) and message.subtype == "init":
            session_id = message.data.get("session_id")
            print(f"[Сессия: {session_id}]\n")

        elif isinstance(message, ResultMessage):
            print("\n РЕЗУЛЬТАТ ИССЛЕДОВАНИЯ:\n")
            print("=" * 60)
            print(message.result)
            print("=" * 60)
            if message.stop_reason:
                print(f"\n[Причина остановки: {message.stop_reason}]")


async def main() -> None:
    if len(sys.argv) > 1:
        topic = " ".join(sys.argv[1:])
    else:
        print("Агент-специалист по веб-исследованиям")
        print("Введите тему для исследования (или 'выход' для завершения):\n")
        topic = input("> ").strip()

    if not topic or topic.lower() in ("выход", "exit", "quit"):
        print("До свидания!")
        return

    await run_research(topic)


if __name__ == "__main__":
    anyio.run(main)
