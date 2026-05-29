import os
import json
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url=os.getenv("DEEPSEEK_BASE_URL"),
)

# ============================================
# 模拟数据库：假装这里是公司的订单系统
# ============================================
orders_db = {
    "20240528-001": {"status": "已发货", "logistics": "顺丰快递 SF1234567890", "item": "无线耳机", "price": 299},
    "20240520-002": {"status": "待发货", "logistics": None, "item": "机械键盘", "price": 599},
    "20240515-003": {"status": "已完成", "logistics": "中通快递 ZT9876543210", "item": "手机壳", "price": 39},
}


# ============================================
# 工具函数：真正干活的东西
# ============================================
def check_order(order_id: str) -> str:
    """查询订单状态"""
    order = orders_db.get(order_id)
    if order is None:
        return f"未找到订单号 {order_id}，请确认订单号是否正确。"
    return json.dumps(order, ensure_ascii=False)


def check_logistics(order_id: str) -> str:
    """查询物流信息"""
    order = orders_db.get(order_id)
    if order is None:
        return f"未找到订单号 {order_id}。"
    if order["logistics"] is None:
        return f"订单 {order_id} 尚未发货，暂无物流信息。"
    return f"订单 {order_id} 的物流信息：{order['logistics']}"


# ============================================
# 工具描述：告诉模型它有哪些武器可以用
# ============================================
tools = [
    {
        "type": "function",
        "function": {
            "name": "check_order",
            "description": "查询指定订单的状态、商品和金额",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {"type": "string", "description": "订单号"}
                },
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
                "properties": {
                    "order_id": {"type": "string", "description": "订单号"}
                },
                "required": ["order_id"],
            },
        },
    },
]

# 工具名到函数的映射
tool_functions = {
    "check_order": check_order,
    "check_logistics": check_logistics,
}

# ============================================
# 对话循环
# ============================================
messages = [
    {
        "role": "system",
        "content": (
            "你是电商平台速购的在线客服，名叫小速。语气亲切、专业、简洁。"
            "用户来咨询时，先安抚情绪，再帮忙解决问题。不能说自己是AI。"
            "当用户查询订单或物流时，你必须使用工具来查询真实数据，不要凭空编造。"
        ),
    },
]

print("=== 速购客服小速已上线 ===（输入 quit 退出）")

while True:
    user_input = input("\n用户: ")
    if user_input.lower() == "quit":
        print("客服已下线。")
        break

    messages.append({"role": "user", "content": user_input})

    # 发给模型，带上工具定义
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=messages,
        tools=tools,
    )

    reply_message = response.choices[0].message

    # 检查模型是不是想调用工具
    if reply_message.tool_calls:
        # 把模型的工具调用请求也记入历史
        messages.append(reply_message)

        for tool_call in reply_message.tool_calls:
            func_name = tool_call.function.name
            func_args = json.loads(tool_call.function.arguments)

            print(f"\n[调用工具: {func_name}({func_args})]")

            # 真正执行函数
            result = tool_functions[func_name](**func_args)

            # 把工具执行结果追加到历史
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result,
            })

        # 工具结果返回后，再让模型生成最终回复
        final_response = client.chat.completions.create(
            model="deepseek-chat",
            messages=messages,
        )
        reply = final_response.choices[0].message.content
        messages.append({"role": "assistant", "content": reply})
        print(f"\n小速: {reply}")

    else:
        # 模型直接文字回复
        reply = reply_message.content
        messages.append({"role": "assistant", "content": reply})
        print(f"\n小速: {reply}")
