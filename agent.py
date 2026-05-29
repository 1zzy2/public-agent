import os
import json
from openai import OpenAI
from dotenv import load_dotenv
from tools import search_web, fetch_page, read_file, TOOL_DEFINITIONS

load_dotenv()

client = OpenAI(
    api_key=os.getenv("API_KEY"),
    base_url=os.getenv("BASE_URL"),
)
MODEL = os.getenv("MODEL")

TOOL_MAP = {
    "search_web": search_web,
    "fetch_page": fetch_page,
    "read_file":  read_file,
}

SYSTEM_PROMPT = "你是一个研究助手。请使用工具收集足够信息后，用中文给出清晰完整的摘要回答。"


def run_agent(user_task: str) -> str:
    messages = [
        {"role": "system",  "content": SYSTEM_PROMPT},
        {"role": "user",    "content": user_task},
    ]
    print(f"\n🤖 任务: {user_task}\n{'─'*50}")

    while True:
        response = client.chat.completions.create(
            model=MODEL,
            max_tokens=4096,
            tools=TOOL_DEFINITIONS,
            tool_choice="auto",
            messages=messages,
        )

        msg = response.choices[0].message
        finish_reason = response.choices[0].finish_reason

        messages.append(msg)

        if finish_reason == "stop" or not msg.tool_calls:
            answer = msg.content or ""
            print(f"\n✅ 最终回答:\n{answer}")
            return answer

        for tool_call in msg.tool_calls:
            name  = tool_call.function.name
            try:
                args = json.loads(tool_call.function.arguments)
            except json.JSONDecodeError:
                args = {}

            print(f"  🔧 {name}({json.dumps(args, ensure_ascii=False)})")

            fn = TOOL_MAP.get(name)
            if fn:
                result = fn(**args)
            else:
                result = f"未知工具: {name}"

            print(f"  📄 {str(result)[:80]}...")

            messages.append({
                "role":         "tool",
                "tool_call_id": tool_call.id,
                "content":      str(result),
            })


if __name__ == "__main__":
    run_agent("搜索 2025 年 AI Agent 最新进展，给我写一份 300 字中文摘要")