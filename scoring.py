import re

from config import (
    AI_DATA_TERMS,
    CLINICAL_WORKFLOW_TERMS,
    HEALTHCARE_TERMS,
    LOCATION_PENALTY_TERMS,
    PRODUCT_SYSTEMS_TERMS,
    REMOTE_TERMS,
)
from text_utils import clean_text


def term_in_text(term, text):
    escaped = re.escape(term.lower())
    return re.search(rf"(?<![a-z0-9]){escaped}(?![a-z0-9])", text) is not None


def matched_terms(text, weighted_terms):
    return [term for term in weighted_terms if term_in_text(term, text)]


def weighted_term_score(text, weighted_terms, max_score):
    score = sum(weight for term, weight in weighted_terms.items() if term_in_text(term, text))
    return min(score, max_score)


def keyword_match_score(text):
    text = clean_text(text).lower()

    healthcare_score = weighted_term_score(text, HEALTHCARE_TERMS, 35)
    ai_data_score = weighted_term_score(text, AI_DATA_TERMS, 25)
    workflow_score = weighted_term_score(text, CLINICAL_WORKFLOW_TERMS, 20)
    product_score = weighted_term_score(text, PRODUCT_SYSTEMS_TERMS, 15)
    remote_score = weighted_term_score(text, REMOTE_TERMS, 10)

    score = healthcare_score + ai_data_score + workflow_score + product_score + remote_score

    if healthcare_score and ai_data_score:
        score += 10
    if healthcare_score and workflow_score:
        score += 8
    if healthcare_score and product_score:
        score += 6
    if ai_data_score and workflow_score:
        score += 5

    location_penalty = weighted_term_score(text, LOCATION_PENALTY_TERMS, 18)
    if location_penalty:
        score -= location_penalty if not remote_score else min(location_penalty, 8)

    if not healthcare_score:
        score = min(score, 55)

    return max(min(score, 100), 0)


def classify_role(title, description):
    text = clean_text(f"{title} {description}").lower()

    if matched_terms(text, {"product manager": 1, "product owner": 1, "product analyst": 1, "product operations": 1}):
        return "Product"
    if matched_terms(text, {"data analyst": 1, "data scientist": 1, "analytics": 1, "bi analyst": 1, "business intelligence": 1}):
        return "Data / Analytics"
    if matched_terms(text, {"ai": 1, "machine learning": 1, "ml engineer": 1, "llm": 1, "generative ai": 1}):
        return "AI / ML"
    if matched_terms(text, {"workflow": 1, "clinical workflow": 1, "operations": 1, "implementation": 1, "solutions": 1}):
        return "Workflow / Operations"
    if matched_terms(text, {"clinical": 1, "healthcare": 1, "health care": 1, "hospital": 1, "medical": 1, "ehr": 1, "emr": 1}):
        return "Healthcare / Clinical Systems"

    return "General Remote Role"


def create_ai_summary(title, company, role_category, fit_score, description):
    text = clean_text(f"{title} {company} {description}").lower()

    signals = []

    if matched_terms(text, HEALTHCARE_TERMS):
        signals.append("healthcare relevance")
    if matched_terms(text, CLINICAL_WORKFLOW_TERMS):
        signals.append("workflow systems fit")
    if matched_terms(text, AI_DATA_TERMS):
        signals.append("AI/data alignment")
    if matched_terms(text, PRODUCT_SYSTEMS_TERMS):
        signals.append("product thinking relevance")
    if matched_terms(text, REMOTE_TERMS):
        signals.append("remote-work fit")

    if not signals:
        signals.append("general remote role fit")

    signal_text = ", ".join(signals)

    if fit_score >= 80:
        fit_level = "Strong fit"
    elif fit_score >= 60:
        fit_level = "Good fit"
    elif fit_score >= 40:
        fit_level = "Possible fit"
    else:
        fit_level = "Low fit"

    return f"{fit_level} for your healthcare AI/product systems profile. Main signals: {signal_text}. Role category: {role_category}."


def get_fit_status(score):
    if score >= 80:
        return "strong fit"
    if score >= 60:
        return "good fit"
    if score >= 40:
        return "possible fit"
    return "low fit"
