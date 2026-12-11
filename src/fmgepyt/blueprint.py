"""NBEMS FMGE 19-subject reference blueprint weights (300-question standard distribution)."""

from __future__ import annotations

FMGE_BLUEPRINT: dict[str, dict[str, int | str]] = {
    "Anatomy": {"category": "Pre-Clinical", "target_questions": 17},
    "Physiology": {"category": "Pre-Clinical", "target_questions": 17},
    "Biochemistry": {"category": "Pre-Clinical", "target_questions": 17},
    "Pathology": {"category": "Para-Clinical", "target_questions": 13},
    "Microbiology": {"category": "Para-Clinical", "target_questions": 13},
    "Pharmacology": {"category": "Para-Clinical", "target_questions": 13},
    "Forensic Medicine": {"category": "Para-Clinical", "target_questions": 10},
    "Community Medicine": {"category": "Clinical", "target_questions": 30},
    "General Medicine": {"category": "Clinical", "target_questions": 33},
    "General Surgery": {"category": "Clinical", "target_questions": 32},
    "Obstetrics & Gynaecology": {"category": "Clinical", "target_questions": 30},
    "Paediatrics": {"category": "Clinical", "target_questions": 15},
    "Ophthalmology": {"category": "Clinical", "target_questions": 15},
    "Otorhinolaryngology": {"category": "Clinical", "target_questions": 15},
    "Orthopaedics": {"category": "Short", "target_questions": 5},
    "Anaesthesiology": {"category": "Short", "target_questions": 5},
    "Radiology": {"category": "Short", "target_questions": 5},
    "Dermatology": {"category": "Short", "target_questions": 5},
    "Psychiatry": {"category": "Short", "target_questions": 5},
}

SUBJECT_ALIASES: dict[str, str] = {
    "ent": "Otorhinolaryngology",
    "psm": "Community Medicine",
    "spm": "Community Medicine",
    "obg": "Obstetrics & Gynaecology",
    "obgyn": "Obstetrics & Gynaecology",
    "fmt": "Forensic Medicine",
    "medicine": "General Medicine",
    "surgery": "General Surgery",
    "ortho": "Orthopaedics",
    "anaesthesia": "Anaesthesiology",
    "anesthesia": "Anaesthesiology",
    "radio": "Radiology",
    "derma": "Dermatology",
    "psych": "Psychiatry",
    "pediatrics": "Paediatrics",
}


def normalize_subject(raw_subject: str) -> str:
    """Normalize common medical subject abbreviations to canonical NBEMS names."""
    cleaned = raw_subject.strip()
    lower_key = cleaned.lower()
    if lower_key in SUBJECT_ALIASES:
        return SUBJECT_ALIASES[lower_key]
    for canonical in FMGE_BLUEPRINT:
        if canonical.lower() == lower_key:
            return canonical
    return cleaned
