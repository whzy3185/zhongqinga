from __future__ import annotations

import re
from collections import Counter


def normalize_text(text: str) -> str:
    text = re.sub(r"[\ud800-\udfff]", "", text)
    text = text.replace("\u3000", " ").replace("\xa0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def remove_repeated_headers(page_texts: list[str]) -> list[str]:
    line_counts: Counter[str] = Counter()
    split_pages = []
    for page in page_texts:
        lines = [ln.strip() for ln in page.splitlines() if ln.strip()]
        split_pages.append(lines)
        for ln in lines[:3] + lines[-3:]:
            if 4 <= len(ln) <= 40:
                line_counts[ln] += 1
    repeated = {ln for ln, cnt in line_counts.items() if cnt >= max(3, len(page_texts) // 3)}
    cleaned = []
    for lines in split_pages:
        kept = [ln for ln in lines if ln not in repeated and not re.fullmatch(r"第?\s*\d+\s*页.*", ln)]
        cleaned.append("\n".join(kept))
    return cleaned


def merge_broken_lines(text: str) -> str:
    lines = [ln.strip() for ln in text.splitlines()]
    out: list[str] = []
    for ln in lines:
        if not ln:
            if out and out[-1] != "":
                out.append("")
            continue
        if out and out[-1] and not re.search(r"[。！？；：:）)]$", out[-1]) and not re.match(r"^\s*(图|表|式|\d+(\.\d+)*)", ln):
            out[-1] += ln
        else:
            out.append(ln)
    return "\n".join(out)


def clean_pdf_text(page_texts: list[str]) -> tuple[str, list[str]]:
    pages = [normalize_text(p) for p in page_texts]
    pages = remove_repeated_headers(pages)
    text = "\n\n".join(pages)
    text = merge_broken_lines(text)
    text = normalize_text(text)
    return text, pages
