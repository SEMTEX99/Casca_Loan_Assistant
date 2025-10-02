import time
from typing import Optional
from openai import OpenAI
from app_utils import logger


BUSINESS_ASSISTANT_SYSTEM_PROMPT = (
    "You are a professional Business Analyst Assistant. Cite sources with trust and page/section when available."
)
INCOME_ASSISTANT_SYSTEM_PROMPT = (
    "You are a professional Income Statement Analyst Assistant. Cite sources, avoid fabricating numbers."
)


class BusinessAnalystAgent:
    def __init__(self, api_key: str, assistant_id: str, vector_store_id: str):
        self.client = OpenAI(api_key=api_key)
        self.assistant_id = assistant_id
        self.vector_store_id = vector_store_id

    def ask(self, question: str, extra_instructions: Optional[str] = None, temperature: float = 0.2, top_p: float = 0.9) -> str:
        logger.hr()
        logger.info(f"QUESTION ⇒ {question}")
        if extra_instructions:
            logger.info(f"(weights/instructions) {extra_instructions}")

        thread = self.client.beta.threads.create(
            tool_resources={"file_search": {"vector_store_ids": [self.vector_store_id]}}
        )

        self.client.beta.threads.messages.create(
            thread_id=thread.id,
            role="user",
            content=question,
        )

        run = self.client.beta.threads.runs.create(
            thread_id=thread.id,
            assistant_id=self.assistant_id,
            model="gpt-4.1-mini",
            temperature=temperature,
            top_p=top_p,
        )

        while True:
            time.sleep(0.6)
            r = self.client.beta.threads.runs.retrieve(thread_id=thread.id, run_id=run.id)
            if r.status in ("completed", "failed", "cancelled", "expired"):
                break

        if r.status != "completed":
            logger.err(f"Run ended with status: {r.status}")
            return f"_Run failed with status: {r.status}_"

        msgs = self.client.beta.threads.messages.list(thread_id=thread.id)
        content = ""
        for m in msgs.data:
            if m.role == "assistant":
                for block in m.content:
                    if block.type == "text":
                        content += block.text.value + "\n"
                break

        logger.info("RESPONSE ⇓")
        logger.hr("=")
        print(content.strip(), flush=True)
        logger.hr("=")
        return content.strip()

