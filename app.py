import streamlit as st
import pandas as pd

from audittrail import AuditLedger, message_for

st.set_page_config(
    page_title="EthnicWear | Audit Center",
    page_icon="🧵",
    layout="wide",
    initial_sidebar_state="expanded",
)

TEXT = {
    "en": {
        "brand": "EthnicWear", "subtitle": "Product Audit Center",
        "overview": "Product activity overview", "secure": "System secure",
        "product": "Product", "sku": "SKU", "price": "Current price",
        "stock": "Available stock", "changes": "What changed?",
        "field": "Field", "before": "Before", "after": "After",
        "activity": "Activity timeline", "integrity": "History integrity",
        "valid": "History verified", "invalid": "Tampering detected",
        "valid_detail": "No unauthorised changes detected in this audit history.",
        "invalid_detail": "The stored history does not match its original hash chain.",
        "actor": "Changed by", "event": "Activity", "time": "Recorded at",
        "added": "Added", "removed": "Removed", "changed": "Updated",
        "language": "Language", "demo": "Demonstrate tampering",
        "demo_help": "Turn this on to see how the system flags a modified audit event.",
        "demo_warning": "Demo mode: one saved audit value has been deliberately changed.",
        "no_changes": "No changes recorded.", "price_up": "increase",
        "price_down": "decrease", "units": "units",
        "how": "How to read this page",
        "how_text": "This page shows what changed in a product, who made the change, and whether the saved history can still be trusted.",
        "hash": "Hash-chain check", "events": "Events checked",
        "recorded": "Recorded changes", "integrity_ok": "All recorded events passed verification.",
        "tagline": "Understand product updates and check that history is trustworthy.",
        "price_field": "Price", "stock_field": "Available stock", "occasion_field": "Occasion",
        "not_specified": "Not specified", "festive": "Festive",
        "manager_name": "Priya Shah", "manager_role": "Store Manager",
        "product_updated": "Product details updated",
    },
    "hi": {
        "brand": "एथनिकवियर", "subtitle": "प्रोडक्ट ऑडिट सेंटर",
        "overview": "प्रोडक्ट गतिविधि", "secure": "सिस्टम सुरक्षित",
        "product": "प्रोडक्ट", "sku": "SKU", "price": "वर्तमान कीमत",
        "stock": "उपलब्ध स्टॉक", "changes": "क्या बदला?",
        "field": "फ़ील्ड", "before": "पहले", "after": "बाद में",
        "activity": "गतिविधि क्रम", "integrity": "इतिहास की जाँच",
        "valid": "इतिहास सही है", "invalid": "छेड़छाड़ मिली",
        "valid_detail": "इस इतिहास में कोई अनधिकृत बदलाव नहीं मिला।",
        "invalid_detail": "सहेजा गया इतिहास मूल हैश चेन से मेल नहीं खाता।",
        "actor": "बदलाव करने वाला", "event": "गतिविधि", "time": "समय",
        "added": "जोड़ा गया", "removed": "हटाया गया", "changed": "बदला गया",
        "language": "भाषा", "demo": "छेड़छाड़ का डेमो",
        "demo_help": "इसे चालू करके देखें कि बदले गए ऑडिट रिकॉर्ड की पहचान कैसे होती है।",
        "demo_warning": "डेमो मोड: एक ऑडिट मान जानबूझकर बदला गया है।",
        "no_changes": "कोई बदलाव दर्ज नहीं हुआ।", "price_up": "बढ़ोतरी",
        "price_down": "कमी", "units": "इकाइयाँ",
        "how": "इस पेज को कैसे समझें",
        "how_text": "यह पेज दिखाता है कि प्रोडक्ट में क्या बदला, किसने बदला और इतिहास सुरक्षित है या नहीं।",
        "hash": "हैश चेन जाँच", "events": "जाँचे गए इवेंट",
        "recorded": "दर्ज बदलाव", "integrity_ok": "सभी इवेंट की जाँच सफल रही।",
        "tagline": "प्रोडक्ट में हुए बदलाव समझें और इतिहास की विश्वसनीयता जाँचें।",
        "price_field": "कीमत", "stock_field": "उपलब्ध स्टॉक", "occasion_field": "अवसर",
        "not_specified": "निर्दिष्ट नहीं", "festive": "त्योहार",
        "manager_name": "प्रिया शाह", "manager_role": "स्टोर मैनेजर",
        "product_updated": "प्रोडक्ट विवरण अपडेट किया गया",
    },
    "gu": {
        "brand": "એથનિકવેર", "subtitle": "પ્રોડક્ટ ઓડિટ સેન્ટર",
        "overview": "પ્રોડક્ટ પ્રવૃત્તિ", "secure": "સિસ્ટમ સુરક્ષિત",
        "product": "પ્રોડક્ટ", "sku": "SKU", "price": "હાલની કિંમત",
        "stock": "ઉપલબ્ધ સ્ટોક", "changes": "શું બદલાયું?",
        "field": "ફીલ્ડ", "before": "પહેલાં", "after": "પછી",
        "activity": "પ્રવૃત્તિ સમયરેખા", "integrity": "ઇતિહાસની ચકાસણી",
        "valid": "ઇતિહાસ માન્ય છે", "invalid": "છેડછાડ મળી",
        "valid_detail": "આ ઓડિટ ઇતિહાસમાં કોઈ અનધિકૃત ફેરફાર મળ્યો નથી.",
        "invalid_detail": "સંગ્રહિત ઇતિહાસ મૂળ હેશ ચેઇન સાથે મેળ ખાતો નથી.",
        "actor": "ફેરફાર કરનાર", "event": "પ્રવૃત્તિ", "time": "સમય",
        "added": "ઉમેર્યું", "removed": "દૂર કર્યું", "changed": "બદલ્યું",
        "language": "ભાષા", "demo": "છેડછાડનું ડેમો",
        "demo_help": "બદલાયેલા ઓડિટ રેકોર્ડને સિસ્ટમ કેવી રીતે ઓળખે છે તે જોવા ચાલુ કરો.",
        "demo_warning": "ડેમો મોડ: એક ઓડિટ મૂલ્ય ઇરાદાપૂર્વક બદલાયું છે.",
        "no_changes": "કોઈ ફેરફાર નોંધાયો નથી.", "price_up": "વધારો",
        "price_down": "ઘટાડો", "units": "એકમો",
        "how": "આ પેજ કેવી રીતે વાંચવું",
        "how_text": "આ પેજ બતાવે છે કે પ્રોડક્ટમાં શું બદલાયું, કોણે બદલ્યું અને ઇતિહાસ વિશ્વસનીય છે કે નહીં.",
        "hash": "હેશ ચેઇન તપાસ", "events": "ચકાસેલા ઇવેન્ટ",
        "recorded": "નોંધાયેલા ફેરફારો", "integrity_ok": "બધા ઇવેન્ટની ચકાસણી સફળ રહી.",
        "tagline": "પ્રોડક્ટમાં થયેલા ફેરફારો સમજો અને ઇતિહાસની વિશ્વસનીયતા તપાસો.",
        "price_field": "કિંમત", "stock_field": "ઉપલબ્ધ સ્ટોક", "occasion_field": "પ્રસંગ",
        "not_specified": "નિર્દિષ્ટ નથી", "festive": "તહેવાર",
        "manager_name": "પ્રિયા શાહ", "manager_role": "સ્ટોર મેનેજર",
        "product_updated": "પ્રોડક્ટની વિગતો અપડેટ થઈ",
    },
}

