import streamlit as st
import requests
import base64

st.title(
    'diagnoskin',
    anchor=None,
    help=None,
    icon=None,
    width="stretch",
    text_alignment="left",
    wrap=True
    )

# st.subheader(
#     'Analyze your skin type and unleash the power of recommendations',
#     anchor=None,
#     help=None,
#     icon=None,
#     divider=False,
#     width="stretch",
#     text_alignment="left",
#     wrap=True
#     )

st.divider()

image_input = st.file_uploader(
    "Upload a picture of your face",
    type=["png", "jpg", "jpeg"],
    accept_multiple_files=False
)

if image_input is not None:
    # Prepare the multipart/form-data payload
    files = {
        "file": (image_input.name, image_input.getvalue(), image_input.type)
    }
    print(image_input.name,image_input.type , type(image_input.getvalue()))
API_URL = 'https://diagnoskin-api-735877955336.europe-west1.run.app'



if st.button('click me to detect and crop the face'):
    prediction_endpoint = f'{API_URL}/face_detect'
    try:
        response = requests.post(prediction_endpoint, files=files)
        response.raise_for_status()
        st.success("Upload successful!")
        st.write(response.json()["message"])
        st.write(response.json()["faces_detected"])

        st.write(f'image_with_rect : ')
        image_with_rect_bytes = base64.b64decode(response.json()["image_with_rect_base64"])
        # Display in Streamlit
        st.image(image_with_rect_bytes, use_container_width=True)

        st.write(f'image_crop : ')
        image_crop_bytes = base64.b64decode(response.json()["output_image_base64"])
        st.image(image_crop_bytes, use_container_width=True)



    except requests.exceptions.HTTPError as err:
        st.error(f"HTTP Error {response.status_code}: {response.text}")
    except Exception as err:
        st.error(f"Request failed: {err}")



model_types = ["origin", "crop"]

selected_model = st.selectbox(
    label="Choose your model type(predict with whole image or the crop of the face)",
    options=model_types,
    index=0  # Default selected item (set index=None for an empty placeholder)
)

st.write("You selected:", selected_model)

param_model = {"model_type": selected_model}


skin_type = None


def predict_image(files,param_model) :
    prediction_endpoint = f'{API_URL}/predict'
    try:
        response = requests.post(prediction_endpoint, files=files,params=param_model)
        response.raise_for_status()
        st.success("Upload successful!")
        st.json(response.json())
        print(response.json())
        skin_type = response.json()["skin_type"]
    except requests.exceptions.HTTPError as err:
        st.error(f"HTTP Error {response.status_code}: {response.text}")
    except Exception as err:
        st.error(f"Request failed: {err}")
    return response.json()


if st.button('click me to predict'):
    predict_image(files,param_model)


guest_request = st.text_input(
    'Describe your need',
    value="",)

top_n = st.number_input('max_recommends(max 10)', 1,max_value=10)
n_reviews = st.number_input('number_reviews_per_product(max 10)', 1 ,max_value=10)

choices = ['acne', 'greasy_finish', 'hydration', 'softness', 'sensitivity', 'wrinkles', 'dark_spots', 'glow', 'pores', 'dark_circles', 'smell', 'texture', 'price']

list_aspects = st.multiselect(
    label="Choose 1~5 aspects(optional , only work for 1st method of recommendation)",
    options=choices,
    default=['price'],  # Optional: pre-selected items (omit or [] for empty)
    placeholder="Select options...",
    max_selections=5
)
aspects = ",".join(list_aspects)
st.write("You selected:", aspects)


if st.button('recommend with first method'):
    recommend_endpoint = f'{API_URL}/recommend'
    skin_type = predict_image(files,param_model)["skin_type"]
    if skin_type is None :
        st.write("please do a prediction first to get your skin_type")
    param_v1 = {"aspects":aspects,"top":top_n,"skin_type":skin_type}
    try:
        response = requests.get(recommend_endpoint,params=param_v1)
        response.raise_for_status()
        st.json(response.json())
        print(response.json())
    except requests.exceptions.HTTPError as err:
        st.error(f"HTTP Error {response.status_code}: {response.text}")
    except Exception as err:
        st.error(f"Request failed: {err}")

if st.button('recommend with second method'):
    recommend_endpoint2 = f'{API_URL}/recommend_v2'
    skin_type = predict_image(files,param_model)["skin_type"]
    if skin_type is None :
        st.write("please do a prediction first to get your skin_type")
    param_v2 = {"sentence":guest_request,"top":top_n,"skin_type":skin_type}
    try:
        response = requests.get(recommend_endpoint2,params=param_v2)
        response.raise_for_status()
        st.json(response.json())
        print(response.json())
    except requests.exceptions.HTTPError as err:
        st.error(f"HTTP Error {response.status_code}: {response.text}")
    except Exception as err:
        st.error(f"Request failed: {err}")

if st.button('recommend with third method'):
    API_URL = "http://127.0.0.1:8000"
    warning_message = ""
    recommend_endpoint3 = f'{API_URL}/recommend_v3'
    image_predictions = predict_image(files,param_model)
    skin_type = image_predictions["skin_type"]
    proba = image_predictions["probability"]
    control = 1
    if skin_type is None :
        st.write("please do a prediction first to get your skin_type")
    param_v3 = {"sentence":guest_request,"top":top_n,"skin_type":skin_type,"n_reviews":n_reviews,"control":control}
    try:
        response = requests.get(recommend_endpoint3,params=param_v3)
        response.raise_for_status()
        if "error" in response.json() :
            warning_message = "warning: we were not able to extract your concern from your sentence"
            st.write(warning_message)
            print(warning_message)
            param_v3["control"] = 0
            response1 = requests.get(recommend_endpoint3,params=param_v3)
            st.json(response1.json())
            print(response1.json())
        else :
            st.json(response.json())
            print(response.json())


    except requests.exceptions.HTTPError as err:
        st.error(f"HTTP Error {response.status_code}: {response.text}")
    except Exception as err:
        st.error(f"Request failed: {err}")
