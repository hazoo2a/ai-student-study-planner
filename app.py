
import streamlit as st
from google import genai
import json

# Page configuration
st.set_page_config(
    page_title="AI Student Study Planner",
    page_icon="📚",
    layout="wide"
)

# Gemini API configuration
client = genai.Client(
    api_key=st.secrets["GEMINI_API_KEY"]
)

MODEL = "gemini-3.1-flash-lite"

# Application header
st.title("📚 AI-Powered Student Study Planner")

st.write(
    "Create a personalized study schedule based on your "
    "assignments, deadlines, priorities, and available study time."
)

st.caption("COSC 661 | Generative AI and Large Language Models")

st.divider()

# Student instructions
st.subheader("1. Enter Your Study Information")

st.write(
    "Enter your courses, assignments, exams, deadlines, "
    "estimated study hours, and weekly availability."
)

st.caption(
    "Use fictional study information for testing. "
    "Your input is processed by Google Gemini."
)

with st.expander("Example Student Input"):
    st.code(
        "I have a Computer Science assignment due Wednesday "
        "that requires 3 hours, a Math exam on Friday that "
        "requires 4 hours, and a research paper due Sunday "
        "that requires 5 hours.\n\n"
        "I am available Monday through Friday from 6 PM to "
        "9 PM. The Math exam is my highest priority.",
        language="text"
    )

student_input = st.text_area(
    "Enter your study information:",
    height=200,
    max_chars=6000,
    placeholder="Enter your assignments, deadlines, and availability..."
)

# Component 1 and Component 2
if st.button("Generate Study Plan", type="primary"):

    if not student_input.strip():
        st.warning("Please enter your study information.")

    else:
        try:
            with st.spinner("Analyzing your information and generating your study plan..."):

                # Component 1: Information extraction
                prompt = (
                    "Extract courses, task names, deadlines, "
                    "estimated study hours, priorities, availability, "
                    "and scheduling constraints from the student information. "
                    "Return a valid JSON object with three fields: "
                    "tasks, availability, and constraints. "
                    "Use null for missing information. "
                    "Do not invent details.\n\n"
                    "Student information:\n" + student_input
                )

                response = client.models.generate_content(
                    model=MODEL,
                    contents=prompt,
                    config={
                        "response_mime_type": "application/json"
                    }
                )

                extracted_data = json.loads(response.text)

                if not isinstance(extracted_data, dict):
                    raise ValueError("Invalid extracted information.")

                # Component 2: Study plan generation
                planning_prompt = (
                    "Create a realistic weekly study schedule "
                    "from Monday to Sunday. "
                    "Respect deadlines, available study hours, "
                    "and scheduling constraints. "
                    "Treat availability as a strict constraint. "
                    "Never schedule outside available hours. "
                    "Prioritize urgent and important tasks. "
                    "Avoid overlapping study sessions. "
                    "Schedule exam preparation before the exam day "
                    "when the exact exam time is unknown. "
                    "Do not invent missing deadlines or availability. "
                    "Identify missing information when necessary. "
                    "Include the day, start time, end time, course, "
                    "and task in a clear Markdown table. "
                    "Calculate total available and required hours. "
                    "If there is insufficient time, identify unfinished "
                    "tasks and their remaining hours.\n\n"
                    "Extracted information:\n"
                    + json.dumps(extracted_data)
                    + "\n\nOriginal student input:\n"
                    + student_input
                )

                plan_response = client.models.generate_content(
                    model=MODEL,
                    contents=planning_prompt
                )

                if not plan_response.text:
                    raise ValueError("No study plan generated.")

                # Save results for future updates
                st.session_state["extracted_data"] = extracted_data
                st.session_state["study_plan"] = plan_response.text
                st.session_state["original_input"] = student_input
                st.session_state["update_history"] = []

            st.success("Study plan generated successfully!")

        except Exception:
            st.error(
                "Unable to generate a study plan. "
                "Please check your information or try again."
            )

# Display structured information
if "extracted_data" in st.session_state:

    with st.expander("View Extracted Student Information (JSON)"):
        st.json(st.session_state["extracted_data"])

# Component 3: Adaptive replanning
if "study_plan" in st.session_state:

    st.divider()

    st.subheader("2. Update Your Study Plan")

    st.write(
        "Missed a study session, received a new assignment, "
        "or changed your availability? Update your schedule below."
    )

    changes = st.text_area(
        "Describe any changes to your schedule:",
        height=120,
        max_chars=3000,
        placeholder="Example: I missed Monday and cannot study Thursday."
    )

    if st.button("Update Study Plan"):

        if not changes.strip():
            st.warning("Please describe your changes.")

        else:
            try:
                with st.spinner("Updating your study schedule..."):

                    history = st.session_state.get(
                        "update_history", []
                    )

                    update_prompt = (
                        "Update the existing weekly study schedule "
                        "based on the student's latest changes. "
                        "Preserve previous scheduling constraints "
                        "unless the student explicitly changes them. "
                        "Respect deadlines, priorities, remaining "
                        "workload, and updated availability. "
                        "Never schedule outside available hours. "
                        "Do not invent additional availability. "
                        "Do not reschedule completed tasks. "
                        "Avoid overlapping study sessions. "
                        "Schedule exam preparation before the exam day "
                        "when the exam time is unknown. "
                        "If time is insufficient, report unfinished "
                        "tasks and remaining hours instead of "
                        "extending available study hours. "
                        "Present the revised schedule in a clear "
                        "Markdown table and explain the changes.\n\n"
                        "Original student information:\n"
                        + st.session_state["original_input"]
                        + "\n\nPrevious updates:\n"
                        + json.dumps(history)
                        + "\n\nCurrent study plan:\n"
                        + st.session_state["study_plan"]
                        + "\n\nLatest changes:\n"
                        + changes
                    )

                    updated_response = client.models.generate_content(
                        model=MODEL,
                        contents=update_prompt
                    )

                    if not updated_response.text:
                        raise ValueError("No revised plan generated.")

                    st.session_state["study_plan"] = updated_response.text
                    st.session_state["update_history"] = history + [changes]

                st.success("Study plan updated successfully!")

            except Exception:
                st.error(
                    "Unable to update the study plan. "
                    "Your previous plan has been preserved."
                )

# Display the current study plan
if "study_plan" in st.session_state:

    st.divider()

    st.subheader("3. Your Personalized Weekly Study Plan")

    st.markdown(st.session_state["study_plan"])

    st.download_button(
        label="Download Study Plan",
        data=st.session_state["study_plan"],
        file_name="my_study_plan.md",
        mime="text/markdown"
    )

    if st.session_state.get("update_history"):

        with st.expander("View Schedule Update History"):

            for index, update in enumerate(
                st.session_state["update_history"], start=1
            ):
                st.write(f"{index}. {update}")

    st.info(
        "AI-generated schedules may contain mistakes. "
        "Always verify deadlines, study hours, and task priorities."
    )

# Project information
with st.expander("About This Project"):

    st.write(
        "This application helps college students organize their "
        "academic responsibilities using generative AI."
    )

    st.markdown(
        """
        **Generative AI Components**

        1. Information Extraction and Structured JSON Output
        2. LLM-Based Planning and Recommendation
        3. Adaptive Replanning

        **Technologies**

        Python, Streamlit, Google Gemini API, and JSON.
        """
    )

st.divider()

st.caption(
    "Developed by Hazem Zidan | Towson University | "
    "COSC 661 | Fall 2026"
)
