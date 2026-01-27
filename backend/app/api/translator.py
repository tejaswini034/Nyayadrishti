# backend/app/api/translator.py

from typing import Optional, List
from fastapi import APIRouter, Query, HTTPException

router = APIRouter()

# -------------------------------------------------------
# SUPPORTED LANGUAGES (LOCKED)
# -------------------------------------------------------

SUPPORTED_LANGUAGES = {
    "en": "English",
    "hi": "Hindi",
    "ta": "Tamil",
    "kn": "Kannada",
}

DEFAULT_LANGUAGE = "en"

# -------------------------------------------------------
# TRANSLATION DICTIONARIES (CURATED, NOT DYNAMIC)
# -------------------------------------------------------

TRANSLATIONS = {
    "en": {
        "dashboard": "Dashboard",
        "cases": "Cases",
        "judges": "Judges",
        "lawyers": "Lawyers",
        "analytics": "Analytics",
        "predictions": "Predictions",
        "anomalies": "Anomaly Detection",
        "search": "Search",
        "login": "Login",
        "logout": "Logout",
        "pending": "Pending",
        "disposed": "Disposed",
        "urgent": "Urgent",
        "admission": "Admission",
        "evidence": "Evidence",
        "arguments": "Arguments",
        "judgment": "Judgment",
        "court": "Court",
        "stage": "Stage",
        "status": "Status",
    },
    "hi": {
        "dashboard": "डैशबोर्ड",
        "cases": "मामले",
        "judges": "न्यायाधीश",
        "lawyers": "वकील",
        "analytics": "विश्लेषण",
        "predictions": "पूर्वानुमान",
        "anomalies": "असामान्यता पहचान",
        "search": "खोज",
        "login": "लॉगिन",
        "logout": "लॉगआउट",
        "pending": "लंबित",
        "disposed": "निपटाए गए",
        "urgent": "जरूरी",
        "admission": "प्रवेश",
        "evidence": "साक्ष्य",
        "arguments": "तर्क",
        "judgment": "निर्णय",
        "court": "न्यायालय",
        "stage": "चरण",
        "status": "स्थिति",
    },
    "ta": {
        "dashboard": "டாஷ்போர்டு",
        "cases": "வழக்குகள்",
        "judges": "நீதிபதிகள்",
        "lawyers": "வழக்கறிஞர்கள்",
        "analytics": "பகுப்பாய்வு",
        "predictions": "கணிப்புகள்",
        "anomalies": "அசாதாரணங்கள்",
        "search": "தேடல்",
        "login": "உள்நுழைவு",
        "logout": "வெளியேறு",
        "pending": "நிலுவையில்",
        "disposed": "தீர்க்கப்பட்டது",
        "urgent": "அவசரம்",
        "admission": "சேர்க்கை",
        "evidence": "ஆதாரம்",
        "arguments": "வாதங்கள்",
        "judgment": "தீர்ப்பு",
        "court": "நீதிமன்றம்",
        "stage": "நிலை",
        "status": "நிலை",
    },
    "kn": {
        "dashboard": "ಡ್ಯಾಶ್‌ಬೋರ್ಡ್",
        "cases": "ವ್ಯಾಜ್ಯಗಳು",
        "judges": "ನ್ಯಾಯಾಧೀಶರು",
        "lawyers": "ವಕೀಲರು",
        "analytics": "ವಿಶ್ಲೇಷಣೆ",
        "predictions": "ಭವಿಷ್ಯವಾಣಿ",
        "anomalies": "ಅಸಾಮಾನ್ಯತೆಗಳು",
        "search": "ಹುಡುಕು",
        "login": "ಲಾಗಿನ್",
        "logout": "ಲಾಗ್‌ಔಟ್",
        "pending": "ಬಾಕಿ ಇರುವ",
        "disposed": "ನಿರ್ಣಯಗೊಂಡ",
        "urgent": "ತುರ್ತು",
        "admission": "ಪ್ರವೇಶ",
        "evidence": "ಸಾಕ್ಷ್ಯ",
        "arguments": "ವಾದಗಳು",
        "judgment": "ತೀರ್ಪು",
        "court": "ನ್ಯಾಯಾಲಯ",
        "stage": "ಹಂತ",
        "status": "ಸ್ಥಿತಿ",
    },
}

# -------------------------------------------------------
# API ENDPOINTS
# -------------------------------------------------------

@router.get("/languages")
async def get_supported_languages():
    return {
        "default": DEFAULT_LANGUAGE,
        "languages": SUPPORTED_LANGUAGES,
        "total": len(SUPPORTED_LANGUAGES),
    }


@router.get("/interface")
async def get_interface_translations(
    language: str = Query(DEFAULT_LANGUAGE),
):
    if language not in SUPPORTED_LANGUAGES:
        language = DEFAULT_LANGUAGE

    return {
        "language": language,
        "language_name": SUPPORTED_LANGUAGES[language],
        "translations": TRANSLATIONS.get(language, TRANSLATIONS[DEFAULT_LANGUAGE]),
    }


@router.get("/translate")
async def translate_term(
    key: str = Query(..., description="Translation key"),
    target_language: str = Query(DEFAULT_LANGUAGE),
):
    if target_language not in SUPPORTED_LANGUAGES:
        raise HTTPException(status_code=400, detail="Unsupported language")

    translation = TRANSLATIONS.get(target_language, {}).get(
        key,
        TRANSLATIONS[DEFAULT_LANGUAGE].get(key, key),
    )

    return {
        "key": key,
        "translated_text": translation,
        "language": target_language,
    }


@router.get("/legal-terms")
async def get_legal_terms(
    language: str = Query(DEFAULT_LANGUAGE),
):
    legal_terms = {
        "en": {
            "petitioner": "Petitioner",
            "respondent": "Respondent",
            "appeal": "Appeal",
        },
        "hi": {
            "petitioner": "याचिकाकर्ता",
            "respondent": "प्रतिवादी",
            "appeal": "अपील",
        },
        "ta": {
            "petitioner": "மனுதாரர்",
            "respondent": "பிரதிவாதி",
            "appeal": "மேல்முறையீடு",
        },
        "kn": {
            "petitioner": "ಅರ್ಜಿದಾರ",
            "respondent": "ಪ್ರತಿವಾದಿ",
            "appeal": "ಅಪೀಲ್ಸ್",
        },
    }

    if language not in legal_terms:
        language = DEFAULT_LANGUAGE

    return {
        "language": language,
        "language_name": SUPPORTED_LANGUAGES[language],
        "terms": legal_terms[language],
        "total_terms": len(legal_terms[language]),
    }