st.markdown("""
<style>
.block-container {padding-top: 1.6rem; padding-bottom: 2.5rem; max-width: 1250px;}
[data-testid="stMetric"] {background: #f7f5ff; border: 1px solid #ece7ff; padding: 16px 18px; border-radius: 14px;}
[data-testid="stMetricLabel"] {font-size: 0.9rem;}
.hero {padding: 22px 24px; border-radius: 18px; background: linear-gradient(115deg,#24133f,#6d3ca5); color: white; margin-bottom: 20px;}
.hero h1 {color: white; margin: 0; font-size: 2rem;}
.hero p {color: #eee5ff; margin: 6px 0 0 0;}
.status-good {padding: 16px 18px; border-radius: 14px; background: #eaf8ef; border: 1px solid #b9e6c8; color: #14532d;}
.status-bad {padding: 16px 18px; border-radius: 14px; background: #fff0ef; border: 1px solid #ffc7c2; color: #991b1b;}
.small-muted {color: #777; font-size: .86rem;}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 🧵 EthnicWear")
    language_name = st.selectbox("Language / भाषा / ભાષા", ["English", "हिन्दी", "ગુજરાતી"])
    locale = {"English": "en", "हिन्दी": "hi", "ગુજરાતી": "gu"}[language_name]
    t = TEXT[locale]
    st.caption(t["subtitle"])
    st.divider()
    tamper_demo = st.toggle(t["demo"], value=False, help=t["demo_help"])

st.markdown(
    f'<div class="hero"><h1>🧵 {t["brand"]} · {t["subtitle"]}</h1>'
    f'<p>{t["overview"]} — {t['tagline']}</p></div>',
    unsafe_allow_html=True,
)

# A realistic sample product update, recorded through the reusable library.
before = {
    "sku": "SAR-101",
    "name": "Bandhani Saree",
    "price": 2500,
    "inventory": {"available": 20, "reserved": 2},
    "occasion": None,
}
after = {
    "sku": "SAR-101",
    "name": "Bandhani Saree",
    "price": 2800,
    "inventory": {"available": 17, "reserved": 2},
    "occasion": "Festive",
}

ledger = AuditLedger()
ledger.record_change(
    record_id="product-SAR-101",
    actor="Priya Shah · Store Manager",
    old_record=before,
    new_record=after,
)

if tamper_demo:
    ledger.events[0].changes[0].new_value = 9999
    st.warning(t["demo_warning"])

verification = ledger.verify()

left, right = st.columns([1.5, 1])
with left:
    st.subheader(t["overview"])
    st.markdown(f"**{t['product']}:** Bandhani Saree &nbsp;&nbsp; **{t['sku']}:** SAR-101")
    c1, c2, c3 = st.columns(3)
    c1.metric(t["price"], "₹2,800", "₹300")
    c2.metric(t["stock"], "17", "-3")
    c3.metric(t["recorded"], len(ledger.events[0].changes))

with right:
    st.subheader(t["integrity"])
    if verification.valid:
        st.markdown(
            f'<div class="status-good"><b>✓ {t["valid"]}</b><br>{t["valid_detail"]}</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div class="status-bad"><b>⚠ {t["invalid"]}</b><br>{t["invalid_detail"]}</div>',
            unsafe_allow_html=True,
        )
    st.caption(f'{t["events"]}: {verification.checked_events}')

st.divider()
st.subheader(t["changes"])

labels = {
    "price": (t["price_field"], "₹2,500", "₹2,800"),
    "inventory.available": (t["stock_field"], f"20 {t['units']}", f"17 {t['units']}"),
    "occasion": (t["occasion_field"], t["not_specified"], t["festive"]),
}
rows = []
for change in ledger.events[0].changes:
    label, old_value, new_value = labels.get(
        change.field_path,
        (change.field_path, str(change.old_value), str(change.new_value))
    )
    rows.append({
        t["field"]: label,
        t["before"]: old_value,
        t["after"]: new_value,
        t["event"]: t.get(change.operation, change.operation),
    })
st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

st.divider()
st.subheader(t["activity"])
event = ledger.events[0]
st.markdown(f"""
**🧑 {t['actor']}:** {t['manager_name']} · {t['manager_role']}

**📝 {t['event']}:** {t['product_updated']}

**🕒 {t['time']}:** {event.timestamp}

**🔗 {t['hash']}:** `{event.event_hash[:20]}…`
""")

with st.expander(t["how"]):
    st.write(t["how_text"])
    st.write(t["integrity_ok"] if verification.valid else t["invalid_detail"])
    st.caption("Technical detail: SHA-256 hash chain verification")
