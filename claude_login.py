"""
Аутентификация для Claude Agent SDK.

Сохраняет API-ключ Anthropic в конфигурационном файле,
чтобы research_agent.py мог работать без переменной CLAUDECODE.

Использование:
    python claude_login.py                  # интерактивный ввод ключа
    python claude_login.py --api-key KEY    # передать ключ напрямую
    python claude_login.py --status         # проверить статус авторизации
    python claude_login.py --logout         # удалить сохранённый ключ
"""

import argparse
import getpass
import json
import sys
from pathlib import Path

import anthropic

CREDENTIALS_FILE = Path.home() / ".claude" / "api_credentials.json"


def load_credentials() -> dict:
    if CREDENTIALS_FILE.exists():
        with open(CREDENTIALS_FILE) as f:
            return json.load(f)
    return {}


def save_credentials(api_key: str) -> None:
    CREDENTIALS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(CREDENTIALS_FILE, "w") as f:
        json.dump({"api_key": api_key}, f)
    CREDENTIALS_FILE.chmod(0o600)


def delete_credentials() -> None:
    if CREDENTIALS_FILE.exists():
        CREDENTIALS_FILE.unlink()


def validate_api_key(api_key: str) -> bool:
    """Проверяет API-ключ или OAuth-токен, выполняя тестовый запрос."""
    try:
        # OAuth tokens (sk-ant-si-...) use Bearer auth
        if api_key.startswith("sk-ant-si-"):
            client = anthropic.Anthropic(auth_token=api_key)
        else:
            client = anthropic.Anthropic(api_key=api_key)
        client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=10,
            messages=[{"role": "user", "content": "hi"}],
        )
        return True
    except anthropic.AuthenticationError:
        return False
    except Exception:
        return False


def cmd_status() -> None:
    creds = load_credentials()
    if creds.get("api_key"):
        key = creds["api_key"]
        masked = key[:8] + "..." + key[-4:] if len(key) > 12 else "***"
        print(f"✓ Авторизован (ключ: {masked})")
    else:
        print("✗ Не авторизован. Запустите: python claude_login.py")


def cmd_logout() -> None:
    delete_credentials()
    print("Выполнен выход. Сохранённый API-ключ удалён.")


def cmd_login(api_key: str | None) -> None:
    if not api_key:
        print("Войдите в аккаунт Anthropic для использования Claude Agent SDK.")
        print("Получить API-ключ: https://console.anthropic.com/settings/keys\n")
        api_key = getpass.getpass("Введите API-ключ Anthropic: ").strip()

    if not api_key:
        print("Ошибка: API-ключ не может быть пустым.", file=sys.stderr)
        sys.exit(1)

    print("Проверка ключа...", end=" ", flush=True)
    if validate_api_key(api_key):
        save_credentials(api_key)
        print("✓")
        print("Авторизация прошла успешно. Теперь можно запустить research_agent.py.")
    else:
        print("✗")
        print("Ошибка: недействительный API-ключ.", file=sys.stderr)
        sys.exit(1)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Управление аутентификацией Claude Agent SDK"
    )
    parser.add_argument("--api-key", help="API-ключ Anthropic")
    parser.add_argument("--status", action="store_true", help="Показать статус авторизации")
    parser.add_argument("--logout", action="store_true", help="Удалить сохранённый ключ")
    args = parser.parse_args()

    if args.status:
        cmd_status()
    elif args.logout:
        cmd_logout()
    else:
        cmd_login(args.api_key)


if __name__ == "__main__":
    main()
