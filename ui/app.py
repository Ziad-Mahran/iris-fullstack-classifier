import os
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://api:8000")

st.title("Iris Classifier")

sl = st.number_input("Sepal length (cm)", 0.0, 10.0, 5.1)
sw = st.number_input("Sepal width (cm)", 0.0, 10.0, 3.5)
pl = st.number_input("Petal length (cm)", 0.0, 10.0, 1.4)
pw = st.number_input("Petal width (cm)", 0.0, 10.0, 0.2)

if st.button("Predict"):
    try:
        r = requests.post(
            f"{API_URL}/predict",
            json={"feature_array": [sl, sw, pl, pw]},
            timeout=10,
        )
        r.raise_for_status()
        st.success(f"Predicted species: {r.json()['prediction']['class_name']}")
    except requests.RequestException as e:
        st.error(f"API error: {e}")