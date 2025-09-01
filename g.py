import streamlit  as st
import cohere
import speech_recognition as sr
import PyPDF2
from gtts import gTTS
import os
import uuid
import base64
import time

cohere_api_key = "QxLSr7tQuMtyYA5M59A23L17pSfAs3FsxH9TtQEN"  
co_client = cohere.Client(cohere_api_key)

st.set_page_config(page_title="AI Interview Practice Bot",layout="centered")
st.title("🤖 AI Interview Practice Bot with Animations ✨")

category = st.selectbox("Choose Interview Type:", ["HR", "Technical", "Behavioral", "Custom"])

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

resume = st.file_uploader("📄 Upload your resume (PDF or TXT):", type=["pdf", "txt"])
resume_text = ""

if resume:
    if resume.name.endswith('.pdf'):
        reader = PyPDF2.PdfReader(resume)
        resume_text = "".join(page.extract_text() for page in reader.pages if page.extract_text())
    else:
        resume_text = resume.read().decode()

# ---- Generate Interview Question ----
if st.button("🧠 Ask Me a Question"):
    with st.spinner("🤔 Thinking of a great question..."):
        time.sleep(2)  # animation delay

        if resume_text:
            prompt = (
                f"You are an expert interviewer. Based on the resume below, ask a {category} interview question. "
                f"Only output the question.\n\nResume:\n{resume_text}"
            )
        else:
            prompt = (
                f"You are an expert interviewer. Ask a {category} interview question suitable for a fresher. "
                f"Only output the question."
            )

        response = co_client.chat(model="command-r", message=prompt, temperature=0.7)
        question = response.reply.strip()
        st.session_state.chat_history.append({"role": "assistant", "content": question})

        # Typing animation
        placeholder = st.empty()
        typed_text = ""
        for char in question:
            typed_text += char
            placeholder.markdown(f"**AI:** {typed_text}▌")
            time.sleep(0.03)
        placeholder.markdown(f"**AI:** {question}")

        # ---- Text-to-Speech (AI Speaks Question) ----
        tts = gTTS(text=question, lang='en')
        file_name = f"question_{uuid.uuid4().hex}.mp3"
        tts.save(file_name)

        with open(file_name, "rb") as audio_file:
            audio_bytes = audio_file.read()
            b64 = base64.b64encode(audio_bytes).decode()
            st.markdown(
                f'<audio controls><source src="data:audio/mp3;base64,{b64}" type="audio/mp3"></audio>',
                unsafe_allow_html=True
            )

        os.remove(file_name)

# ---- Display Chat History ----
for msg in st.session_state.chat_history:
    if msg["role"] == "assistant":
        st.markdown(f"**AI:** {msg['content']}")
    elif msg["role"] == "user":
        st.markdown(f"**You:** {msg['content']}")

# ---- Answer Input Area ----
st.markdown("### 🎙 Speak or type your answer:")
user_answer = st.text_area("🗣 Your Answer:", height=150)

# ---- Get AI Feedback ----
if st.button("💬 Get Feedback") and user_answer.strip():
    st.session_state.chat_history.append({"role": "user", "content": user_answer})

    score_prompt = (
        f"Evaluate the following interview answer and score it out of 10 with a short explanation:\n\n'{user_answer}'"
    )

    # Progress animation
    progress = st.progress(0)
    for percent in range(100):
        time.sleep(0.01)
        progress.progress(percent + 1)

    score_response = co_client.chat(model="command-r", message=score_prompt, temperature=0.7)
    score_result = score_response.reply.strip()

    st.markdown("### 🏅 Score & Rationale:")
    st.success(score_result)

    # 🎉 Celebration
    st.balloons()
