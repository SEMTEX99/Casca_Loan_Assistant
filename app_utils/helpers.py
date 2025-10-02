from typing import Dict, List, Tuple
from datetime import datetime
import os


BUSINESS_QUESTIONS: Dict[str, Dict] = {
    "Q1": {"title": "Q1 – Main Business Segments", "question_text": "What are the company's main business segments?", "shape": "Bullet list of segments with brief description"},
    "Q2": {"title": "Q2 – Revenue by Segment", "question_text": "How much revenue is contributed by each segment? Provide a table with segment, revenue (EUR), and % of total.", "shape": "Table with segment | revenue (EUR) | % of total"},
    "Q3": {"title": "Q3 – Geographic Footprint", "question_text": "What is the company's geographic footprint? List countries/regions of operation.", "shape": "List of countries/regions"},
    "Q4": {"title": "Q4 – Domestic vs. International Sales", "question_text": "What percentage of sales is domestic vs. international? Provide % split.", "shape": "Table or bullets with % share"},
    "Q5": {"title": "Q5 – Most Recognized Brands", "question_text": "Which brands and offerings are most recognized by customers?", "shape": "Bulleted list with short notes"},
    "Q6": {"title": "Q6 – How the Company Generates Revenue", "question_text": "How does the company generate revenue? Provide a concise model overview.", "shape": "Short bullets of monetization mechanisms"},
    "Q7": {"title": "Q7 – Logistics and Supply Chain Assets", "question_text": "What logistics and supply chain assets does the company own? Provide a table with asset type, quantity/capacity, ownership, and source.", "shape": "Table: asset | quantity/capacity | ownership | source"},
    "Q8": {"title": "Q8 – Owned vs. Leased Assets", "question_text": "What is the split between owned and leased assets? Include carrying values, sources, and your calculation logic.", "shape": "Table: Asset Type | % Owned | % Leased | Source"},
    "Q9": {"title": "Q9 – Employee Distribution", "question_text": "What is the employee distribution by segment and geography?", "shape": "Tables: geography and (if available) segment"},
    "Q10": {"title": "Q10 – Revenue Evolution (3–5 Years)", "question_text": "How has the company's revenue developed over the last 3–5 years? Provide table + commentary.", "shape": "Table + short commentary"},
    "Q11": {"title": "Q11 – Strategic Partnerships", "question_text": "What strategic partnerships has the company formed? Bullet list with partner and purpose.", "shape": "Bullets: partner + purpose"},
    "Q12": {"title": "Q12 – Regulations & ESG Impacts", "question_text": "What impact have regulations and ESG policies had on the company and its business model?", "shape": "Short paragraph citing policies"},
    "Q13": {"title": "Q13 – Growth Areas in Public Strategy", "question_text": "What are the growth areas identified in the company's public strategy?", "shape": "Bulleted growth areas"},
    "Q14": {"title": "Q14 – Resilience to Global Risks", "question_text": "How resilient is the company's business model to global risks and challenges? Summarize mitigation strategies.", "shape": "Summary of mitigation strategies"},
    "Q15": {"title": "Q15 – Digital & Operational Innovations", "question_text": "What digital and operational innovations are used by the company?", "shape": "Bulleted list"},
    "Q16": {"title": "Q16 – Management Board & Changes", "question_text": "Who are the members of the management board and were there recent changes? Provide a table.", "shape": "Table: name | role | change status"},
    "Q17": {"title": "Q17 – Ownership Structure & Influences", "question_text": "What is the ownership structure and are there predominant influences?", "shape": "Structured ownership summary"},
    "Q18": {"title": "Q18 – Share Price Movements (5 Years)", "question_text": "If listed, analyze 5-year share price evolution; include commentary and YoY % table.", "shape": "Short commentary + YoY table"},
}


