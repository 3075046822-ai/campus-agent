import rebuild_index

def test_main_prints_rebuild_result(
        monkeypatch,
        capsys,
):
    def fake_rebuild_knowledge_base():
        return {
            "deleted_count": 3,
            "indexed_count": 4,
        }

    monkeypatch.setattr(
        rebuild_index,
        "rebuild_knowledge_base",
        fake_rebuild_knowledge_base,
    )

    rebuild_index.main()
    captured = capsys.readouterr()

    assert "知识库重建完成。" in captured.out
    assert "删除旧文本块: 3" in captured.out
    assert "写入新文本块: 4" in captured.out