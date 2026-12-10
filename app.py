import streamlit as st
import requests

API_URL = "https://diagnoskin-api-735877955336.europe-west1.run.app"

# ===== DESIGN =====
st.set_page_config(page_title="DiagnoSkin", page_icon="🧴", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600&family=Manrope:wght@400;500;600&display=swap');

/* Fond et largeur de page */
.stApp { background-color: #fffcfb; }
[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1100px; padding-top: 1.8rem !important; padding-bottom: 1rem !important; }
hr { margin: 1.2rem 0 !important; border-color: rgba(58, 46, 42, 0.10) !important; }

/* Espace entre les éléments */
[data-testid="stVerticalBlock"] { gap: 1.1rem; }

/* Typos */
html, body, .stApp, .stMarkdown, label, p, input, textarea, button {
    font-family: 'Manrope', sans-serif !important;
    color: #3A2E2A;
}
h1, h2, h3, .section-title, .reco-title, .produit-nom { font-family: 'Outfit', sans-serif !important; }

/* Titre "diagnoskin" */
.stApp h1 {
    text-align: center !important;
    font-size: 2.4rem !important;
    font-weight: 500 !important;
    letter-spacing: 0.04em;
    background: #f5eee7;
    border-radius: 20px;
    padding: 0.2rem 2rem !important;
    width: fit-content;
    margin: 0 auto !important;
}

/* Titres de section */
.section-title { font-size: 1.3rem; font-weight: 500; margin: 0 0 0.2rem 0; }
.section-sub   { opacity: 0.65; }
.reco-title {
    text-align: center; font-size: 1.6rem; font-weight: 500;
    text-decoration: underline; text-decoration-thickness: 1px;
    text-underline-offset: 8px; margin: 1.4rem 0 0.4rem 0;
}

/* Blocs mis en valeur */
[data-testid="stFileUploader"], .stTextInput {
    background: #f5eee7;
    border-radius: 20px;
    padding: 1.1rem 1.4rem;
}
[data-testid="stFileUploader"] section {
    background: #fffcfb;
    border: 1.5px dashed #d9c9bb;
    border-radius: 14px;
}

/* Boutons */
.stButton > button {
    border-radius: 999px;
    background: #f5eee7;
    color: #3A2E2A !important;
    border: 1px solid #e6d8cb;
    padding: 0.6rem 1rem;
    font-family: 'Outfit', sans-serif !important;
    font-weight: 500;
}
.stButton > button:hover { background: #ecdfd3; border-color: #d9c9bb; }

/* Type de peau détecté */
.skin-badge {
    text-align: center;
    background: #f5eee7;
    border-radius: 999px;
    padding: 0.55rem 1.2rem;
    margin: 0 auto;
    width: fit-content;
}

/* Un produit = un container, côte à côte */
[class*="st-key-produit"] {
    background: #f5eee7;
    border-radius: 20px;
    padding: 1.3rem 1.5rem;
    height: 100%;
    gap: 0.8rem;
}
[class*="st-key-produit"] p, [class*="st-key-produit"] li { font-size: 0.92rem; margin-bottom: 0.15rem; }
.produit-nom { font-size: 1.15rem; font-weight: 500; margin-bottom: 0.4rem; }
</style>
""", unsafe_allow_html=True)

# Session state initialization
if "skin_type" not in st.session_state:
    st.session_state["skin_type"] = None
if "last_file_id" not in st.session_state:
    st.session_state["last_file_id"] = None


def afficher_skin_type(zone, skin):
    """Display the predicted skin type badge below the button."""
    if skin:
        zone.markdown(f"<div class='skin-badge'>Your skin type : <b>{skin}</b></div>", unsafe_allow_html=True)


def afficher_produits(data, prefixe):
    """Display ONLY product name and 1 review side-by-side."""
    produits = data
    if isinstance(data, dict):
        listes = [v for v in data.values() if isinstance(v, list)]
        produits = listes[0] if listes else [data]
    if not isinstance(produits, list) or not produits:
        st.info("No matching products found.")
        return

    colonnes = st.columns(len(produits), gap="medium")
    for i, (produit, col) in enumerate(zip(produits, colonnes)):
        with col:
            with st.container(key=f"produit_{prefixe}_{i}"):
                if not isinstance(produit, dict):
                    st.markdown(f"<div class='produit-nom'>{produit}</div>", unsafe_allow_html=True)
                    continue

                # 1. Product Name ONLY
                nom = produit.get("products") or produit.get("product_name") or f"Product {i + 1}"
                st.markdown(f"<div class='produit-nom'>{nom}</div>", unsafe_allow_html=True)

                # 2. ONLY 1 Review
                reviews = produit.get("closest_reviews") or produit.get("reviews") or []
                if isinstance(reviews, list) and reviews:
                    first_rev = str(reviews[0]).strip()
                    if first_rev:
                        st.markdown(f"- {first_rev}")
                elif isinstance(reviews, str) and reviews.strip():
                    st.markdown(f"- {reviews.strip()}")
# ===== FIN DESIGN =====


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


st.title(
    "diagnoskin",
    anchor=None,
    help=None,
    icon=None,
    width="stretch",
    text_alignment="left",
    wrap=True,
)
st.markdown(
    "<p style='text-align:center; font-size:1.1rem; opacity:0.75; margin-top:0.4rem;'>"
    "AI-powered skin diagnosis<br>and personalised routine</p>",
    unsafe_allow_html=True,
)

st.divider()

col_left, col_right = st.columns(2, gap="large")

with col_left:
    st.markdown(
        "<div class='section-title'>📷 Analyze your skin type</div>"
        "<div class='section-sub'>Upload 1 photo of your face</div>",
        unsafe_allow_html=True,
    )

    image_input = st.file_uploader(
        "Upload a picture of your face",
        type=["png", "jpg", "jpeg"],
        accept_multiple_files=False,
    )

    files = None
    if image_input is not None:
        if isinstance(image_input, list):
            image_input = image_input[0]

        current_file_id = (image_input.name, image_input.size)
        if st.session_state["last_file_id"] != current_file_id:
            st.session_state["last_file_id"] = current_file_id
            st.session_state["skin_type"] = None

        st.image(image_input, width="stretch")
        files = {"file": (image_input.name, image_input.getvalue(), image_input.type)}
    else:
        st.session_state["last_file_id"] = None
        st.session_state["skin_type"] = None

    selected_model = "origin"
    param_model = {"model_type": selected_model}

    discover_skin = st.button("Discover my skin type", width="stretch")
    zone_skin_type = st.empty()

    if discover_skin:
        if files is None:
            st.warning("Please upload 1 photo first.")
        else:
            with st.spinner("Analyzing your skin..."):
                predict_image(files, param_model)

    if st.session_state["skin_type"] is not None:
        afficher_skin_type(zone_skin_type, st.session_state["skin_type"])


with col_right:
    st.markdown(
        "<div class='section-title'>💬 Tell us what you need</div>"
        "<div class='section-sub'>Cream, serum, eye contour… </div>",
        unsafe_allow_html=True,
    )

    guest_request = st.text_input(
        "Describe your need",
        value="",
        placeholder="e.g., I want cream to brighten my face",
    )

    top_n = 3
    n_reviews = 1

    discover_products = st.button("Discover my products", width="stretch")


st.markdown("<div class='reco-title'>✨ Our best recommendation</div>", unsafe_allow_html=True)

if discover_products:
    skin_type = st.session_state.get("skin_type")

    if skin_type is None and files is not None:
        with st.spinner("Analyzing your skin..."):
            pred_res = predict_image(files, param_model)
            skin_type = pred_res.get("skin_type") if isinstance(pred_res, dict) else None
            if skin_type is not None:
                afficher_skin_type(zone_skin_type, skin_type)

    if skin_type is None:
        st.warning("Please upload a photo and click 'Discover my skin type' first.")
    elif not guest_request.strip():
        st.warning("Please describe your skin need first.")
    else:
        recommend_endpoint3 = f"{API_URL}/recommend_v3"
        param_v3 = {
            "sentence": guest_request.strip(),
            "top": top_n,
            "skin_type": skin_type,
            "n_reviews": n_reviews,
            "control" :1
        }
        try:
            with st.spinner("Finding best products..."):
                response = requests.get(recommend_endpoint3, params=param_v3)
                response.raise_for_status()
                res_json = response.json()
                if "error" in res_json:
                    warning_message = "warning: we were not able to extract your concern from your sentence"
                    st.write(warning_message)
                    param_v3["control"] = 0
                    response = requests.get(recommend_endpoint3,params=param_v3)
                    res_json = response.json()
                    afficher_produits(res_json, "v3")
                else:
                    afficher_produits(res_json, "v3")
        except requests.exceptions.HTTPError as err:
            st.error(f"HTTP Error {err.response.status_code}: {err.response.text}")
        except Exception as err:
            st.error(f"Request failed: {err}")
