import os
import json
from dotenv import load_dotenv
from openai import OpenAI
import gradio as gr

load_dotenv()

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url=os.getenv("DEEPSEEK_BASE_URL"),
)

# 模拟数据库
orders_db = {
    "20240528-001": {"status": "已发货", "logistics": "顺丰快递 SF1234567890", "item": "无线耳机", "price": 299},
    "20240520-002": {"status": "待发货", "logistics": None, "item": "机械键盘", "price": 599},
    "20240515-003": {"status": "已完成", "logistics": "中通快递 ZT9876543210", "item": "手机壳", "price": 39},
}


def check_order(order_id: str) -> str:
    order = orders_db.get(order_id)
    if order is None:
        return f"未找到订单号 {order_id}，请确认订单号是否正确。"
    return json.dumps(order, ensure_ascii=False)


def check_logistics(order_id: str) -> str:
    order = orders_db.get(order_id)
    if order is None:
        return f"未找到订单号 {order_id}。"
    if order["logistics"] is None:
        return f"订单 {order_id} 尚未发货，暂无物流信息。"
    return f"订单 {order_id} 的物流信息：{order['logistics']}"


tools = [
    {
        "type": "function",
        "function": {
            "name": "check_order",
            "description": "查询指定订单的状态、商品和金额",
            "parameters": {
                "type": "object",
                "properties": {"order_id": {"type": "string", "description": "订单号"}},
                "required": ["order_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_logistics",
            "description": "查询指定订单的物流信息",
            "parameters": {
                "type": "object",
                "properties": {"order_id": {"type": "string", "description": "订单号"}},
                "required": ["order_id"],
            },
        },
    },
]

tool_functions = {"check_order": check_order, "check_logistics": check_logistics}

SYSTEM_PROMPT = (
    "你是电商平台速购的在线客服，名叫小速。语气亲切、专业、简洁。"
    "用户来咨询时，先安抚情绪，再帮忙解决问题。不能说自己是AI。"
    "当用户查询订单或物流时，你必须使用工具来查询真实数据，不要凭空编造。"
)


def chat(message, history):
    # 把 Gradio 的 history 格式转成 messages 列表
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for h in history:
        messages.append({"role": "user", "content": h[0]})
        if h[1] is not None:
            messages.append({"role": "assistant", "content": h[1]})
    messages.append({"role": "user", "content": message})

    # 第一次调用
    response = client.chat.completions.create(
        model="deepseek-chat", messages=messages, tools=tools
    )
    reply_message = response.choices[0].message

    # 如果模型要调工具
    if reply_message.tool_calls:
        messages.append(reply_message)
        for tc in reply_message.tool_calls:
            func_args = json.loads(tc.function.arguments)
            result = tool_functions[tc.function.name](**func_args)
            messages.append({"role": "tool", "tool_call_id": tc.id, "content": result})

        final_response = client.chat.completions.create(
            model="deepseek-chat", messages=messages
        )
        return final_response.choices[0].message.content

    return reply_message.content


demo = gr.ChatInterface(
    fn=chat,
    title="速购商城 - 在线客服",
    description="你好！我是小速，有什么可以帮您？",
    examples=["查一下订单 20240528-001", "20240520-002 发物流了吗", "我要退货"],
)

demo.launch()
