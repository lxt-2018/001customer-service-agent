# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

基于 DeepSeek 大模型的智能客服 Agent 演示项目。核心功能：系统提示词设定客服人设、多轮对话记忆、工具调用（查订单/查物流）。有两个版本入口。

## 启动方式

```bash
# 安装依赖
pip install openai python-dotenv gradio

# 终端版客服
python main.py

# 网页版客服（浏览器打开 http://127.0.0.1:7860）
python web.py
```

## 运行前需要 .env 文件

```env
DEEPSEEK_API_KEY=你的key
DEEPSEEK_BASE_URL=https://api.deepseek.com
```

该项目使用 DeepSeek API（兼容 OpenAI 接口格式），通过 `openai` 库调用。

## 架构

两个入口文件共享完全相同的核心逻辑：

- **API 客户端**：通过 `OpenAI` 类创建，base_url 指向 DeepSeek，密钥从 `.env` 读取
- **工具调用**：模型不执行函数，只返回 tool_calls 请求 → Python 代码真正执行函数 → 结果塞回 messages → 二次调用模型生成自然语言回复
- **对话记忆**：`messages` 列表从头到尾不重置，每次 API 调用都传完整历史。Gradio 版通过 `chat(message, history)` 的 history 参数接收上下文，在函数内部转回 messages 格式

## 关键概念

| 概念 | 对应代码 |
|------|----------|
| system 提示词 | `messages[0]` 里的 `role: "system"` |
| 工具描述 | `tools` 列表，JSON Schema 格式告知模型有哪些函数可调用 |
| 工具执行 | `tool_functions` 字典，模型请求的函数名映射到 Python 函数 |
| 模拟数据 | `orders_db` 字典，三条假订单数据 |
