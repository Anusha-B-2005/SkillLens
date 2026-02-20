## Overview
- Feature 1: Role Suitability - Matches your current skills (from resume or manual input) to job roles, shows match% and missing skills.
- Feature 2: Skill Suggestion by Interest - Enter a role you want to learn and receive a beginner to advanced roadmap.

## Tech Stack
- Python, Pandas, Streamlit
- spaCy for NLP-based skill extraction 
- data/role_skill_map.csv and data/skill_roadmaps.json

## How to run
1. create and activate virtual environment
2. Install dependencies:
   pip install -r requirements.txt
   ### If spaCy model not installed, run:
   python -m spacy download en_core_web_sm
3. Run the app:
   streamlit run app.py

## Project Structure
- data/role_skill_map.csv
- data/skill_roadmaps.json
- src/
  - resume_parser.py
  - role_matcher.py
  - interest_advisor.py
- app.py
- requirements.txt

