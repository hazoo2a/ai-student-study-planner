import streamlit as st
from google import genai

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
st.title("AI-Powered Student Study Planner")

st.write("Create a personalized study schedule based on your assignments, deadlines, priorities, and available study time.")

student_input = st.text_area("Enter your courses, assignments, deadlines, and study availability below.")

if st.button("Test AI Connection"):
    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents="Say hello in one short sentence."
    )
    st.write(response.text)
