
"""
resume_parser.py
- Extracts plain text from uploaded files (txt, pdf, docx)
- Uses spaCy PhraseMatcher with a skill dictionary built from role_skill_map and roadmaps
- Falls back to simple regex matching if spaCy model not available
"""
import re
import os
from typing import List, Set
import pandas as pd

# Try to import spaCy and load model; if not available, set spacy to None and use fallback
try:
    import spacy
    from spacy.matcher import PhraseMatcher
    _ = spacy.util.get_package_path("en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")
except Exception:
    try:
        # try to download model if internet available
        import spacy
        spacy.cli.download("en_core_web_sm")
        nlp = spacy.load("en_core_web_sm")
    except Exception:
        spacy = None
        nlp = None

def read_txt_file(file_stream) -> str:
    content = file_stream.read()
    if isinstance(content, bytes):
        try:
            content = content.decode("utf-8", errors="ignore")
        except:
            content = content.decode("latin-1", errors="ignore")
    return content

def extract_text_from_pdf(file_stream) -> str:
    try:
        import pdfplumber
    except Exception:
        return ""
    text = []
    with pdfplumber.open(file_stream) as pdf:
        for p in pdf.pages:
            text.append(p.extract_text() or "")
    return "\\n".join(text)

def extract_text_from_docx(file_stream) -> str:
    try:
        import docx2txt
        # docx2txt.process accepts path or file-like; for simplicity, save temp
        import tempfile
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".docx")
        tmp.write(file_stream.read())
        tmp.close()
        text = docx2txt.process(tmp.name)
        os.unlink(tmp.name)
        return text or ""
    except Exception:
        return ""

def normalize_text(s: str) -> str:
    return re.sub(r"[^a-z0-9\\s\\+\\#\\-\\.\\/]", " ", s.lower())

def build_skill_dictionary(role_skill_csv_path: str, roadmaps_json_path: str) -> List[str]:
    # Read CSV and JSON to collect a master list of skills/phrases
    skills = set()
    try:
        df = pd.read_csv(role_skill_csv_path)
        for s in df['skill'].dropna().unique().tolist():
            skills.add(str(s).strip().lower())
    except Exception:
        pass
    try:
        import json
        with open(roadmaps_json_path, 'r', encoding='utf-8') as f:
            rd = json.load(f)
            # roadmaps keys are role names; also include phrases from lists
            for role, content in rd.items():
                for lvl in ['beginner','intermediate','advanced']:
                    for item in content.get(lvl, []):
                        # take words or phrases like 'data visualization' -> add
                        skills.add(str(item).strip().lower())
    except Exception:
        pass
    # cleanup: split long sentences into shorter probable skill phrases (heuristic)
    cleaned = set()
    for s in skills:
        s = re.sub(r'[^a-z0-9\\s\\+\\#\\-\\.\\/]', ' ', s)
        s = re.sub(r'\\s+', ' ', s).strip()
        if len(s) > 0:
            cleaned.add(s)
    return sorted(cleaned)

def extract_skills(text: str, skill_list: List[str]) -> List[str]:
    """
    Try spaCy PhraseMatcher if available, otherwise fallback to regex matching.
    Returns list of matched skill phrases (lowercased, deduped).
    """
    text_norm = normalize_text(text)
    matches = set()
    if nlp is not None:
        try:
            matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
            patterns = [nlp.make_doc(s) for s in skill_list if s.strip()]
            matcher.add("SKILLS", patterns)
            doc = nlp(text_norm)
            for match_id, start, end in matcher(doc):
                span = doc[start:end].text.strip()
                if span:
                    matches.add(span.lower())
        except Exception:
            # spaCy failed, fallback
            pass
    # fallback regex simple word/phrase search
    if not matches:
        for s in skill_list:
            s_norm = re.escape(s.lower())
            if re.search(r"\\b" + s_norm + r"\\b", text_norm):
                matches.add(s.lower())
    # final cleanup and return sorted
    return sorted(matches)
