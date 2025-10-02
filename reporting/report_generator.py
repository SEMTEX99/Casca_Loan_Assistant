from typing import List, Tuple
import os
from app_utils import logger
from app_utils.helpers import (
    iter_business_questions,
    iter_income_questions,
    format_report_markdown,
)
from openai_client.assistant_client import BusinessAnalystAgent


class ReportGenerator:
    def __init__(self, api_key: str, assistant_id: str, vector_store_id: str):
        self.agent = BusinessAnalystAgent(api_key=api_key, assistant_id=assistant_id, vector_store_id=vector_store_id)

    def generate_report(self, company_name: str) -> str:
        logger.info(f"Generating report for: {company_name}")
        bm_sections: List[Tuple[str, str]] = []
        is_sections: List[Tuple[str, str]] = []

        for qid, qtext in iter_business_questions():
            content = self.agent.ask(qtext)
            bm_sections.append((qid, f"## {qid} — {qtext}\n\n{content}\n"))

        for qid, qtext in iter_income_questions():
            content = self.agent.ask(qtext)
            is_sections.append((qid, f"## {qid} — {qtext}\n\n{content}\n"))

        report_md = format_report_markdown(company_name, bm_sections, is_sections)
        return report_md

    def write_report(self, out_path: str, content: str) -> None:
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(content)
        logger.info(f"Report written to: {out_path}")

