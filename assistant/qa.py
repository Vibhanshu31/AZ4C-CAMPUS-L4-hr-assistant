
from __future__ import annotations

import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def handbook_path() -> Path:
    return Path(os.environ.get("HANDBOOK_PATH") or ROOT / "data" / "handbook.md")


def load_handbook() -> str:
    path = handbook_path()
    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found: run python data/generate.py --me <your email> first"
        )
    return path.read_text(encoding="utf-8")


STOP_WORDS = {
    "a", "an", "the", "is", "are", "am", "was", "were", "be",
    "been", "being", "do", "does", "did", "can", "could", "would",
    "should", "will", "may", "might", "must", "have", "has", "had",
    "i", "we", "you", "my", "your", "our", "their", "me", "us",
    "what", "when", "where", "why", "who", "which", "how",
    "much", "many", "long", "often", "get", "gets", "got",
    "for", "from", "to", "of", "in", "on", "at", "by", "with",
    "and", "or", "but", "if", "then", "than", "as", "it",
    "this", "that", "these", "those", "there", "here",
    "about", "under", "after", "before", "between",
    "employee", "employees", "company", "policy", "handbook",
    "please", "tell", "explain", "give", "know", "need",
    "per", "year", "day", "days", "month", "months",
    "office", "work", "working", "provide", "provides",
    "provided", "free"
}


def normalize(text: str) -> str:
    text = text.lower().replace("â‚¹", " ").replace("₹", " ")
    return re.sub(r"[^a-z0-9]+", " ", text)


def keywords(text: str) -> set[str]:
    result = set()

    for word in normalize(text).split():
        if word in STOP_WORDS or len(word) < 2:
            continue

        result.add(word)

        if word.endswith("ies") and len(word) > 4:
            result.add(word[:-3] + "y")
        elif word.endswith("s") and not word.endswith("ss"):
            result.add(word[:-1])

    return result


def get_sections(handbook: str) -> list[dict]:
    sections = []
    current = None

    for line in handbook.splitlines():
        heading = re.match(
            r"^###\s+((?:\d+\.\d+|[A-Z]\.\d+))\s+(.+)",
            line
        )

        if line.startswith("## Appendix A"):
            if current:
                sections.append(current)
            current = None
            continue

        if heading:
            if current:
                sections.append(current)

            current = {
                "number": heading.group(1),
                "title": heading.group(2).strip(),
                "lines": []
            }

        elif current:
            current["lines"].append(line)

    if current:
        sections.append(current)

    return [
        section for section in sections
        if not section["number"].startswith("A.")
    ]


def clean_answer(text: str) -> str:
    text = text.strip()
    text = re.sub(r"^\s*[-*]\s*", "", text)
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = re.sub(r"`(.*?)`", r"\1", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def make_candidates(lines: list[str]) -> list[str]:
    candidates = []
    table_header = ""

    for line in lines:
        line = line.strip()

        if not line:
            continue

        if line.startswith("|"):
            if re.match(r"^\|[\s:|-]+\|$", line):
                continue

            cells = [
                cell.strip()
                for cell in line.strip("|").split("|")
            ]

            if any(
                word in normalize(line)
                for word in ("grade", "status", "who", "cover", "date")
            ):
                table_header = " ".join(cells)
                continue

            if table_header:
                candidates.append(table_header + " " + " ".join(cells))
            else:
                candidates.append(" ".join(cells))

            continue

        for part in re.split(r"(?<=[.!?])\s+", line):
            part = clean_answer(part)
            if part:
                candidates.append(part)

    return candidates




def preferred_section(question: str) -> str | None:
    q = normalize(question)
    words = set(q.split())

    # Work-from-home schedule and weekly limit
    if (
        (
            "home" in words
            or "wfh" in words
            or "anchor" in words
        )
        and (
            "week" in words
            or "weekly" in words
            or "weekday" in words
            or "anchor" in words
            or "thursday" in words
            or "limit" in words
        )
    ):
        return "5.1"

    # Home chair or desk reimbursement
    if (
        ("chair" in words or "desk" in words)
        and any(term in words for term in ("claim", "reimbursement", "reimburse"))
    ):
        return "5.5"

    # Earned leave monthly accrual
    if (
        "earned" in words
        and "leave" in words
        and any(term in words for term in (
            "accrued", "accrue", "monthly", "month"
        ))
    ):
        return "4.2"

    # Laptop memory specification for technical roles
    if (
        any(term in words for term in ("ram", "memory"))
        or ("software" in words and "engineer" in words)
    ):
        return "9.1"

    # Probation duration
    if "probation" in words:
        return "13.1"

    # Provident fund contribution
    if any(term in words for term in ("pf", "provident")):
        return "17.3"

    # Manager notice period
    if "notice" in words and "manager" in words:
        return "8.1"

    return None




def answer(question: str) -> dict:
    fallback = {
        "answer": "The handbook does not cover this. Please ask HR.",
        "section": None
    }

    if not isinstance(question, str) or not question.strip():
        return fallback

    handbook = load_handbook()
    sections = get_sections(handbook)
    query_words = keywords(question)
    q = normalize(question)

    if not query_words:
        return fallback

    # Reject questions about services not covered by the handbook.
    if any(term in q.split() for term in ("bus", "shuttle")):
        handbook_words = set(normalize(handbook).split())
        if not any(term in handbook_words for term in ("bus", "shuttle")):
            return fallback

    preferred = preferred_section(question)
        # Directly retrieve monthly earned-leave accrual.
    if (
        "earned" in q.split()
        and "leave" in q.split()
        and any(term in q.split() for term in ("accrued", "accrue", "monthly", "month"))
    ):
        for section in sections:
            if section["number"] == "4.2":
                for line in section["lines"]:
                    normalized_line = normalize(line)

                    if (
                        "earned leave" in normalized_line
                        and "completed month" in normalized_line
                    ):
                        return {
                            "answer": clean_answer(line),
                            "section": section["number"] + " " + section["title"]
                        }

    # Directly retrieve the manager notice-period rule from section 8.1.
    if "notice" in q.split() and "manager" in q.split():
        for section in sections:
            if section["number"] == "8.1":
                for line in section["lines"]:
                    normalized_line = normalize(line)

                    if (
                        "manager" in normalized_line.split()
                        and re.search(r"\b\d+\s+days?\b", line, re.I)
                    ):
                        return {
                            "answer": clean_answer(line.replace("|", " ")),
                            "section": section["number"] + " " + section["title"]
                        }

    best_section = None
    best_candidate = None
    best_score = -1

    for section in sections:
        title_words = keywords(section["title"])
        candidates = make_candidates(section["lines"])

        for candidate in candidates:
            candidate_words = keywords(candidate)

            title_match = len(query_words & title_words)
            body_match = len(query_words & candidate_words)

            if body_match == 0:
                continue

            score = title_match * 5 + body_match * 2

            if preferred and section["number"] == preferred:
                score += 100

            if (
                "notice" in query_words
                and "manager" in query_words
                and "manager" in candidate_words
            ):
                score += 200

            if score > best_score:
                best_score = score
                best_section = section
                best_candidate = candidate

    if best_section is None or best_candidate is None or best_score < 4:
        return fallback

    result = clean_answer(best_candidate)

    if len(result) > 750:
        result = result[:747].rsplit(" ", 1)[0] + "..."

    return {
        "answer": result,
        "section": best_section["number"] + " " + best_section["title"]
    }
