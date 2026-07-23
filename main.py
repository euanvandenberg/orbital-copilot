import httpx
from fastapi import FastAPI
import re

app = FastAPI()


def palindrome(lowercase_text: str, cost: float) -> float:
    alphanumeric_text = "".join(
        character for character in lowercase_text if character.isalnum()
    )

    if alphanumeric_text == alphanumeric_text[::-1]:
        return cost * 2
    else:
        return cost


def third_vowels(lowercase_text: str) -> float:
    vowel_count = 0

    for position, character in enumerate(lowercase_text, start=1):
        if position % 3 == 0 and character in "aeiou":
            vowel_count += 1

    return vowel_count * 0.3


def unique_word_bonus(words: list[str]) -> int:
    if len(words) == len(set(words)):
        return 2
    else:
        return 0


def length_penalty(text: str) -> int:
    if len(text) > 100:
        return 5
    else:
        return 0


def word_length_multipliers(words: list[str]) -> float:
    cost = 0.0

    for word in words:
        word_length = len(word)

        if word_length <= 3:
            cost += 0.1
        elif word_length <= 7:
            cost += 0.2
        else:
            cost += 0.3

    return cost


def character_count(text: str) -> float:
    return len(text) * 0.05


def calculate_credits(
    message: dict[str, object], report: dict[str, object] | None
) -> float:
    if report is not None:
        credit_cost = report.get("credit_cost")

        if isinstance(credit_cost, int):
            return float(credit_cost)

    cost: float = 1.0
    text = message.get("text")

    if isinstance(text, str):
        cost += character_count(text)

        words = re.findall(r"[A-Za-z'-]+", text)

        cost += word_length_multipliers(words)
        cost += length_penalty(text)
        cost -= unique_word_bonus(words)

        lowercase_text = text.lower()
        cost += third_vowels(lowercase_text)

        if cost < 1:
            cost = 1

        cost = palindrome(lowercase_text, cost)

    return cost


def build_usage(
    messages: list[dict[str, object]], reports: dict[int, dict[str, object] | None]
) -> list[dict[str, object]]:
    usage = list()

    for message in messages:
        usage_object = {
            "message_id": message.get("id"),
            "timestamp": message.get("timestamp"),
        }

        report_id = message.get("report_id")
        report = reports.get(report_id) if isinstance(report_id, int) else None

        if report is not None:
            usage_object["report_name"] = report.get("name")

        usage_object["credits_used"] = calculate_credits(message, report)

        usage.append(usage_object)

    return usage


async def fetch_reports(report_ids: set[int]) -> dict[int, dict[str, object] | None]:
    reports: dict[int, dict[str, object] | None] = {}

    async with httpx.AsyncClient(timeout=10.0) as client:
        for report_id in report_ids:
            response = await client.get(
                f"https://owpublic.blob.core.windows.net/tech-task/reports/{report_id}"
            )
            if response.status_code == 404:
                reports[report_id] = None
            else:
                response.raise_for_status()
                reports[report_id] = response.json()

    return reports


def extract_unique_report_ids(
    messages: list[dict[str, object]],
) -> set[int]:
    report_ids: set[int] = set()

    for message in messages:
        report_id = message.get("report_id")
        if isinstance(report_id, int):
            report_ids.add(report_id)

    return report_ids


async def fetch_messages() -> list[dict[str, object]]:
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(
            "https://owpublic.blob.core.windows.net/tech-task/messages/current-period"
        )
        response.raise_for_status()
        payload = response.json()

    return payload["messages"]


@app.get("/usage")
async def get_usage() -> dict[str, list[dict[str, object]]]:
    messages = await fetch_messages()
    unique_report_ids = extract_unique_report_ids(messages)
    reports = await fetch_reports(unique_report_ids)
    usage = build_usage(messages, reports)

    return {
        "usage": usage
    }
