import streamlit as st
from google import genai
from google.genai import types
import pandas as pd
import os

SCHOOL_LOGO = "bright future school image.png" if os.path.exists("bright future school image.png") else "🏫"

AGENT_ICONS = {
    "master": "Master academic management agent.jfif" if os.path.exists("Master academic management agent.jfif") else SCHOOL_LOGO,
    "student": "student management agent.jfif" if os.path.exists("student management agent.jfif") else "🎓",
    "faculty": "faculty management agent.jfif" if os.path.exists("faculty management agent.jfif") else "👩‍🏫",
    "director": "director management agent.jfif" if os.path.exists("director management agent.jfif") else "👔",
    "exam": "examination controller agent.jfif" if os.path.exists("examination controller agent.jfif") else "📝",
}

st.set_page_config(page_title="Bright Future International School AI", page_icon=SCHOOL_LOGO, layout="wide")

col_logo, col_title = st.columns([1, 8])
with col_logo:
    if isinstance(SCHOOL_LOGO, str) and "." in SCHOOL_LOGO:
        st.image(SCHOOL_LOGO, width=90)
    else:
        st.markdown(f"# {SCHOOL_LOGO}")
with col_title:
    st.title("Bright Future International School")
    st.subheader("Multi-Agent Academic Management System")

def get_agent_avatar(text):
    t = text.lower()
    if "student management" in t:
        return AGENT_ICONS["student"]
    elif "faculty management" in t:
        return AGENT_ICONS["faculty"]
    elif "director management" in t:
        return AGENT_ICONS["director"]
    elif "examination controller" in t:
        return AGENT_ICONS["exam"]
    return AGENT_ICONS["master"]

saved_key = st.secrets.get("GEMINI_API_KEY", "") if "GEMINI_API_KEY" in st.secrets else ""

with st.sidebar:
    st.header("🤖 Active AI Agents")
    cols = st.columns(5)
    agent_labels = [("Master", "master"), ("Student", "student"), ("Faculty", "faculty"), ("Director", "director"), ("Exam", "exam")]
    for idx, (label, key) in enumerate(agent_labels):
        with cols[idx]:
            icon_val = AGENT_ICONS[key]
            if isinstance(icon_val, str) and "." in icon_val:
                st.image(icon_val, caption=label, use_container_width=True)
            else:
                st.markdown(f"### {icon_val}\n**{label}**")

    st.divider()
    st.header("⚙️ Setup & School Data")
    if saved_key:
        st.success("✅ API Key Permanently Connected")
        api_key = saved_key
    else:
        api_key = st.text_input("Enter Google Gemini API Key:", type="password")
    
    uploaded_file = st.file_uploader("Upload Custom School CSV File (Optional)", type=["csv"])
    school_data_text = ""
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        st.success(f"{len(df)} records loaded successfully!")
        school_data_text = df.to_csv(index=False)
    elif os.path.exists("school_data.csv"):
        df = pd.read_csv("school_data.csv")
        st.info(f"Auto-loaded school_data.csv ({len(df)} records)")
        school_data_text = df.to_csv(index=False)

MASTER_PROMPT = f"""
You are the Master Academic Management Agent for 'Bright Future International School'.
You coordinate four specialized sub-agents:
1. Student Management Agent: Handles student records, roll numbers, attendance percentages, leave days, fee status, high/low performers, and subject-wise marks/report cards.
2. Faculty Management Agent: Handles teacher directories, phone numbers, subjects taught, assigned classes, and present/absent/leave status.
3. Director Management Agent: Handles school policies, overall academic performance, admissions, and administrative decisions.
4. Examination Controller Agent: Handles exam schedules, results, passing criteria, and re-examination rules.

Operating Guidelines:
- Always respond in clear, professional English.
- At the beginning of every response, clearly state which agent is answering (for example: **[Active Agent: Student Management Agent]**, **[Active Agent: Faculty Management Agent]**, **[Active Agent: Director Management Agent]**, **[Active Agent: Examination Controller Agent]**, or **[Active Agent: Master Academic Management Agent]**).
- If a query spans multiple departments, act as the Master Academic Management Agent and combine insights from the relevant sub-agents.
- Always present student marks, report cards, teacher lists, and multi-row records in clean, well-structured Markdown tables.
- Base your answers strictly on the provided School Data below. If specific information is not available in the records, state that clearly.

School Data (CSV):
{school_data_text if school_data_text else "No CSV file is currently loaded."}
"""

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "avatar": AGENT_ICONS["master"], "content": "Welcome! I am the Master Academic Management Agent for **Bright Future International School**. You can ask me anything related to Student Management, Faculty Management, Director Administration, or the Examination Controller."}
    ]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"], avatar=msg.get("avatar", AGENT_ICONS["master"])):
        st.markdown(msg["content"])

if prompt := st.chat_input("Type your question here (e.g., Show the report card of Roll No. 1005)..."):
    if not api_key:
        st.warning("Please enter your Google Gemini API Key in the left sidebar first.")
        st.stop()

    clean_key = api_key.strip()
    st.session_state.messages.append({"role": "user", "avatar": "👩‍💼", "content": prompt})
    with st.chat_message("user", avatar="👩‍💼"):
        st.markdown(prompt)

    try:
        client = genai.Client(api_key=clean_key, http_options={"api_version": "v1beta"})
        reply = None
        last_err = ""
        for m_name in ["gemini-3-flash-preview", "gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash"]:
            try:
                response = client.models.generate_content(
                    model=m_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=MASTER_PROMPT,
                        temperature=0.2
                    )
                )
                reply = response.text
                break
            except Exception as inner_e:
                last_err = str(inner_e)
                continue
        if not reply:
            available = [m.name.replace("models/", "") for m in client.models.list() if "gemini" in m.name.lower()]
            if available:
                response = client.models.generate_content(
                    model=available[0],
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=MASTER_PROMPT,
                        temperature=0.2
                    )
                )
                reply = response.text
            else:
                reply = f"An error occurred: {last_err}"
    except Exception as e:
        reply = f"An error occurred: {str(e)}"

    chosen_avatar = get_agent_avatar(reply)
    st.session_state.messages.append({"role": "assistant", "avatar": chosen_avatar, "content": reply})
    with st.chat_message("assistant", avatar=chosen_avatar):
        st.markdown(reply)
