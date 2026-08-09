from indexing_service import rebuild_knowledge_base

def main() -> None:
    result = rebuild_knowledge_base()

    print("知识库重建完成。")
    print(
        f"删除旧文本块: {result['deleted_count']}"
    )
    print(
        f"写入新文本块: {result['indexed_count']}"
    )

if __name__ == "__main__":
    main()