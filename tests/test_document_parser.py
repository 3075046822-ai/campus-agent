from docx import Document
import document_parser



def test_extract_text_from_txt(tmp_path):
    file_path = tmp_path / "notice.txt"

    file_path.write_text(
        "图书馆每天开放。",
        encoding="utf-8",
    )

    assert document_parser.extract_text(
        file_path
    ) == "图书馆每天开放。"


def test_extract_text_from_docx(tmp_path):
    file_path = tmp_path / "notice.docx"

    document = Document()
    document.add_paragraph("宿舍晚上十点关门。")
    document.save(file_path)

    assert document_parser.extract_text(
        file_path
    ) == "宿舍晚上十点关门。"

def test_extract_text_from_pdf(monkeypatch,tmp_path):
    class FakePage:
        def extract_text(self):
            return "校医院工作时间为周一至周五。"

    class FakePdfReader:
        def __init__(self,file_path):
            self.pages = [FakePage()]

    monkeypatch.setattr(
        document_parser,
        "PdfReader",
        FakePdfReader,
    )

    file_path = tmp_path / "notice.pdf"
    assert document_parser.extract_text(
        file_path
    ) == "校医院工作时间为周一至周五。"



def test_extract_text_rejects_unsupported_file(tmp_path):
    file_path = tmp_path / "notice.xlsx"

    try:
        document_parser.extract_text(file_path)
    except ValueError as exc:
        assert "暂不支持" in str(exc)
    else:
        raise AssertionError("应当拒绝不支持的文件类型。")
    