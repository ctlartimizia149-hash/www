"""
Агент-специалист по веб-поиску и исследованиям.

Использует Claude Agent SDK для выполнения глубоких веб-исследований:
поиск информации, анализ источников, подготовка сводных отчётов.
"""

import json
import os
import anyio
import sys
from pathlib import Path
from claude_agent_sdk import query, ClaudeAgentOptions, ResultMessage, SystemMessage

_CREDENTIALS_FILE = Path.home() / ".claude" / "api_credentials.json"


def _load_env() -> dict:
    """Загружает сохранённые учётные данные, если ANTHROPIC_API_KEY не задан."""
    if os.environ.get("ANTHROPIC_API_KEY"):
        return {}
    # Stored credentials take priority (regular API key)
    if _CREDENTIALS_FILE.exists():
        with open(_CREDENTIALS_FILE) as f:
            creds = json.load(f)
        if api_key := creds.get("api_key"):
            return {"ANTHROPIC_API_KEY": api_key}
    # Fallback: session ingress token via OAuth Bearer auth (Claude Code remote sessions)
    token_file = os.environ.get("CLAUDE_SESSION_INGRESS_TOKEN_FILE")
    if token_file and Path(token_file).exists():
        token = Path(token_file).read_text().strip()
        if token:
            return {"ANTHROPIC_AUTH_TOKEN": token}
    return {}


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

    env = _load_env()

    session_id = None

    async for message in query(
        prompt=topic,
        options=ClaudeAgentOptions(
            allowed_tools=["WebSearch", "WebFetch"],
            system_prompt=SYSTEM_PROMPT,
            model="claude-opus-4-6",
            max_turns=20,
            env=env,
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
