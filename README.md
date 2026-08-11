# 校园知识库智能助手

一个基于 FastAPI、PostgreSQL、千问大模型与 RAG 的校园问答系统。

用户可以在网页中提问校园相关问题、查看聊天历史、上传 TXT / DOCX / PDF 资料；系统会从校园资料中检索相关内容，并结合大模型生成回答与参考来源。

## 功能

- 校园常见问题问答
- 聊天历史持久化保存
- 基于 RAG 的语义检索问答
- 返回回答引用的资料来源
- 网页上传 TXT、DOCX、PDF 文档
- 文档上传后可重新建库并参与后续问答
- 大模型服务异常处理
- pytest 自动化测试

## 技术栈

- 后端：FastAPI、Pydantic
- 数据库：PostgreSQL、SQLAlchemy
- 大模型：千问 OpenAI Compatible API
- 向量模型：text-embedding-v3
- 向量数据库：Chroma
- 文档解析：python-docx、pypdf
- 测试：pytest
- 前端：HTML、CSS、JavaScript

## 项目运行流程

```text
用户提问
  ↓
语义检索 Chroma 向量库
  ↓
找到相关校园资料
  ↓
将“问题 + 资料”发送给大模型
  ↓
返回回答、资料来源和聊天历史