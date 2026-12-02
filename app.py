
import json
import streamlit as st
import pandas as pd

from database import get_connection
from audittrail.processor import process_pending_events
from audittrail.verifier import verify_audit_chain
from audittrail.i18n import load_translations


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="EthnicWear | Audit Center",
    page_icon="🧵",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --------------------------------------------------
# ADDITIONAL TRANSLATIONS
# Existing locale JSON files remain unchanged.
# --------------------------------------------------

EXTRA = {
    "en": {
        "operator": "Operator name",
        "products": "Product Management",
        "history": "Audit History",
        "monitor": "Integrity Monitor",
        "total_products": "Total products",
        "total_events": "Total audit events",
        "add_product": "Add Product",
        "edit_product": "Edit Product",
        "delete_product": "Delete Product",
        "product_id": "Product ID",
        "product_name": "Product name",
        "category": "Category",
        "occasion": "Occasion",
        "save": "Save Product",
        "update": "Update Product",
        "delete": "Delete selected product",
        "select_product": "Select product",
        "no_products": "No products found.",
        "success_add": "Product added successfully.",
        "success_update": "Product updated successfully.",
        "success_delete": "Product deleted successfully.",
        "history_empty": "No audit history found.",
        "refresh": "Refresh data",
        "verification": "Verify audit history",
        "verified": "Audit history is valid.",
        "failed": "Audit history verification failed.",
        "failed_reason": "Failure reason",
        "sequence": "Sequence",
        "operation": "Operation",
        "actor_label": "Operator",
        "created": "Recorded at",
        "event_hash": "Event hash",
        "field_changes": "Field-level changes",
        "no_selection": "Select a product to view its history.",
        "confirm_delete": "Are you sure you want to delete this product?",
        "db_error": "Could not connect to the database.",
        "processing_error": "Product operation completed, but audit processing failed. Check pending events.",
        "pending": "Pending audit events",
        "all_products": "All products",
    },
    "hi": {
        "operator": "ऑपरेटर का नाम",
        "products": "प्रोडक्ट प्रबंधन",
        "history": "ऑडिट इतिहास",
        "monitor": "इंटीग्रिटी मॉनिटर",
        "total_products": "कुल प्रोडक्ट",
        "total_events": "कुल ऑडिट इवेंट",
        "add_product": "प्रोडक्ट जोड़ें",
        "edit_product": "प्रोडक्ट बदलें",
        "delete_product": "प्रोडक्ट हटाएँ",
        "product_id": "प्रोडक्ट ID",
        "product_name": "प्रोडक्ट का नाम",
        "category": "श्रेणी",
        "occasion": "अवसर",
        "save": "प्रोडक्ट सेव करें",
        "update": "प्रोडक्ट अपडेट करें",
        "delete": "चुना हुआ प्रोडक्ट हटाएँ",
        "select_product": "प्रोडक्ट चुनें",
        "no_products": "कोई प्रोडक्ट नहीं मिला।",
        "success_add": "प्रोडक्ट सफलतापूर्वक जोड़ा गया।",
        "success_update": "प्रोडक्ट सफलतापूर्वक अपडेट हुआ।",
        "success_delete": "प्रोडक्ट सफलतापूर्वक हटाया गया।",
        "history_empty": "कोई ऑडिट इतिहास नहीं मिला।",
        "refresh": "डेटा रिफ्रेश करें",
        "verification": "ऑडिट इतिहास जाँचें",
        "verified": "ऑडिट इतिहास सही है।",
        "failed": "ऑडिट इतिहास की जाँच विफल हुई।",
        "failed_reason": "विफलता का कारण",
        "sequence": "क्रम संख्या",
        "operation": "ऑपरेशन",
        "actor_label": "ऑपरेटर",
        "created": "दर्ज समय",
        "event_hash": "इवेंट हैश",
        "field_changes": "फ़ील्ड में बदलाव",
        "no_selection": "इतिहास देखने के लिए प्रोडक्ट चुनें।",
        "confirm_delete": "क्या आप इस प्रोडक्ट को हटाना चाहते हैं?",
        "db_error": "डेटाबेस से कनेक्शन नहीं हो पाया।",
        "processing_error": "प्रोडक्ट ऑपरेशन हुआ, लेकिन ऑडिट प्रोसेसिंग विफल हुई।",
        "pending": "लंबित ऑडिट इवेंट",
        "all_products": "सभी प्रोडक्ट",
    },
    "gu": {
        "operator": "ઓપરેટરનું નામ",
        "products": "પ્રોડક્ટ મેનેજમેન્ટ",
        "history": "ઓડિટ ઇતિહાસ",
        "monitor": "ઇન્ટેગ્રિટી મોનિટર",
        "total_products": "કુલ પ્રોડક્ટ",
        "total_events": "કુલ ઓડિટ ઇવેન્ટ",
        "add_product": "પ્રોડક્ટ ઉમેરો",
        "edit_product": "પ્રોડક્ટ બદલો",
        "delete_product": "પ્રોડક્ટ કાઢી નાખો",
        "product_id": "પ્રોડક્ટ ID",
        "product_name": "પ્રોડક્ટનું નામ",
        "category": "શ્રેણી",
        "occasion": "પ્રસંગ",
        "save": "પ્રોડક્ટ સેવ કરો",
        "update": "પ્રોડક્ટ અપડેટ કરો",
        "delete": "પસંદ કરેલી પ્રોડક્ટ કાઢી નાખો",
        "select_product": "પ્રોડક્ટ પસંદ કરો",
        "no_products": "કોઈ પ્રોડક્ટ મળી નથી.",
        "success_add": "પ્રોડક્ટ સફળતાપૂર્વક ઉમેરાઈ.",
        "success_update": "પ્રોડક્ટ સફળતાપૂર્વક અપડેટ થઈ.",
        "success_delete": "પ્રોડક્ટ સફળતાપૂર્વક કાઢી નાખવામાં આવી.",
        "history_empty": "કોઈ ઓડિટ ઇતિહાસ મળ્યો નથી.",
        "refresh": "ડેટા રિફ્રેશ કરો",
        "verification": "ઓડિટ ઇતિહાસ તપાસો",
        "verified": "ઓડિટ ઇતિહાસ માન્ય છે.",
        "failed": "ઓડિટ ઇતિહાસની ચકાસણી નિષ્ફળ ગઈ.",
        "failed_reason": "નિષ્ફળતાનું કારણ",
        "sequence": "ક્રમ",
        "operation": "ઓપરેશન",
        "actor_label": "ઓપરેટર",
        "created": "નોંધાયેલ સમય",
        "event_hash": "ઇવેન્ટ હેશ",
        "field_changes": "ફીલ્ડમાં ફેરફાર",
        "no_selection": "ઇતિહાસ જોવા માટે પ્રોડક્ટ પસંદ કરો.",
        "confirm_delete": "શું તમે આ પ્રોડક્ટ કાઢી નાખવા માંગો છો?",
        "db_error": "ડેટાબેઝ સાથે જોડાણ થઈ શક્યું નથી.",
        "processing_error": "પ્રોડક્ટ ઓપરેશન થયું, પરંતુ ઓડિટ પ્રોસેસિંગ નિષ્ફળ ગયું.",
        "pending": "બાકી ઓડિટ ઇવેન્ટ",
        "all_products": "બધી પ્રોડક્ટ",
    },
}


