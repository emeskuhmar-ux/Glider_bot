import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent / "knowledge"

def get_all_gliders():
    with open(BASE_DIR / "gliders.json") as f:
        return json.load(f)

def find_best_reference(mission_requirements):
    gliders = get_all_gliders()
    return gliders[0]

def get_papers_for_keyword(keyword):
    with open(BASE_DIR / "papers.json") as f:
        papers = json.load(f)
    return [p for p in papers if keyword.lower() in p["title"].lower()]
