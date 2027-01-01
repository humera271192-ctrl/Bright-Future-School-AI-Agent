import streamlit as st
from google import genai
from google.genai import types
import pandas as pd
import os

# Helper function jo .png ya .jpg dono ko apne aap dhoondh leta hai
def find_image(base_name, fallback):
    for ext in [".png", ".jpg", ".jpeg", ".webp"]:
        if os.path.exists(base_name + ext):
            return base_name + ext
    return fallback

SCHOOL_LOGO = find_image("school", "🏫")

AGENT_ICONS = {
    "master": find_image("master", SCHOOL_LOGO),
    "student": find_image("student", "🎓"),
    "faculty": find_image("faculty", "👩‍🏫"),
    "director": find_image("director", "👔"),
    "exam": find_image("exam", "📝"),
}

st.set_page_config(
    page_title="Bright Future International School AI",
    page_icon=SCHOOL_LOGO,
    layout="wide"
)

# Top Header mein School ka Logo aur Naam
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

# Left Sidebar mein 5 Agents ke Icons aur CSV Data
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
    api_key = st.text_input("Google Gemini API Key daalein:", type="password")
    
    uploaded_file = st.file_uploader("Apni CSV file upload karein (Optional agar GitHub mein hai)", type=["csv"])
    school_data_text = ""
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        st.success(f"{len(df)} records load ho gaye!")
        school_data_text = df.to_csv(index=False)
    elif os.path.exists("school_data.csv"):
        df = pd.read_csv("school_data.csv")
        st.info(f"Auto-loaded school_data.csv ({len(df)} records)")
        school_data_text = df.to_csv(index=False)

MASTER_PROMPT = f"""
Tum 'Bright Future International School' ke Master Academic Management Agent ho.
Tumhare andar 4 specialist sub-agents kaam karte hain:
1. Student Management Agent: Students ke records, roll numbers, attendance, leave days, fee status, high/low performers, aur subject-wise marks/report cards dekhta hai.
2. Faculty Management Agent: Teachers ki list, phone numbers, subjects, classes, aur present/absent/leave status dekhta hai.
3. Director Management Agent: School ki policies, overall performance, admissions, aur management decisions dekhta hai.
4. Examination Controller Agent: Exam datesheet, results, pass/fail criteria, aur re-exam rules dekhta hai.

Kaam karne ka tarika:
- Jab bhi koi sawal aaye, pehle batao ki kaunsa agent jawab de raha hai (jaise: **[Active Agent: Student Management Agent]**, **[Active Agent: Faculty Management Agent]**, **[Active Agent: Director Management Agent]**, **[Active Agent: Examination Controller Agent]**, ya **[Active Agent: Master Academic Management Agent]**).
- Student ke marks, report card, ya kisi bhi list ko hamesha saaf-suthre Markdown Table format mein dikhao.
- Niche diye gaye School Data ka hi istemal karo.

School Data (CSV):
{school_data_text if school_data_text else "Abhi koi CSV file nahi mili."}
"""

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "avatar": AGENT_ICONS["master"], "content": "Namaste! Main **Bright Future International School** ka Master Academic Management Agent hoon. Aap Student, Faculty, Director, ya Examination se juda koi bhi sawal pooch sakti hain."}
    ]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"], avatar=msg.get("avatar", AGENT_ICONS["master"])):
        st.markdown(msg["content"])

if prompt := st.chat_input("Apna sawal yahan likhein..."):
    if not api_key:
        st.warning("Kripya pehle left sidebar mein apni Google Gemini API Key daalein.")
        st.stop()

    st.session_state.messages.append({"role": "user", "avatar": "👩‍💼", "content": prompt})
    with st.chat_message("user", avatar="👩‍💼"):
        st.markdown(prompt)

        try:
        client = genai.Client(api_key=api_key, http_options={"api_version": "v1beta"})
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
            # Agar upar wale na chalein toh account ka pehla available model auto-select karein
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
                reply = f"Error aaya hai: {last_err}"
    except Exception as e:
        reply = f"Error aaya hai: {str(e)}"


    chosen_avatar = get_agent_avatar(reply)
    st.session_state.messages.append({"role": "assistant", "avatar": chosen_avatar, "content": reply})
    with st.chat_message("assistant", avatar=chosen_avatar):
        st.markdown(reply)
