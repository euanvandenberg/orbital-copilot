import httpx
import pytest

import main


@pytest.mark.asyncio
async def test_usage_endpoint_with_test_data(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    messages: list[dict[str, object]] = [
        {
            "id": 1,
            "timestamp": "2026-01-01T10:00:00Z",
            "text": "This text should be ignored.",
            "report_id": 10,
        },
        {
            "id": 2,
            "timestamp": "2026-01-01T11:00:00Z",
            "text": "a",
            "report_id": 20,
        },
        {
            "id": 3,
            "timestamp": "2026-01-01T12:00:00Z",
            "text": "abc",
        },
    ]

    reports: dict[int, dict[str, object] | None] = {
        10: {
            "id": 10,
            "name": "Test Report",
            "credit_cost": 7,
        },
        20: None,
    }

    async def fake_fetch_messages() -> list[dict[str, object]]:
        return messages

    async def fake_fetch_reports(
        report_ids: set[int],
    ) -> dict[int, dict[str, object] | None]:
        assert report_ids == {10, 20}
        return reports

    monkeypatch.setattr(main, "fetch_messages", fake_fetch_messages)
    monkeypatch.setattr(main, "fetch_reports", fake_fetch_reports)

    transport = httpx.ASGITransport(app=main.app)

    async with httpx.AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.get("/usage")

    assert response.status_code == 200

    assert response.json() == {
        "usage": [
            {
                "message_id": 1,
                "timestamp": "2026-01-01T10:00:00Z",
                "report_name": "Test Report",
                "credits_used": 7.0,
            },
            {
                "message_id": 2,
                "timestamp": "2026-01-01T11:00:00Z",
                "credits_used": 2,
            },
            {
                "message_id": 3,
                "timestamp": "2026-01-01T12:00:00Z",
                "credits_used": 1,
            },
        ]
    }