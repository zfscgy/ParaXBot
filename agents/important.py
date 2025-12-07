from typing import List, Dict
from textwrap import dedent
import json
from agents.base import ChatAgent


def important(chat_agent: ChatAgent, user_instruction: str, tweets: List[Dict]):
    prompt = dedent(f"""
        你是一名推特总结专家，下面你要根据用户的指令判断近期的推特是否重要。如果重要，返回总结。
        用户指令：
        ```
        {user_instruction}
        ```
        近期推特列表：
        ```
        {json.dumps(tweets, ensure_ascii=False, indent=2)}
        ```
        返回格式为：
        ```
        {{
            "important": true/false,
            "summary": "总结内容（如果不重要，直接返回空字符串即可）"
        }}
        ```
    """)
    return chat_agent.chat(prompt)
    