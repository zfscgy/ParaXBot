from typing import List, Dict
import dotenv
dotenv.load_dotenv()
import os
import openai


class ChatAgent:
    def __init__(self, model: str = "Qwen/Qwen3-8B-FP8"):
        self.model = model
        self.openai_client = openai.OpenAI(api_key="EMPTY", base_url=os.getenv("PARALAX_API_BASE"))

    def chat(self, query: str) -> str:
        response = self.openai_client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": query}]
        )
        return response.choices[0].message.content.split("</think>")[1].strip()


if __name__ == "__main__":
    agent = ChatAgent()
    ans = agent.chat("为什么镜子里看到的自己是左右颠倒的，而非上下颠倒的？")
    print(ans)