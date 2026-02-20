
# app.py - Streamlit front-end orchestrating Feature 1 and Feature 2
import streamlit as st
import pandas as pd
from src.resume_parser import build_skill_dictionary, extract_skills, read_txt_file, extract_text_from_pdf, extract_text_from_docx
from src.role_matcher import load_role_skill_map, compute_matches
from src.interest_advisor import load_roadmaps, suggest_for_interest

st.set_page_config(page_title="Resume Recommender", layout="wide")
st.title("SkillLens : Resume and Skills Analyzer")

DATA_DIR = "data"
ROLE_SKILL_CSV = DATA_DIR + "/role_skill_map.csv"
ROADMAPS_JSON = DATA_DIR + "/skill_roadmaps.json"

# Load resources
role_skill_df = load_role_skill_map(ROLE_SKILL_CSV)
roadmaps = load_roadmaps(ROADMAPS_JSON)

# Build skill dictionary for NLP extraction
with st.spinner("Building master skill dictionary..."):
    master_skill_list = build_skill_dictionary(ROLE_SKILL_CSV, ROADMAPS_JSON)

# Sidebar menu
menu = st.sidebar.selectbox("Main Menu", ["Feature 1: Role Suitability", "Feature 2: Skill Suggestion by Interest", "About"])

st.sidebar.markdown("### Roles available:")

roles = sorted(role_skill_df['role'].unique())
roles_text = "\n".join([f"- {r}" for r in roles])

st.sidebar.markdown(roles_text)


if menu == "Feature 1: Role Suitability":
    st.header("Feature 1 — Role Suitability and Skill Gaps")

    st.write("Provide your skills (comma-separated) OR upload a resume (pdf).")
    skills_input = st.text_area("Enter your skills set", height=200, placeholder="e.g., Python, SQL, Excel, Pandas")
    uploaded = st.file_uploader("Upload resume (txt/pdf/docx)", type=['txt','pdf','docx'])
    analyze = st.button("Analyze Skills")
    
    if analyze:
        text = ""
        if uploaded is not None:
            fname = uploaded.name.lower()
            try:
                if fname.endswith(".txt"):
                    text = read_txt_file(uploaded)
                elif fname.endswith(".pdf"):
                    text = extract_text_from_pdf(uploaded)
                elif fname.endswith(".docx"):
                    text = extract_text_from_docx(uploaded)
            except Exception as e:
                st.error("Error reading uploaded file: " + str(e))
        if not text and skills_input:
            text = skills_input
        if not text:
            st.error("Please provide skills text or upload a resume.")
        else:
            extracted = extract_skills(text, master_skill_list)
            st.subheader("Extracted Skills")
            if extracted:
                st.write(", ".join(extracted))
            else:
                st.write("No skills extracted. Try simpler skill names or enter comma-separated skills.")
            results = compute_matches(extracted, role_skill_df)
            st.subheader("Role Matches (best → worst)")
            res_df = pd.DataFrame([{"Roles":r["role"], "Match_Percentage": r["match_pct"]} for r in results])
            st.table(res_df)

            st.markdown("---")
            st.subheader("Suggestions (Skill Gaps) for Each Role")
            for r in results:
                st.markdown(f"**{r['role']} — {r['match_pct']}%**")
                if r['missing_skills']:
                    st.write("Suggested skills to learn: " + ", ".join(r['missing_skills']))
                else:
                    st.write("You cover most required skills for this role ✅")
                st.write("")
            st.markdown("---")


elif menu == "Feature 2: Skill Suggestion by Interest":
    st.header("Feature 2 — Skill Suggestion Based on Interest ")
    st.write("Enter a role/field you WANT to learn; the system will recommend a beginner → advanced roadmap.")
    col1, col2 = st.columns([2,1])
    interest = st.text_input("Type desired role/field to learn (e.g., Cloud Engineer, Data Scientist)", "")
    pick = st.selectbox("Or choose one from known roles", [""] + sorted(list(roadmaps.keys())))
    go = st.button("Get Roadmap")
    if go:
        role_name = interest.strip() if interest.strip() else pick
        if not role_name:
            st.error("Please type or choose a role/field.")
        else:
            suggestion, source = suggest_for_interest(role_name, roadmaps, role_skill_df)
            if suggestion is None:
                st.error("No suggestion found for this interest.")
            else:
                st.success(f"Roadmap for {role_name} (source: {source})")
                for lvl in ["beginner","intermediate","advanced"]:
                    st.write("**" + lvl.capitalize() + "**")
                    for item in suggestion.get(lvl, []):
                        st.write("- " + str(item))
                st.write("**Resources**")
                for res in suggestion.get("resources", []):
                    st.write("- " + str(res))
else:
    st.header("About")
    st.markdown(open("README.md").read())
