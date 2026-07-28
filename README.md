# 校园智能知识库 Agent

面向校园场景的智能问答项目，目标是实现文档检索、引用溯源、大模型问答和 Agent 工具调用。

## 当前功能

- 使用 FastAPI 提供后端接口
- 使用 Pydantic 校验请求和响应
- 从 JSON 文件读取校园知识
- 支持关键词问答
- 支持查看可询问主题

## 项目结构

- `api.py`：HTTP 接口
- `schemas.py`：请求和响应数据模型
- `knowledge_service.py`：知识查询业务逻辑
- `knowledge.json`：校园知识数据

## 启动方法

安装依赖：

```powershell
python -m pip install -r requirements.txt