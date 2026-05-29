# 速购智能客服 Agent

基于 DeepSeek 大模型的智能客服演示项目，支持多轮对话和工具调用。

## 功能

- 电商平台客服人设（系统提示词）
- 多轮对话记忆（上下文不丢失）
- 工具调用：查询订单状态、查询物流信息
- 两个版本：终端版 + 网页版（Gradio）

## 快速开始

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置 API key（创建 .env 文件）
echo DEEPSEEK_API_KEY=你的key > .env
echo DEEPSEEK_BASE_URL=https://api.deepseek.com >> .env

# 3. 运行
python main.py      # 终端版
python web.py       # 网页版，浏览器打开 http://127.0.0.1:7860
```

## 项目结构

```
├── main.py           # 终端版客服
├── web.py            # 网页版客服（Gradio）
├── requirements.txt  # 依赖清单
├── .env              # API key（不入库）
└── .gitignore
```

## 技术栈

- Python 3.12
- DeepSeek API（兼容 OpenAI 接口格式）
- LangChain 概念（system 提示词、工具调用、对话链）
- Gradio（Web UI）
