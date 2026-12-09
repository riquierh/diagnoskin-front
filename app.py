import streamlit as st
import requests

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


"""
## Once we have these, let's call our API in order to retrieve a prediction

See ? No need to load a `model.joblib` file in this app, we do not even need to know anything about Data Science in order to retrieve a prediction...

🤔 How could we call our API ? Of course... The `requests` package 💡

What are the steps to follow in order to call an API ?

1. Which url will you use? Save it in a variable so you can easily change it later...

2. Let's build a dictionary containing the parameters for our API...

3. Let's call our API using the `requests` package...

4. Let's retrieve the prediction from the **JSON** returned by the API...

## Finally, we can display the prediction to the user
"""
