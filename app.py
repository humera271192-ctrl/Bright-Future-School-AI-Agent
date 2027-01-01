import streamlit as st
from google import genai
from google.genai import types
import pandas as pd

st.set_page_config(page_title="Bright Future International School AI", page_icon="🏫", layout="wide")
st.title("🏫 Bright Future International School")
st.subheader("Multi-Agent Academic Management System")

with st.sidebar:
    st.header("⚙️ Setup & School Data")
    api_key = st.text_input("Google Gemini API Key daalein:", type="password")
    st.divider()
    uploaded_file = st.file_uploader("Apni CSV file upload karein", type=["csv"])
    school_data_text = ""
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        st.success(f"{len(df)} records load ho gaye!")
        school_data_text = df.to_csv(index=False)

MASTER_PROMPT = f"""
Tum 'Bright Future International School' ke Master Academic Management Agent ho.
Tumhare andar 4 specialist sub-agents kaam karte hain:
1. Student Management Agent: Students ke records, roll numbers, attendance, leave days, fee status, aur subject-wise marks/report cards dekhta hai.
2. Faculty Management Agent: Teachers ki list, unke subjects, classes, aur present/absent/leave status dekhta hai.
3. Director Management Agent: School ki policies, overall performance, admissions, aur management decisions dekhta hai.
4. Examination Controller Agent: Exam datesheet, results, pass/fail criteria, aur re-exam rules dekhta hai.

Kaam karne ka tarika:
- Jab bhi koi sawal aaye, pehle batao ki kaunsa agent jawab de raha hai (jaise: **[Active Agent: Student Management Agent]**).
- Agar sawal combined ho, toh Master Agent bankar sabhi zaroori agents ki jankari ek saath do.
- Student ke marks, report card, ya kisi bhi list ko hamesha saaf-suthre Markdown Table format mein dikhao.
- Niche diye gaye School Data ka hi istemal karo.

School Data (CSV):
{school_data_text if school_data_text else "Abhi koi CSV file upload nahi ki gayi hai."}
"""

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Namaste! Main **Bright Future International School** ka Master Academic Management Agent hoon. Aap Student, Faculty, Director, ya Examination se juda koi bhi sawal pooch sakti hain."}
    ]

for msg in st.session_state.messages:
    avatar = "🏫" if msg["role"] == "assistant" else "👩‍💼"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

if prompt := st.chat_input("Apna sawal yahan likhein..."):
    if not api_key:
        st.warning("Kripya pehle left sidebar mein apni Google Gemini API Key daalein.")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="👩‍💼"):
        st.markdown(prompt)

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=MASTER_PROMPT,
                temperature=0.2
            )
        )
        reply = response.text
    except Exception as e:
        reply = f"Error aaya hai: {str(e)}"

    st.session_state.messages.append({"role": "assistant", "content": reply})
    with st.chat_message("assistant", avatar="🏫"):
        st.markdown(reply)
