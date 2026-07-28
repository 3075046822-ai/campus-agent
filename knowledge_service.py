import json
from pathlib import Path

json_path = Path(__file__).with_name("knowledge.json")

with open(json_path,"r",encoding = "UTF-8")as file:
    knowledge = json.load(file)


def get_all_topics():
    return list(knowledge.keys())

def answer_question(question):
    question = question.strip()

    if not question:
        return{
            "answer":"请输入问题.",
            "matched_keyword":None,
        }

    for keyword,answer in knowledge.items():
        if keyword in question:
            return{
                "answer":answer,
                "matched_keyword":"keyword",
            }

    return{
        "answer":"暂时没有找到相关信息",
        "matched_keyword":None,
    }