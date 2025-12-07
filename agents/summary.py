from typing import List, Dict
from textwrap import dedent
import json
from agents.base import ChatAgent


def summary(chat_agent: ChatAgent, user_instruction: str, tweets: List[Dict]):
    prompt = dedent(f"""
        你是一名推特总结专家，下面你要根据用户的指令总结近期的推特。
        用户指令：
        ```
        {user_instruction}
        ```
        近期推特列表：
        ```
        {json.dumps(tweets, ensure_ascii=False, indent=2)}
        ```
        请直接返回你的总结内容。
    """)
    return chat_agent.chat(prompt)
    
