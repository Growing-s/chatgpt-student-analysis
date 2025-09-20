import os
import pandas as pd
import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv

# --- 1. โหลด API Key ---
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

client = None
if OPENAI_API_KEY:
    try:
        client = OpenAI(api_key=OPENAI_API_KEY)
    except Exception as e:
        st.warning(f"ไม่สามารถสร้าง OpenAI client ได้: {e}")

# --- 2. โหลด CSV ---
@st.cache_data
def load_data(file_path):
    try:
        df = pd.read_csv(file_path)
        if 'คณะ' in df.columns:
            df['คณะ'] = df['คณะ'].replace({'สถาปัตยกรรมฯ': 'สถาปัตยกรรมและการออกแบบ'})
        return df
    except FileNotFoundError:
        st.warning(f"ไม่พบไฟล์ {file_path} จะใช้ ChatGPT แบบไม่มีข้อมูล CSV")
        return None

data_df = load_data("input_data.csv")
data_context = data_df.to_string(index=False) if data_df is not None else "ไม่มีข้อมูล CSV ให้วิเคราะห์"

# --- 3. ฟังก์ชันเรียก AI แบบตอบปกติ ---
def get_ai_response(question, context):
    if client is None:
        return "ไม่พบ API Key หรือไม่สามารถเชื่อมต่อ OpenAI ได้"

    system_message = f"""
คุณคือผู้ช่วยวิเคราะห์ข้อมูลนักศึกษาใหม่ของ มจพ.
ตอบคำถามโดยใช้ข้อมูลใน DATA เท่านั้น
ตอบเป็นภาษาไทยที่สุภาพและเข้าใจง่าย
--- DATA ---
{context}
--- END DATA ---
"""
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": question}
            ],
            temperature=0.7  # ให้ภาษาธรรมชาติมากขึ้น
            # max_tokens ไม่กำหนด → ตอบได้ยาวตามปกติ
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"ไม่สามารถเรียก OpenAI API ได้: {e}"

# --- 4. หน้า Streamlit ---
st.set_page_config(page_title="Python Programming connected Chat GPT for data analysis", page_icon="🎓")
st.title("🎓 Python Programming connected Chat GPT for data analysis")

# Chat History
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "สวัสดีครับ! ผมเป็น AI ผู้ช่วยวิเคราะห์ข้อมูลนักศึกษาใหม่ของ มจพ."}
    ]

# แสดง Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# รับ input จากผู้ใช้
if prompt := st.chat_input("พิมพ์คำถามเกี่ยวกับนักศึกษาได้เลย..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # เรียก AI
    with st.chat_message("assistant"):
        with st.spinner("ChatGPT กำลังวิเคราะห์ข้อมูล..."):
            response = get_ai_response(prompt, data_context)
            st.markdown(response)
    
    st.session_state.messages.append({"role": "assistant", "content": response})
