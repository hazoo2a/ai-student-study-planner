import streamlit as st
from google import genai
import json
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
st.title("AI-Powered Student Study Planner")

st.write("Create a personalized study schedule based on your assignments, deadlines, priorities, and available study time.")

student_input = st.text_area("Enter your courses, assignments, deadlines, and study availability below.")

if st.button("Generate Study Plan"):
    if not student_input.strip():
        st.warning("Please enter your study information.")
    else:
        prompt = "Extract courses, task names, deadlines, estimated study hours, priorities, availability, and scheduling constraints from the student information. Return a valid JSON object with three fields: tasks, availability, and constraints. Use null for missing information. Do not invent details.\n\nStudent information:\n" + student_input

        response = client.models.generate_content(
            model="gemini-3.1-flash-lite",
            contents=prompt,
            config={"response_mime_type": "application/json"}
        )

        extracted_data = json.loads(response.text)
        st.json(extracted_data)

       
        planning_prompt = "Create a realistic weekly study schedule from Monday to Sunday. Respect deadlines, available study hours, and scheduling constraints. Prioritize urgent and important tasks. Avoid overlapping study sessions. Include the day, start time, end time, course, and task in a clear Markdown table. If there is insufficient study time, explain which tasks cannot be completed.\n\n" + json.dumps(extracted_data) + "\n\nOriginal input:\n" + student_input

        plan_response = client.models.generate_content(
            model="gemini-3.1-flash-lite",
            contents=planning_prompt
        )

        st.session_state["study_plan"] = plan_response.text
        st.session_state["original_input"] = student_input


if "study_plan" in st.session_state:
    st.subheader("Update Your Study Plan")
    changes = st.text_area("Describe any changes to your schedule.")

    if st.button("Update Study Plan"):
        if not changes.strip():
            st.warning("Please describe your changes.")
        else:
            update_prompt = "Update the existing weekly study schedule based on the student's new changes. Respect all deadlines, priorities, remaining workloads, and updated availability. Do not reschedule completed tasks. Avoid overlapping study sessions. Present the revised schedule in a clear Markdown table and explain the changes. Warn the student if any tasks cannot be completed within the available time." + "\n\nCurrent plan:\n" + st.session_state["study_plan"] + "\n\nChanges:\n" + changes
            update_prompt += "\n\nOriginal student information:\n" + st.session_state["original_input"] + "\n\nTreat available study hours as strict constraints. Never schedule outside available hours. If there is insufficient time, report the unfinished tasks and remaining hours. Never invent additional availability."
            updated_response = client.models.generate_content(
                model="gemini-3.1-flash-lite",
                contents=update_prompt
            )

            st.session_state["study_plan"] = updated_response.text
                    
if "study_plan" in st.session_state:
    st.subheader("Current Study Plan")
    st.markdown(st.session_state["study_plan"])
