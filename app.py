import streamlit as st
from google import genai
import json
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
st.title("AI-Powered Student Study Planner")

st.write("Create a personalized study schedule based on your assignments, deadlines, priorities, and available study time.")

student_input = st.text_area("Enter your courses, assignments, deadlines, and study availability below.")

if st.button("Extract Student Information"):
    if not student_input.strip():
        st.warning("Please enter your study information.")
    else:
        prompt = "Extract [FIELDS] from the student information. Return valid JSON. Use null for missing information. Do not invent details.\n\nStudent information:\n" + student_input

        response = client.models.generate_content(
            model="gemini-3.1-flash-lite",
            contents=prompt,
            config={"response_mime_type": "application/json"}
        )

        extracted_data = json.loads(response.text)
        st.json(extracted_data)
