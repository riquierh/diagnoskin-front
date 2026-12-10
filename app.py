import base64
import requests
import streamlit as st

API_URL = "https://diagnoskin-api-735877955336.europe-west1.run.app"

# ===== DESIGN =====
st.set_page_config(page_title="DiagnoSkin", page_icon="🧴", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600&family=Manrope:wght@400;500;600&display=swap');

/* Fond et largeur de page */
.stApp { background-color: #fffcfb; }
[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1120px; padding-top: 1.4rem !important; padding-bottom: 1rem !important; }
hr { margin: 1rem 0 !important; border-color: rgba(58, 46, 42, 0.10) !important; }

/* Espace entre les éléments */
[data-testid="stVerticalBlock"] { gap: 0.9rem; }

/* Typos */
html, body, .stApp, .stMarkdown, label, p, input, textarea, button {
    font-family: 'Manrope', sans-serif !important;
    color: #3A2E2A;
}
h1, h2, h3, .section-title, .reco-title, .produit-nom { font-family: 'Outfit', sans-serif !important; }

/* Titre "diagnoskin" */
.stApp h1 {
    text-align: center !important;
    font-size: 2.3rem !important;
    font-weight: 500 !important;
    letter-spacing: 0.04em;
    background: #f5eee7;
    border-radius: 20px;
    padding: 0.2rem 2rem !important;
    width: fit-content;
    margin: 0 auto !important;
}

/* Titres de section (統一標題與下方框格的距離) */
.section-title {
    font-size: 1.3rem;
    font-weight: 500;
    margin: 0 0 0.4rem 0;
}
.reco-title {
    font-size: 1.3rem;
    font-weight: 500;
    margin: 0.6rem 0 0.4rem 0;
}

/* Blocs mis en valeur */
[data-testid="stFileUploader"], .stTextInput {
    background: #f5eee7;
    border-radius: 20px;
    padding: 1rem 1.3rem;
}
[data-testid="stFileUploader"] section {
    background: #fffcfb;
    border: 1.5px dashed #d9c9bb;
    border-radius: 14px;
}

/* (2) Predicted skin type box */
.skin-box {
    background: #f5eee7;
    border-radius: 20px;
    padding: 1rem 1.4rem;
    text-align: center;
    margin-top: 0.2rem;
}
.skin-box .section-title {
    margin: 0 !important;
}

/* Boutons */
.stButton > button {
    border-radius: 999px;
    background: #f5eee7;
    color: #3A2E2A !important;
    border: 1px solid #e6d8cb;
    padding: 0.55rem 1rem;
    font-family: 'Outfit', sans-serif !important;
    font-weight: 500;
}
.stButton > button:hover { background: #ecdfd3; border-color: #d9c9bb; }

/* (3) Horizontal uniform-height product + review cards */
[class*="st-key-produit_collapsed"] {
    background: #f5eee7;
    border-radius: 18px;
    padding: 0.95rem 1.2rem;
    height: 132px;
    min-height: 132px;
    overflow: hidden;
    gap: 0.4rem;
}
[class*="st-key-produit_expanded"] {
    background: #f5eee7;
    border-radius: 18px;
    padding: 0.95rem 1.2rem;
    min-height: 132px;
    height: auto;
    gap: 0.4rem;
}

.produit-nom {
    font-size: 0.98rem;
    font-weight: 600;
    line-height: 1.3;
    display: -webkit-box;
    -webkit-line-clamp: 4;
    -webkit-box-orient: vertical;
    overflow: hidden;
}
.review-text {
    font-size: 0.86rem;
    line-height: 1.4;
    opacity: 0.9;
}

/* Expand / Collapse full review button */
[class*="st-key-toggle_rev"] button {
    padding: 0.15rem 0.65rem !important;
    font-size: 0.76rem !important;
    min-height: 0 !important;
    height: auto !important;
    background: #fffcfb !important;
    border: 1px solid #d9c9bb !important;
    margin-top: 0.25rem;
}
</style>
""", unsafe_allow_html=True)

# Session state initialization
for key, default in {
    "skin_type": None,
    "last_file_id": None,
    "recommendations": None,
    "warning_message": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


def predict_image(files, param_model):
    """Call /predict API, update session_state, and return JSON response."""
    prediction_endpoint = f"{API_URL}/predict"
    try:
        response = requests.post(prediction_endpoint, files=files, params=param_model)
        response.raise_for_status()
        res_json = response.json()
        st.session_state["skin_type"] = res_json.get("skin_type")
        return res_json
    except requests.exceptions.HTTPError as err:
        st.error(f"HTTP Error {err.response.status_code}: {err.response.text}")
    except Exception as err:
        st.error(f"Request failed: {err}")
    return None


def afficher_produits(data, prefixe="v3", max_chars: int = 115):
    """Display ONLY product name and 1 review in uniform horizontal cards with expand toggle."""
    produits = data
    if isinstance(data, dict):
        listes = [v for v in data.values() if isinstance(v, list)]
        produits = listes[0] if listes else [data]
    if not isinstance(produits, list) or not produits:
        st.info("No matching products found.")
        return

    for i, produit in enumerate(produits):
        expand_key = f"expand_rev_{prefixe}_{i}"
        if expand_key not in st.session_state:
            st.session_state[expand_key] = False

        is_expanded = st.session_state[expand_key]
        container_key = f"produit_{'expanded' if is_expanded else 'collapsed'}_{prefixe}_{i}"

        if isinstance(produit, dict):
            nom = produit.get("products") or produit.get("product_name") or f"Product {i + 1}"
            raw_reviews = produit.get("closest_reviews") or produit.get("reviews") or []
        else:
            nom = str(produit)
            raw_reviews = []

        if isinstance(raw_reviews, list) and raw_reviews:
            full_review = str(raw_reviews[0]).strip()
        elif isinstance(raw_reviews, str):
            full_review = raw_reviews.strip()
        else:
            full_review = "No review available."

        is_long = len(full_review) > max_chars
        shown_review = full_review if (is_expanded or not is_long) else f"{full_review[:max_chars].rstrip()}..."

        with st.container(key=container_key):
            c_prod, c_rev = st.columns([1, 1.55], gap="medium")
            with c_prod:
                st.markdown(f"<div class='produit-nom'>{nom}</div>", unsafe_allow_html=True)
            with c_rev:
                st.markdown(f"<div class='review-text'>“{shown_review}”</div>", unsafe_allow_html=True)
                if is_long:
                    btn_label = "Show less" if is_expanded else "Show full review"
                    if st.button(btn_label, key=f"toggle_rev_{prefixe}_{i}"):
                        st.session_state[expand_key] = not is_expanded
                        st.rerun()
# ===== FIN DESIGN =====


st.title(
    "diagnoskin",
    anchor=False,
    help=None,
    icon=None,
    width="stretch",
    text_alignment="center",
    wrap=True,
)
st.markdown(
    "<p style='text-align:center; font-size:1.1rem; opacity:0.75; margin-top:0.4rem;'>"
    "AI-powered skin diagnosis<br>and personalised routine</p>",
    unsafe_allow_html=True,
)

st.divider()

col_left, col_right = st.columns(2, gap="large")

# ==================== LEFT COLUMN: (1) Centered Square Photo + (2) Predicted Skin Type ====================
with col_left:
    st.markdown(
        "<div class='section-title'>📷 Analyze your skin type</div>",
        unsafe_allow_html=True,
    )

    image_input = st.file_uploader(
        "Upload a picture of your face",
        type=["png", "jpg", "jpeg"],
        accept_multiple_files=False,
    )

    selected_model = "origin"
    param_model = {"model_type": selected_model}
    files = None

    if image_input is not None:
        if isinstance(image_input, list):
            image_input = image_input[0]

        img_bytes = image_input.getvalue()
        files = {"file": (image_input.name, img_bytes, image_input.type)}
        current_file_id = (image_input.name, image_input.size)

        # (1) Square image preview centered horizontally in the left column
        img_b64 = base64.b64encode(img_bytes).decode()
        st.markdown(
            f"<div style='display: flex; justify-content: center; width: 100%; margin: 0.2rem 0;'>"
            f"<img src='data:{image_input.type};base64,{img_b64}' "
            f"style='width: 230px; height: 230px; object-fit: cover; border-radius: 18px; border: 1px solid #e6d8cb;' />"
            f"</div>",
            unsafe_allow_html=True,
        )

        # Automatically detect skin type once when a new image is uploaded
        if st.session_state["last_file_id"] != current_file_id:
            st.session_state["last_file_id"] = current_file_id
            st.session_state["recommendations"] = None
            st.session_state["warning_message"] = None
            with st.spinner("Analyzing your skin..."):
                predict_image(files, param_model)
    else:
        st.session_state["last_file_id"] = None
        st.session_state["skin_type"] = None
        st.session_state["recommendations"] = None
        st.session_state["warning_message"] = None

    # (2) Predicted skin type box
    skin_label = st.session_state["skin_type"] if st.session_state["skin_type"] else "Waiting for photo..."
    st.markdown(
        f"<div class='skin-box'>"
        f"<div class='section-title'>🕵️ Predicted skin type : <b>{skin_label}</b></div>"
        f"</div>",
        unsafe_allow_html=True,
    )


# ==================== RIGHT COLUMN: Needs + Horizontal Recommendations ====================
with col_right:
    st.markdown(
        "<div class='section-title'>💬 Tell us what you need</div>",
        unsafe_allow_html=True,
    )

    guest_request = st.text_input(
        "Describe your need: Cream, Serum, Eye contour…",
        value="",
        placeholder="e.g., I want cream to brighten my face",
    )

    top_n = 3
    n_reviews = 1

    discover_products = st.button("Discover my products", width="stretch")

    # (3) Recommendation section
    st.markdown("<div class='reco-title'>✨ Our best recommendation</div>", unsafe_allow_html=True)

    if discover_products:
        skin_type = st.session_state.get("skin_type")

        if skin_type is None and files is not None:
            with st.spinner("Analyzing your skin..."):
                pred_res = predict_image(files, param_model)
                skin_type = pred_res.get("skin_type") if isinstance(pred_res, dict) else None

        if skin_type is None:
            st.warning("Please upload 1 photo on the left first.")
        elif not guest_request.strip():
            st.warning("Please describe your skin need first.")
        else:
            recommend_endpoint3 = f"{API_URL}/recommend_v3"
            param_v3 = {
                "sentence": guest_request.strip(),
                "top": top_n,
                "skin_type": skin_type,
                "n_reviews": n_reviews,
                "control": 1,
            }
            try:
                with st.spinner("Finding best products..."):
                    response = requests.get(recommend_endpoint3, params=param_v3)
                    response.raise_for_status()
                    res_json = response.json()
                    if "error" in res_json:
                        st.session_state["warning_message"] = (
                            "warning: we were not able to extract your concern from your sentence"
                        )
                        param_v3["control"] = 0
                        response = requests.get(recommend_endpoint3, params=param_v3)
                        response.raise_for_status()
                        res_json = response.json()
                    else:
                        st.session_state["warning_message"] = None

                    st.session_state["recommendations"] = res_json
                    for idx in range(top_n):
                        st.session_state[f"expand_rev_v3_{idx}"] = False
            except requests.exceptions.HTTPError as err:
                st.error(f"HTTP Error {err.response.status_code}: {err.response.text}")
            except Exception as err:
                st.error(f"Request failed: {err}")

    if st.session_state["warning_message"]:
        st.markdown(
            f"<p style='color: #D93025; font-weight: 500; margin-bottom: 0.5rem;'>"
            f"{st.session_state['warning_message']}</p>",
            unsafe_allow_html=True,
        )

    if st.session_state["recommendations"] is not None:
        afficher_produits(st.session_state["recommendations"], "v3")
