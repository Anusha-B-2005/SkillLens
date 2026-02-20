
"""
role_matcher.py
- Loads role_skill_map.csv
- Computes weighted match% for a given set of user skills (strings)
- Returns matched skills and missing skills sorted by weight
"""
import pandas as pd

def load_role_skill_map(path: str):
    df = pd.read_csv(path)
    # normalize
    df['skill_norm'] = df['skill'].astype(str).str.lower().str.strip()
    return df

def compute_matches(user_skills, role_skill_df):
    """
    user_skills: list of strings (lower/any case)
    role_skill_df: DataFrame with columns ['role','skill','weight','skill_norm']
    Returns: list of dicts with role, match_pct, matched_skills, missing_skills (ordered)
    """
    user_norm = set([s.lower().strip() for s in user_skills])
    roles = role_skill_df['role'].unique().tolist()
    results = []
    for role in roles:
        sub = role_skill_df[role_skill_df['role']==role].copy()
        total_weight = sub['weight'].sum()
        if total_weight == 0:
            match_pct = 0.0
        else:
            matched = sub[sub['skill_norm'].isin(user_norm)]
            matched_weight = matched['weight'].sum()
            match_pct = round((matched_weight / total_weight) * 100, 2)
        # missing skills sorted by weight desc
        missing = sub[~sub['skill_norm'].isin(user_norm)].sort_values(by='weight', ascending=False)['skill'].tolist()
        matched_list = sub[sub['skill_norm'].isin(user_norm)]['skill'].tolist()
        results.append({
            "role": role,
            "match_pct": match_pct,
            "matched_skills": matched_list,
            "missing_skills": missing
        })
    # sort by match_pct desc
    results = sorted(results, key=lambda x: x['match_pct'], reverse=True)
    return results
