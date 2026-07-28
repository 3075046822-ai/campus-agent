import json
from pathlib import Path


json_path = Path(__file__).with_name("knowledge.json")

with open(json_path, "r", encoding="utf-8") as file:
    knowledge = json.load(file)


def answer_question(question):
    for keyword, answer in knowledge.items():
        if keyword in question:
            return answer

    return "暂时没有找到相关信息。"


while True:
    question = input("你：").strip()

    if question in ["退出", "quit"]:
        print("助手：再见！")
        break

    if not question:
        print("助手：请输入问题。")
        continue

    answer = answer_question(question)
    print(f"助手：{answer}")