
"""
interest_advisor.py
- Loads skill_roadmaps.json
- Provides roadmap for requested role/interest
- If exact role not in DB, attempts heuristic inference from role_skill_map
"""
import json
import pandas as pd
import re

def load_roadmaps(path: str):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def suggest_for_interest(role_name: str, roadmaps: dict, role_skill_df: pd.DataFrame):
    name = role_name.strip()
    if not name:
        return None, "empty"
    # exact match
    if name in roadmaps:
        return roadmaps[name], "db"
    # try case-insensitive
    keys = {k.lower(): k for k in roadmaps.keys()}
    if name.lower() in keys:
        return roadmaps[keys[name.lower()]], "db"
    # heuristic: find skills containing name tokens
    tokens = re.findall(r'\\w+', name.lower())
    pattern = "|".join(tokens)
    candidates = role_skill_df[role_skill_df['skill'].str.contains(pattern, case=False, na=False)]
    if candidates.empty:
        return None, "none"
    # create simple roadmap from top skills
    top_skills = candidates.groupby('skill')['weight'].sum().sort_values(ascending=False).index.tolist()
    roadmap = {
        "beginner": top_skills[:3],
        "intermediate": top_skills[3:6] if len(top_skills)>3 else top_skills[1:4],
        "advanced": top_skills[6:9] if len(top_skills)>6 else top_skills[2:6],
        "resources": ["Search online tutorials for " + name]
    }
    return roadmap, "heuristic"