IS_QUESTIONS: Dict[str, Dict] = {
    "Q1": {"title": "IS Q1 – Operating Revenues & YoY Trend", "question_text": "What are the client’s total operating revenues and their YoY trend? Provide table + short trend commentary.", "shape": "Table with yearly revenue, YoY %, short trend commentary"},
    "Q2": {"title": "IS Q2 – Core Revenue Share", "question_text": "What portion of total revenue is generated from core operations? Provide table + bullets.", "shape": "Table (total, core, core %) + 2–3 bullets"},
    "Q3": {"title": "IS Q3 – Gross Profit & Margin Trends", "question_text": "What are the trends in gross profit and gross margin (2021–2024)? Provide table + explanation.", "shape": "Table (gross profit €, gross margin %, YoY change) + explanation"},
    "Q4": {"title": "IS Q4 – EBITDA Evolution (2022–2024)", "question_text": "How has EBITDA evolved over the last 3 years (2022–2024)? Provide table + explanation.", "shape": "Table (EBITDA €, % margin, YoY deltas) + explanation"},
    "Q5": {"title": "IS Q5 – Operating Expense Trends", "question_text": "What are the trends in main operating expense categories (2021–2024)? Provide a clean table + 1–2 sentence comments per line.", "shape": "Clean table of major OPEX + brief commentary"},
    "Q6": {"title": "IS Q6 – Seasonality/Cyclicality", "question_text": "Are there seasonal or cyclical patterns visible in revenue or profitability? Bullet summary.", "shape": "Paragraph or bullets with AR support"},
    "Q7": {"title": "IS Q7 – EBIT Drivers", "question_text": "What are the main contributors to EBIT fluctuations across the years?", "shape": "Commentary: revenue, cost, structural effects; cite AR"},
    "Q8": {"title": "IS Q8 – Profitability vs. Market", "question_text": "Does the client’s profitability indicate competitive performance relative to market? Provide EBITDA & net margins table.", "shape": "Table (EBITDA & net margins 2021–2023) + note on benchmarks"},
    "Q9": {"title": "IS Q9 – Non-Recurring Items", "question_text": "Are there any non-recurring items that materially affect net income? Bullet list with impacts.", "shape": "Bullets of exceptional items with impact; cite AR"},
    "Q10": {"title": "IS Q10 – Price Volatility & Revenue", "question_text": "How has price volatility affected revenue? Bullet points with narrative.", "shape": "Bullets: direct/indirect impacts + AR narrative"},
    "Q11": {"title": "IS Q11 – Inflation & OPEX", "question_text": "How has inflation affected operating expenses? Commentary referencing OPEX trends and report commentary.", "shape": "Commentary linked to OPEX trends + AR inflation refs"},
    "Q12": {"title": "IS Q12 – Margin Compression/Expansion", "question_text": "Have margins been compressing or expanding? Provide margins table + bullets.", "shape": "Table (gross/EBITDA/EBIT/net) + bullets"},
    "Q13": {"title": "IS Q13 – Net Income & Taxes", "question_text": "What are the trends in net income and tax impacts? Provide table + comments.", "shape": "Table (net income, tax expense, ETR) + comments"},
    "Q14": {"title": "IS Q14 – Subsidies & Hedging Influence", "question_text": "Are earnings affected by subsidies, hedging, or other instruments? Bullet points.", "shape": "Bullets (instruments, subsidies) + AR citations"},
    "Q15": {"title": "IS Q15 – Forward Risks & Opportunities", "question_text": "What forward-looking risks or opportunities could influence income growth? Bullets.", "shape": "Bullets: growth drivers + risks; cite AR/guidance"},
    "Q16": {"title": "IS Q16 – Profitability & Leverage vs. Peers", "question_text": "How do profitability and leverage compare to peers? Provide ROE, Net Debt/EBITDA, margins vs sector (if available).", "shape": "Table (ROE, Net Debt/EBITDA, margins vs. sector avg) + commentary"},
}


def iter_business_questions() -> List[Tuple[str, str]]:
    return [(qid, meta["question_text"]) for qid, meta in BUSINESS_QUESTIONS.items()]


def iter_income_questions() -> List[Tuple[str, str]]:
    return [(qid, meta["question_text"]) for qid, meta in IS_QUESTIONS.items()]


def format_report_markdown(company_id: str, bm_sections: List[Tuple[str, str]], is_sections: List[Tuple[str, str]]) -> str:
    ts = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    lines: List[str] = [
        "# Client Analysis – Business Model & Income Statement",
        f"**Company:** {company_id}",
        f"**Generated:** {ts}",
        "",
        "---",
        "",
        "## Section A — Business Model Summary",
        "_Covers Example 1 Q1–Q18._",
        "",
    ]
    for _, md in bm_sections:
        lines.append(md.strip())
        lines.append("")

    lines += [
        "---",
        "",
        "## Section B — Income Statement Analysis",
        "_Covers Example 2 Q1–Q16._",
        "",
    ]
    for _, md in is_sections:
        lines.append(md.strip())
        lines.append("")

    lines += [
        "---",
        "_Generated locally via OpenAI API + Vector Store retrieval._",
    ]
    return "\n".join(lines)


def ensure_out_dir(path: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)

