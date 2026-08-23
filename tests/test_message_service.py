from types import SimpleNamespace

import pytest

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


class FakeWriteSession:
    def __init__(
        self,
        *,
        fail_commit: bool = False,
    ):
        self.fail_commit = fail_commit
        self.pending = []
        self.persisted = []
        self.commit_count = 0
        self.rollback_count = 0

    def __enter__(self):
        return self

    def __exit__(
        self,
        exc_type,
        exc_value,
        traceback,
    ):
        return False

    def add_all(self, messages):
        self.pending.extend(messages)

    def commit(self):
        self.commit_count += 1

        if self.fail_commit:
            raise RuntimeError(
                "模拟数据库提交失败"
            )

        self.persisted.extend(
            self.pending
        )
        self.pending.clear()

    def rollback(self):
        self.rollback_count += 1
        self.pending.clear()


def test_save_exchange_commits_two_messages_once(
    monkeypatch,
):
    fake_session = FakeWriteSession()

    monkeypatch.setattr(
        message_service,
        "SessionLocal",
        lambda: fake_session,
    )

    message_service.save_exchange(
        session_id="session-a",
        user_content="宿舍几点关门？",
        assistant_content=(
            "宿舍晚上十点关门。"
        ),
    )

    persisted_messages = [
        (
            message.session_id,
            message.role,
            message.content,
        )
        for message in fake_session.persisted
    ]

    assert persisted_messages == [
        (
            "session-a",
            "user",
            "宿舍几点关门？",
        ),
        (
            "session-a",
            "assistant",
            "宿舍晚上十点关门。",
        ),
    ]

    assert fake_session.commit_count == 1
    assert fake_session.rollback_count == 0


def test_save_exchange_rolls_back_without_half_exchange(
    monkeypatch,
):
    fake_session = FakeWriteSession(
        fail_commit=True,
    )

    monkeypatch.setattr(
        message_service,
        "SessionLocal",
        lambda: fake_session,
    )

    with pytest.raises(
        RuntimeError,
        match="模拟数据库提交失败",
    ):
        message_service.save_exchange(
            session_id="session-a",
            user_content="宿舍几点关门？",
            assistant_content=(
                "宿舍晚上十点关门。"
            ),
        )

    assert fake_session.commit_count == 1
    assert fake_session.rollback_count == 1

    assert fake_session.persisted == []
    assert fake_session.pending == []
