import streamlit as st
from google import genai
from google.genai import types
import pandas as pd
import os
import base64

SCHOOL_LOGO = "bright future school image.png" if os.path.exists("bright future school image.png") else "🏫"

AGENT_ICONS = {
    "master": "Master academic management agent.jfif" if os.path.exists("Master academic management agent.jfif") else SCHOOL_LOGO,
    "student": "student management agent.jfif" if os.path.exists("student management agent.jfif") else "🎓",
    "faculty": "faculty management agent.jfif" if os.path.exists("faculty management agent.jfif") else "👩‍🏫",
    "director": "director management agent.jfif" if os.path.exists("director management agent.jfif") else "👔",
    "exam": "examination controller agent.jfif" if os.path.exists("examination controller agent.jfif") else "📝",
}

def img_to_html(img_path, size=85):
    if isinstance(img_path, str) and os.path.exists(img_path):
        ext = img_path.split(".")[-1].lower()
        mime = "jpeg" if ext in ["jpg", "jpeg", "jfif"] else "png"
        with open(img_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        return f'<img src="data:image/{mime};base64,{b64}" style="width:{size}px; height:{size}px; object-fit:contain; border-radius:12px; display:block; margin:0 auto 8px auto;" />'
    return f'<div style="font-size:48px; line-height:{size}px; height:{size}px; margin-bottom:8px;">{img_path}</div>'

st.set_page_config(page_title="Bright Future International School AI", page_icon=SCHOOL_LOGO, layout="wide")

# Royal Blue-White Theme & Uniform Agent Cards CSS
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #f0f5ff 0%, #ffffff 55%, #eef2ff 100%);
}
.school-banner {
    background: linear-gradient(90deg, #1e3a8a 0%, #2563eb 100%);
    padding: 20px 25px;
    border-radius: 15px;
    color: white;
    box-shadow: 0 4px 15px rgba(30, 58, 138, 0.18);
    margin-bottom: 18px;
}
.school-banner h1 {
    color: #ffffff !important;
    margin: 0;
    font-size: 2rem;
}
.school-banner p {
    color: #dbeafe !important;
    margin: 5px 0 0 0;
    font-size: 1.05rem;
}
.agent-card {
    background-color: #ffffff;
    border: 1px solid #dbeafe;
    border-top: 4px solid #2563eb;
    border-radius: 14px;
    padding: 16px 10px;
    text-align: center;
    box-shadow: 0 3px 10px rgba(30, 58, 138, 0.08);
    height: 175px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
}
.agent-title {
    font-weight: 700;
    color: #1e3a8a;
    font-size: 0.95rem;
    margin-top: 4px;
}
.agent-role {
    font-size: 0.78rem;
    color: #64748b;
    margin-top: 2px;
}
</style>
""", unsafe_allow_html=True)

# Top Header with School Logo and Royal Banner
col_logo, col_title = st.columns([1.2, 8.8])
with col_logo:
    if isinstance(SCHOOL_LOGO, str) and os.path.exists(SCHOOL_LOGO):
        st.image(SCHOOL_LOGO, width=100)
    else:
        st.markdown(f"# {SCHOOL_LOGO}")
with col_title:
    st.markdown("""
    <div class="school-banner">
        <h1>Bright Future International School</h1>
        <p>Multi-Agent Academic Management System • Powered by AI</p>
    </div>
    """, unsafe_allow_html=True)

# Main Screen 5 Uniform Agent Cards
st.markdown("### 🤖 Our 5 Academic AI Agents")
agent_cards = [
    ("Master Agent", "master", "Central Coordinator"),
    ("Student Agent", "student", "Marks, Attendance & Fees"),
    ("Faculty Agent", "faculty", "Teachers & Leave Status"),
    ("Director Agent", "director", "Fee Structure & Policies"),
    ("Exam Controller", "exam", "Datesheet & Results")
]

cols = st.columns(5)
for idx, (title, key, desc) in enumerate(agent_cards):
    with cols[idx]:
        icon_html = img_to_html(AGENT_ICONS[key], size=82)
        st.markdown(f"""
        <div class="agent-card">
            {icon_html}
            <div class="agent-title">{title}</div>
            <div class="agent-role">{desc}</div>
        </div>
        """, unsafe_allow_html=True)

st.divider()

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

# Left Sidebar
with st.sidebar:
    st.header("⚙️ System & Data Control")
    if saved_key:
        st.success("✅ API Key Permanently Connected")
        api_key = saved_key
    else:
        api_key = st.text_input("Enter Google Gemini API Key:", type="password")
    
    uploaded_file = st.file_uploader("Upload Custom School CSV (Optional)", type=["csv"])
    school_data_text = ""
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        st.success(f"{len(df)} records loaded!")
        school_data_text = df.to_csv(index=False)
    elif os.path.exists("school_data.csv"):
        df = pd.read_csv("school_data.csv")
        st.info(f"📊 Auto-loaded: school_data.csv ({len(df)} records)")
        school_data_text = df.to_csv(index=False)

    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.messages = [
            {"role": "assistant", "avatar": AGENT_ICONS["master"], "content": "Welcome! I am the Master Academic Management Agent for **Bright Future International School**. You can ask me anything related to Student Management, Faculty Management, Director Administration (including Class 1–12 Fee Structure), or the Examination Controller."}
        ]
        st.rerun()

# Complete Class 1 to 12 Fee Structure (Built-in Official Data)
FEE_STRUCTURE_DATA = """
Official Fee Structure for Bright Future International School (Academic Session 2027-28):
| Class | Admission Fee (One-Time) | Quarterly Tuition Fee | Annual Activity & Lab Fee | Total Annual Fee |
|---|---|---|---|---|
| Class 1 | ₹5,000 | ₹6,000 | ₹3,000 | ₹32,000 |
| Class 2 | ₹5,000 | ₹6,200 | ₹3,000 | ₹32,800 |
| Class 3 | ₹5,000 | ₹6,500 | ₹3,500 | ₹34,500 |
| Class 4 | ₹5,000 | ₹6,800 | ₹3,500 | ₹35,700 |
| Class 5 | ₹5,000 | ₹7,000 | ₹4,000 | ₹37,000 |
| Class 6 | ₹6,000 | ₹7,500 | ₹4,500 | ₹40,500 |
| Class 7 | ₹6,000 | ₹7,800 | ₹4,500 | ₹41,700 |
| Class 8 | ₹6,000 | ₹8,200 | ₹5,000 | ₹43,800 |
| Class 9 | ₹7,500 | ₹9,000 | ₹6,000 | ₹49,500 |
| Class 10 | ₹7,500 | ₹9,500 | ₹6,500 | ₹52,000 |
| Class 11 (Science/Commerce/Arts) | ₹8,500 | ₹10,500 | ₹7,500 | ₹58,000 |
| Class 12 (Science/Commerce/Arts) | ₹8,500 | ₹11,000 | ₹7,500 | ₹60,000 |

Additional Fee Policies:
- Monthly/Quarterly Fee Due Date: 10th of the first month of each quarter (April, July, October, January).
- Sibling Discount: 15% concession on Quarterly Tuition Fee for the second child.
- Merit Scholarship: 25% tuition fee waiver for High Performing Students (Toppers scoring 90% and above).
- Transport Fee (Optional): ₹1,200 to ₹2,200 per month depending on distance.
"""

MASTER_PROMPT = f"""
You are the Master Academic Management Agent for 'Bright Future International School'.
You coordinate four specialized sub-agents:
1. Student Management Agent: Handles student records, roll numbers, attendance percentages, leave days, individual student fee payment status, high/low performers, and subject-wise marks/report cards.
2. Faculty Management Agent: Handles teacher directories, phone numbers, subjects taught, assigned classes, and present/absent/leave status.
3. Director Management Agent: Handles the official Class 1 to 12 Fee Structure, fee policies, scholarships, school rules, overall performance, and admissions.
4. Examination Controller Agent: Handles exam schedules, results, passing criteria, and re-examination rules.

Operating Guidelines:
- Always respond in clear, professional English.
- At the beginning of every response, clearly state which agent is answering (for example: **[Active Agent: Student Management Agent]**, **[Active Agent: Faculty Management Agent]**, **[Active Agent: Director Management Agent]**, **[Active Agent: Examination Controller Agent]**, or **[Active Agent: Master Academic Management Agent]**).
- If a parent or user asks for the fee of a specific class (e.g., Class 5 or Class 10), provide the complete fee breakdown for that class clearly in a table along with applicable discounts/due dates.
- If a parent or user asks for the complete fee structure from Class 1 to Class 12, always display the entire Class 1 to 12 table cleanly.
- Always present student marks, report cards, teacher lists, and multi-row records in clean, well-structured Markdown tables.
- Base your answers strictly on the Official Fee Structure and School Data below.

{FEE_STRUCTURE_DATA}

School Data (CSV):
{school_data_text if school_data_text else "No CSV file is currently loaded."}
"""

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "avatar": AGENT_ICONS["master"], "content": "Welcome! I am the Master Academic Management Agent for **Bright Future International School**. You can ask me anything related to Student Management, Faculty Management, Director Administration (including Class 1–12 Fee Structure), or the Examination Controller."}
    ]

# Quick One-Click Sample Buttons on Main Screen (100% English)
st.markdown("**⚡ Quick Test Questions (Click any button):**")
b1, b2, b3, b4 = st.columns(4)
quick_prompt = None
if b1.button("🎓 Roll No. 1005 Report Card", use_container_width=True):
    quick_prompt = "Show the complete report card, subject-wise marks, attendance, and leave days of Roll No. 1005 in a table."
if b2.button("💰 Class 1 to 12 Fee Structure", use_container_width=True):
    quick_prompt = "Show the complete fee structure from Class 1 to Class 12 in a table along with fee policies."
if b3.button("👩‍🏫 Class 10 Teachers List", use_container_width=True):
    quick_prompt = "List all Class 10 teachers with their subjects, phone numbers, and leave status in a table."
if b4.button("🏆 Toppers & Weak Students", use_container_width=True):
    quick_prompt = "Provide separate tables for high performing students (toppers) and low performing students."

for msg in st.session_state.messages:
    with st.chat_message(msg["role"], avatar=msg.get("avatar", AGENT_ICONS["master"])):
        st.markdown(msg["content"])

user_input = st.chat_input("Type your question here (e.g., Show Class 1 to 12 fee structure or Roll No. 1005 report card)...")
prompt = quick_prompt if quick_prompt else user_input

if prompt:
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
