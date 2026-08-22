from types import SimpleNamespace

import message_service


def make_message(index: int):
    return SimpleNamespace(
        id=index,
        session_id="session-a",
        role=(
            "user"
            if index % 2 == 1
            else "assistant"
        ),
        content=f"消息{index}",
        created_at=None,
    )


class FakeScalarResult:
    def __init__(self, messages):
        self.messages = messages

    def all(self):
        return self.messages


class FakeSession:
    def __init__(self, messages, captured):
        self.messages = messages
        self.captured = captured

    def __enter__(self):
        return self

    def __exit__(
        self,
        exc_type,
        exc_value,
        traceback,
    ):
        return False

    def scalars(self, statement):
        self.captured["statement"] = statement

        return FakeScalarResult(
            self.messages
        )


def test_get_messages_limits_recent_messages_in_sql(
    monkeypatch,
):
    captured = {}

    database_rows = [
        make_message(5),
        make_message(4),
    ]

    def fake_session_local():
        return FakeSession(
            database_rows,
            captured,
        )

    monkeypatch.setattr(
        message_service,
        "SessionLocal",
        fake_session_local,
    )

    result = message_service.get_messages(
        "session-a",
        limit=2,
    )

    compiled_sql = str(
        captured["statement"].compile(
            compile_kwargs={
                "literal_binds": True,
            }
        )
    )

    normalized_sql = " ".join(
        compiled_sql.split()
    )

    assert (
        "ORDER BY message.id DESC"
        in normalized_sql
    )
    assert "LIMIT 2" in normalized_sql

    assert [
        message["id"]
        for message in result
    ] == [4, 5]


def test_get_messages_without_limit_returns_all_in_order(
    monkeypatch,
):
    captured = {}

    database_rows = [
        make_message(1),
        make_message(2),
        make_message(3),
    ]

    def fake_session_local():
        return FakeSession(
            database_rows,
            captured,
        )

    monkeypatch.setattr(
        message_service,
        "SessionLocal",
        fake_session_local,
    )

    result = message_service.get_messages(
        "session-a"
    )

    compiled_sql = str(
        captured["statement"].compile(
            compile_kwargs={
                "literal_binds": True,
            }
        )
    )

    normalized_sql = " ".join(
        compiled_sql.split()
    )

    assert (
        "ORDER BY message.id ASC"
        in normalized_sql
    )
    assert "LIMIT" not in normalized_sql

    assert [
        message["id"]
        for message in result
    ] == [1, 2, 3]