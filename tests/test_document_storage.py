import pytest

import document_storage

def test_save_uploaded_document_writes_file(
        tmp_path,
        monkeypatch,
):
    monkeypatch.setattr(
        document_storage,
        "DOCUMENTS_DIR",
        tmp_path,
    )

    saved_filename = (
        document_storage.save_uploaded_document(
            filename = "guide.txt",
            content="图书馆每天开放。".encode("utf-8"),
        )
    )
    saved_path = tmp_path / "guide.txt"
    assert saved_filename == "guide.txt"
    assert saved_path.read_bytes()==(
        "图书馆每天开放。".encode("utf-8")
    )


def  test_save_uploaded_document_rejectsa_bad_suffix(
        tmp_path,
        monkeypatch,
):
    monkeypatch.setattr(
        document_storage,
        "DOCUMENTS_DIR",
        tmp_path,
    )

    with pytest.raises(
        document_storage.DocumentStorageError,
        match="仅支持",
    ):
        document_storage.save_uploaded_document(
            filename="score.xlsx",
            content=b"demo",
        )


def test_save_uploaded_document_rejects_path_in_filename(
        tmp_path,
        monkeypatch,
):
    monkeypatch.setattr(
        document_storage,
        "DOCUMENTS_DIR",
        tmp_path,
    )
    with pytest.raises(
        document_storage.DocumentStorageError,
        match="不能包含路径",
    ):
        document_storage.save_uploaded_document(
            filename="../guide.txt",
            content=b"demo",
        )


def test_save_uploaded_document_rejects_duplicate_name(
        tmp_path,
        monkeypatch,
):
    monkeypatch.setattr(
        document_storage,
        "DOCUMENTS_DIR",
        tmp_path,
    )

    existing_path = tmp_path / "guide.txt"
    existing_path.write_bytes(b"old content")

    with pytest.raises(
        document_storage.DocumentStorageError,
        match = "同名文件已经存在",
    ):
        document_storage.save_uploaded_document(
            filename="guide.txt",
            content=b"new content"
        )