# --------------------------------------------------
# HELPERS
# --------------------------------------------------

def get_products():
    connection = get_connection()

    if connection is None:
        return None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT product_id, product_name, category,
                   price, stock, occasion, updated_at
            FROM products
            ORDER BY product_id
        """)

        return cursor.fetchall()

    finally:
        connection.close()


def get_audit_history(product_id=None):
    connection = get_connection()

    if connection is None:
        return []

    try:
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                e.event_id,
                e.sequence_no,
                e.event_uuid,
                e.table_name,
                e.record_id,
                e.operation,
                e.actor,
                e.created_at,
                e.previous_hash,
                e.event_hash,
                c.field_path,
                c.operation AS field_operation,
                c.old_value,
                c.new_value
            FROM audit_events e
            LEFT JOIN audit_event_changes c
                ON e.event_id = c.event_id
            WHERE e.table_name = 'products'
        """

        params = ()

        if product_id:
            query += " AND e.record_id = %s"
            params = (product_id,)

        query += " ORDER BY e.sequence_no DESC, c.change_id ASC"

        cursor.execute(query, params)

        return cursor.fetchall()

    finally:
        connection.close()


def get_pending_count():
    connection = get_connection()

    if connection is None:
        return 0

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT COUNT(*)
            FROM audit_outbox
            WHERE processed_at IS NULL
        """)

        return cursor.fetchone()[0]

    finally:
        connection.close()


def set_actor(cursor, actor):
    """Set the actor for triggers on this same connection."""

    cursor.execute(
        "SET @audit_actor = %s",
        (actor,),
    )


def save_product(product, actor, operation):
    """Insert, update or delete a product."""

    connection = get_connection()

    if connection is None:
        raise RuntimeError("DATABASE_CONNECTION_FAILED")

    try:
        cursor = connection.cursor()

        set_actor(cursor, actor)

        if operation == "INSERT":

            cursor.execute("""
                INSERT INTO products (
                    product_id, product_name, category,
                    price, stock, occasion
                )
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                product["product_id"],
                product["product_name"],
                product["category"],
                product["price"],
                product["stock"],
                product["occasion"] or None,
            ))

        elif operation == "UPDATE":

            cursor.execute("""
                UPDATE products
                SET product_name = %s,
                    category = %s,
                    price = %s,
                    stock = %s,
                    occasion = %s
                WHERE product_id = %s
            """, (
                product["product_name"],
                product["category"],
                product["price"],
                product["stock"],
                product["occasion"] or None,
                product["product_id"],
            ))

        elif operation == "DELETE":

            cursor.execute("""
                DELETE FROM products
                WHERE product_id = %s
            """, (product["product_id"],))

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

    # Process the outbox only after the product transaction commits.
    # If processing fails, the outbox event remains pending.
    process_pending_events()


