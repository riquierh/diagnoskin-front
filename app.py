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
API_URL = 'https://diagnoskin-api-735877955336.europe-west1.run.app/'



if st.button('click me to crop'):
    prediction_endpoint = f'http://127.0.0.1:8000/face_detect'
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


if st.button('click me to predict'):
    prediction_endpoint = f'{API_URL}/predict'
    try:
        response = requests.post(prediction_endpoint, files=files)
        response.raise_for_status()
        st.success("Upload successful!")
        st.json(response.json())
        print(response.json())
    except requests.exceptions.HTTPError as err:
        st.error(f"HTTP Error {response.status_code}: {response.text}")
    except Exception as err:
        st.error(f"Request failed: {err}")


st.text_input(
    'Describe your need',
    value="",
    max_chars=None,
    key=None,
    type="default",
    help=None,
    autocomplete=None,
    on_change="rerun",
    args=None,
    kwargs=None,
    placeholder=None,
    disabled=False,
    required=False,
    label_visibility="visible",
    icon=None,
    validate=None,
    live=False,
    width="stretch",
    bind=None,
    persist_state=None
    )
