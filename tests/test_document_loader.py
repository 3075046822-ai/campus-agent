from document_loader import load_documents
import document_loader
from docx import Document


def test_load_documents():
    documents = load_documents()


    assert len(documents)>0
    assert documents[0]["source"] == "campus_service_guide.txt"



def test_load_documents_supports_txt_and_docx(
        tmp_path,
        monkeypatch,
):
    txt_path = tmp_path / "guide.txt"
    txt_path.write_text(
        "图书馆每天开放。",
        encoding = "utf-8",
    )

    docx_path = tmp_path / "dormitory.docx"

    document = Document()
    document.add_paragraph("宿舍晚上十点关门。")
    document.save(docx_path)

    ignored_path = tmp_path / "ignored.xlsx"
    ignored_path.write_text(
        "这份文件不应被加载。",
        encoding="utf-8",
    )
    monkeypatch.setattr(
        document_loader,
        "DOCUMENTS_DIR",
        tmp_path,
    )

    documents = document_loader.load_documents()

    content_by_source = {
        item["source"]: item["content"]
        for item in documents
    }

    assert content_by_source["guide.txt"] == (
        "图书馆每天开放。"
    )
    assert content_by_source["dormitory.docx"] ==(
        "宿舍晚上十点关门。"
    )
    assert "ignored.xlsx" not in content_by_source