# --------------------------------------------------
# STYLING
# --------------------------------------------------

st.markdown("""
<style>
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2.5rem;
    max-width: 1350px;
}
[data-testid="stMetric"] {
    background: #f7f5ff;
    border: 1px solid #ece7ff;
    padding: 16px;
    border-radius: 14px;
}
.hero {
    padding: 24px;
    border-radius: 18px;
    background: linear-gradient(115deg,#24133f,#6d3ca5);
    color: white;
    margin-bottom: 20px;
}
.hero h1 {
    color: white;
    margin: 0;
}
.hero p {
    color: #eee5ff;
    margin-bottom: 0;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# LANGUAGE AND SIDEBAR
# --------------------------------------------------

LANGUAGES = {
    "en": "english",
    "hi": "hindi",
    "gu": "gujarati",
}

with st.sidebar:

    english = load_translations("en")

    locale = st.selectbox(
        english["language"],
        list(LANGUAGES.keys()),
        format_func=lambda code: load_translations(code)[
            LANGUAGES[code]
        ],
    )

    t = load_translations(locale)
    x = EXTRA[locale]

    st.markdown(f"## 🧵 {t['brand']}")
    st.caption(t["subtitle"])
    st.divider()

    actor = st.text_input(
        x["operator"],
        value="Admin",
    ).strip()

    if not actor:
        actor = "Admin"

    if st.button(x["refresh"], use_container_width=True):
        st.rerun()


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    f"""
    <div class="hero">
        <h1>🧵 {t['brand']} · {t['subtitle']}</h1>
        <p>{t['tagline']}</p>
    </div>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# DATABASE CONNECTION AND DATA
# --------------------------------------------------

try:
    products = get_products()

    if products is None:
        st.error(x["db_error"])
        st.stop()

    history = get_audit_history()
    pending_count = get_pending_count()
    verification = verify_audit_chain()

except Exception as error:
    st.error(f"{x['db_error']} {error}")
    st.stop()


# --------------------------------------------------
# OVERVIEW METRICS
# --------------------------------------------------

st.subheader(t["overview"])

m1, m2, m3 = st.columns(3)

m1.metric(
    x["total_products"],
    len(products),
)

m2.metric(
    x["total_events"],
    len(set(row["event_id"] for row in history)),
)

m3.metric(
    x["pending"],
    pending_count,
)


# --------------------------------------------------
# MAIN NAVIGATION
# --------------------------------------------------

tab_products, tab_history, tab_integrity = st.tabs([
    f"🛍️ {x['products']}",
    f"📋 {x['history']}",
    f"🔐 {x['monitor']}",
])


# --------------------------------------------------
# PRODUCT MANAGEMENT
# --------------------------------------------------

with tab_products:

    st.subheader(x["products"])

    if products:

        product_df = pd.DataFrame(products)

        st.dataframe(
            product_df,
            use_container_width=True,
            hide_index=True,
        )

    else:
        st.info(x["no_products"])

    st.divider()

    add_tab, edit_tab, delete_tab = st.tabs([
        x["add_product"],
        x["edit_product"],
        x["delete_product"],
    ])

    # ADD PRODUCT

    with add_tab:

        with st.form("add_product_form"):

            st.markdown(f"### {x['add_product']}")

            new_id = st.text_input(x["product_id"])
            new_name = st.text_input(x["product_name"])
            new_category = st.text_input(x["category"])
            new_price = st.number_input(
                t["price"],
                min_value=0.0,
                value=1000.0,
                step=100.0,
            )
            new_stock = st.number_input(
                t["stock"],
                min_value=0,
                value=10,
                step=1,
            )
            new_occasion = st.text_input(x["occasion"])

            submitted = st.form_submit_button(
                x["save"],
                use_container_width=True,
            )

            if submitted:

                if not new_id.strip() or not new_name.strip() or not new_category.strip():
                    st.error("Product ID, name and category are required.")

                else:
                    try:
                        save_product({
                            "product_id": new_id.strip(),
                            "product_name": new_name.strip(),
                            "category": new_category.strip(),
                            "price": new_price,
                            "stock": new_stock,
                            "occasion": new_occasion.strip(),
                        }, actor, "INSERT")

                        st.success(x["success_add"])
                        st.rerun()

                    except Exception as error:
                        st.error(f"{error}")

    # EDIT PRODUCT

    with edit_tab:

        if products:

            product_ids = [
                p["product_id"] for p in products
            ]

            selected_id = st.selectbox(
                x["select_product"],
                product_ids,
                key="edit_product_id",
            )

            selected = next(
                p for p in products
                if p["product_id"] == selected_id
            )

            with st.form("edit_product_form"):

                edit_name = st.text_input(
                    x["product_name"],
                    value=selected["product_name"],
                )

                edit_category = st.text_input(
                    x["category"],
                    value=selected["category"],
                )

                edit_price = st.number_input(
                    t["price"],
                    min_value=0.0,
                    value=float(selected["price"]),
                    step=100.0,
                )

                edit_stock = st.number_input(
                    t["stock"],
                    min_value=0,
                    value=int(selected["stock"]),
                )

                edit_occasion = st.text_input(
                    x["occasion"],
                    value=selected["occasion"] or "",
                )

                submitted = st.form_submit_button(
                    x["update"],
                    use_container_width=True,
                )

                if submitted:

                    try:
                        save_product({
                            "product_id": selected_id,
                            "product_name": edit_name.strip(),
                            "category": edit_category.strip(),
                            "price": edit_price,
                            "stock": edit_stock,
                            "occasion": edit_occasion.strip(),
                        }, actor, "UPDATE")

                        st.success(x["success_update"])
                        st.rerun()

                    except Exception as error:
                        st.error(str(error))

        else:
            st.info(x["no_products"])

    # DELETE PRODUCT

    with delete_tab:

        if products:

            delete_id = st.selectbox(
                x["select_product"],
                [p["product_id"] for p in products],
                key="delete_product_id",
            )

            st.warning(x["confirm_delete"])

            confirm_delete = st.checkbox(
                x["confirm_delete"],
                key="confirm_delete",
            )

            if st.button(
                x["delete"],
                disabled=not confirm_delete,
            ):

                try:
                    save_product({
                        "product_id": delete_id,
                    }, actor, "DELETE")

                    st.success(x["success_delete"])
                    st.rerun()

                except Exception as error:
                    st.error(str(error))

        else:
            st.info(x["no_products"])


# --------------------------------------------------
# AUDIT HISTORY
# --------------------------------------------------

with tab_history:

    st.subheader(t["changes"])

    product_options = [x["all_products"]] + [
        p["product_id"] for p in products
    ]

    selected_filter = st.selectbox(
        x["select_product"],
        product_options,
    )

    filter_id = (
        None if selected_filter == x["all_products"]
        else selected_filter
    )

    filtered_history = get_audit_history(filter_id)

    if filtered_history:

        event_ids = list(dict.fromkeys(
            row["event_id"] for row in filtered_history
        ))

        for event_id in event_ids:

            event_rows = [
                row for row in filtered_history
                if row["event_id"] == event_id
            ]

            event = event_rows[0]

            with st.expander(
                f"#{event['sequence_no']} · "
                f"{event['record_id']} · "
                f"{event['operation']} · "
                f"{event['created_at']}"
            ):

                c1, c2 = st.columns(2)

                c1.write(
                    f"**{x['actor_label']}:** {event['actor']}"
                )

                c2.write(
                    f"**{x['operation']}:** {event['operation']}"
                )

                st.caption(
                    f"{x['event_hash']}: {event['event_hash']}"
                )

                change_rows = []

                for row in event_rows:

                    if row["field_path"] is None:
                        continue

                    old_value = row["old_value"]
                    new_value = row["new_value"]

                    change_rows.append({
                        t["field"]: row["field_path"],
                        t["before"]: str(old_value),
                        t["after"]: str(new_value),
                        t["event"]: t.get(
                            row["field_operation"],
                            row["field_operation"],
                        ),
                    })

                if change_rows:

                    st.dataframe(
                        pd.DataFrame(change_rows),
                        use_container_width=True,
                        hide_index=True,
                    )

                else:
                    st.info(t["no_changes"])

    else:
        st.info(x["history_empty"])


# --------------------------------------------------
# INTEGRITY MONITOR
# --------------------------------------------------

with tab_integrity:

    st.subheader(t["integrity"])

    if verification["valid"]:

        st.success(
            f"✓ {x['verified']}"
        )

    else:

        st.error(
            f"⚠ {x['failed']}"
        )

        st.write(
            f"**{x['failed_reason']}:** "
            f"{verification['reason']}"
        )

        st.write(
            f"**Failed sequence:** "
            f"{verification['failed_sequence']}"
        )

    a, b = st.columns(2)

    a.metric(
        t["events"],
        verification["checked_events"],
    )

    b.metric(
        x["pending"],
        pending_count,
    )

    if st.button(
        x["verification"],
        use_container_width=True,
    ):
        st.rerun()

    st.divider()

    with st.expander(t["how"]):

        st.write(t["how_text"])

        st.write(t["technical_detail"])

        st.caption(
            "Verification checks event sequence, previous hashes, "
            "event hashes and the stored chain head."
        )
