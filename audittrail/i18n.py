_MESSAGES = {
    "en": {
        "NO_CHANGES": "The records are identical; no audit event was created.",
        "INVALID_RECORD_ID": "Record ID must be a non-empty string.",
        "INVALID_ACTOR": "Actor must be a non-empty string.",
        "INVALID_RECORD": "Record data must be a dictionary.",
        "CHAIN_VALID": "Audit history is valid.",
        "CHAIN_INVALID": "Audit history verification failed.",
    },
    "hi": {
        "NO_CHANGES": "दोनों रिकॉर्ड समान हैं; कोई ऑडिट इवेंट नहीं बनाया गया।",
        "INVALID_RECORD_ID": "रिकॉर्ड आईडी खाली नहीं हो सकती।",
        "INVALID_ACTOR": "कर्ता का नाम खाली नहीं हो सकता।",
        "INVALID_RECORD": "रिकॉर्ड डेटा डिक्शनरी के रूप में होना चाहिए।",
        "CHAIN_VALID": "ऑडिट इतिहास सही है।",
        "CHAIN_INVALID": "ऑडिट इतिहास की जाँच विफल हुई।",
    },
    "gu": {
        "NO_CHANGES": "બંને રેકોર્ડ સમાન છે; કોઈ ઓડિટ ઇવેન્ટ બનાવવામાં આવી નથી.",
        "INVALID_RECORD_ID": "રેકોર્ડ ID ખાલી ન હોઈ શકે.",
        "INVALID_ACTOR": "કર્તાનું નામ ખાલી ન હોઈ શકે.",
        "INVALID_RECORD": "રેકોર્ડ ડેટા ડિક્શનરી હોવો જોઈએ.",
        "CHAIN_VALID": "ઓડિટ ઇતિહાસ માન્ય છે.",
        "CHAIN_INVALID": "ઓડિટ ઇતિહાસની ચકાસણી નિષ્ફળ ગઈ.",
    },
}

def message_for(code: str, locale: str = "en") -> str:
    """Return a translated message, falling back to English."""
    language = locale.split("-")[0].lower()
    return _MESSAGES.get(language, _MESSAGES["en"]).get(
        code, _MESSAGES["en"].get(code, code)
    )
