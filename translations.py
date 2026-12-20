LANGUAGES = {
    "en": "English",
    "te": "తెలుగు (Telugu)",
    "hi": "हिन्दी (Hindi)",
    "ta": "தமிழ் (Tamil)",
    "kn": "ಕನ್ನಡ (Kannada)"
}

MESSAGES = {
    "en": {
        "expired": "{name} has expired. Do not use it. Please follow safe disposal guidance.",
        "today": "{name} expires today. Please check the package and arrange safe disposal if expired.",
        "before": "{name} will expire in {days} days. Please check your medicine stock."
    },
    "te": {
        "expired": "{name} గడువు ముగిసింది. దీనిని ఉపయోగించవద్దు. సురక్షిత పారవేత సూచనలను అనుసరించండి.",
        "today": "{name} గడువు ఈరోజు ముగుస్తుంది. ప్యాకేజీని తనిఖీ చేయండి.",
        "before": "{name} గడువు {days} రోజుల్లో ముగుస్తుంది. దయచేసి తనిఖీ చేయండి."
    },
    "hi": {
        "expired": "{name} की समय-सीमा समाप्त हो गई है। इसका उपयोग न करें। सुरक्षित निपटान निर्देशों का पालन करें।",
        "today": "{name} की समय-सीमा आज समाप्त हो रही है। कृपया पैक की जाँच करें।",
        "before": "{name} की समय-सीमा {days} दिनों में समाप्त होगी। कृपया जाँच करें।"
    },
    "ta": {
        "expired": "{name} காலாவதியாகிவிட்டது. இதைப் பயன்படுத்த வேண்டாம். பாதுகாப்பான அகற்றும் வழிமுறைகளைப் பின்பற்றவும்.",
        "today": "{name} இன்று காலாவதியாகிறது. மருந்துப் பொதியைச் சரிபார்க்கவும்.",
        "before": "{name} இன்னும் {days} நாட்களில் காலாவதியாகும். சரிபார்க்கவும்."
    },
    "kn": {
        "expired": "{name} ಅವಧಿ ಮುಗಿದಿದೆ. ಇದನ್ನು ಬಳಸಬೇಡಿ. ಸುರಕ್ಷಿತ ವಿಲೇವಾರಿ ಸೂಚನೆಗಳನ್ನು ಅನುಸರಿಸಿ.",
        "today": "{name} ಇಂದು ಅವಧಿ ಮುಗಿಯುತ್ತದೆ. ಪ್ಯಾಕೆಟ್ ಪರಿಶೀಲಿಸಿ.",
        "before": "{name} ಇನ್ನೂ {days} ದಿನಗಳಲ್ಲಿ ಅವಧಿ ಮುಗಿಯುತ್ತದೆ. ಪರಿಶೀಲಿಸಿ."
    }
}

def reminder_message(name, days, language="en"):
    language = language if language in MESSAGES else "en"
    if days < 0:
        key = "expired"
    elif days == 0:
        key = "today"
    else:
        key = "before"
    return MESSAGES[language][key].format(name=name, days=days)
