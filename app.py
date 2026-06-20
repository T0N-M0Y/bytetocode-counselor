import streamlit as st
import base64
import os
from datetime import datetime

from src.knowledge_base import load_knowledge_base
from src.embeddings import get_embedding_model
from src.vectorstore import create_vectorstore
from src.counselor import counsel

# ============================================
# PAGE CONFIG
# ============================================
st.set_page_config(
    page_title="Byte to Code — Student Counselor",
    page_icon="💬",
    layout="centered",
)

# ============================================
# LOGO — load as base64 (falls back to emoji)
# ============================================
def get_logo_html():
    logo_path = "assets/logo.png"
    if os.path.exists(logo_path):
        with open(logo_path, "rb") as f:
            data = base64.b64encode(f.read()).decode()
        return f'<img src="data:image/png;base64,{data}" style="width:42px;height:42px;border-radius:50%;object-fit:cover;" />'
    # Fallback emoji avatar
    return '<div class="avatar-fallback">💬</div>'

# ============================================
# WHATSAPP-STYLE CSS
# ============================================
st.markdown("""
<style>
.stApp { background-color: #ECE5DD; }
#MainMenu, footer, header {visibility: hidden;}

.chat-header {
    background-color: #075E54;
    color: white;
    padding: 12px 18px;
    border-radius: 10px 10px 0 0;
    display: flex;
    align-items: center;
    gap: 12px;
}
.chat-header .avatar-fallback {
    width: 42px; height: 42px;
    background-color: #25D366;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 20px;
}
.chat-header .info h4 { margin: 0; font-size: 16px; color: white; }
.chat-header .info p  { margin: 0; font-size: 12px; color: #B9D9D2; }

.msg-row { display: flex; margin: 8px 0; }
.msg-row.user { justify-content: flex-end; }
.msg-row.bot  { justify-content: flex-start; }

.bubble {
    max-width: 78%;
    padding: 7px 10px 4px 10px;
    border-radius: 8px;
    font-size: 15px;
    line-height: 1.4;
    box-shadow: 0 1px 1px rgba(0,0,0,0.12);
    word-wrap: break-word;
}
.bubble.user { background-color: #DCF8C6; color: #303030; border-top-right-radius: 0; }
.bubble.bot  { background-color: #FFFFFF; color: #303030; border-top-left-radius: 0; }

.timestamp {
    font-size: 10px;
    color: #999;
    text-align: right;
    margin-top: 2px;
}

.escalate-badge {
    display: inline-block;
    background-color: #FFF3CD;
    color: #856404;
    font-size: 11px;
    padding: 2px 8px;
    border-radius: 10px;
    margin-top: 4px;
    border: 1px solid #FFEEBA;
}
</style>
""", unsafe_allow_html=True)

# ============================================
# CACHED SETUP
# ============================================
@st.cache_resource
def setup_counselor():
    docs = load_knowledge_base()
    embedding_model = get_embedding_model()
    vectorstore = create_vectorstore(docs, embedding_model)
    return vectorstore

vectorstore = setup_counselor()

# ============================================
# SESSION STATE
# ============================================
def now_time():
    return datetime.now().strftime("%I:%M %p")

if "messages" not in st.session_state:
    st.session_state.messages = []
    st.session_state.messages.append({
        "role": "bot",
        "content": "আসসালামু আলাইকুম! 😊 আমি Byte to Code-এর স্টুডেন্ট কাউন্সেলর জেরিন বলছি । কোর্স, ফি, ভর্তি — যেকোনো বিষয়ে জিজ্ঞেস করতে পারেন!",
        "escalated": False,
        "time": now_time(),
    })

# ============================================
# HEADER
# ============================================
st.markdown(f"""
<div class="chat-header">
    {get_logo_html()}
    <div class="info">
        <h4>Byte to Code</h4>
        <p>● Student Counselor — online</p>
    </div>
</div>
""", unsafe_allow_html=True)

# ============================================
# CHAT DISPLAY
# ============================================
chat_html = '<div style="background-color:#ECE5DD; padding:12px; min-height:320px;">'
for msg in st.session_state.messages:
    role = msg["role"]
    content = msg["content"].replace("\n", "<br>")
    ts = msg.get("time", "")
    badge = ""
    if msg.get("escalated"):
        badge = '<br><span class="escalate-badge">📞 Forwarded to human team</span>'
    chat_html += (
        f'<div class="msg-row {role}">'
        f'<div class="bubble {role}">{content}{badge}'
        f'<div class="timestamp">{ts}</div>'
        f'</div></div>'
    )
chat_html += '</div>'
st.markdown(chat_html, unsafe_allow_html=True)

# ============================================
# CHAT INPUT
# ============================================
if prompt := st.chat_input("একটা মেসেজ লিখুন..."):
    st.session_state.messages.append({
        "role": "user", "content": prompt, "escalated": False, "time": now_time()
    })

    history = []
    msgs = st.session_state.messages
    for i in range(len(msgs)):
        if msgs[i]["role"] == "user" and i + 1 < len(msgs) and msgs[i+1]["role"] == "bot":
            history.append({"question": msgs[i]["content"], "answer": msgs[i+1]["content"]})

    with st.spinner("টাইপ করছেন..."):
        answer, sources, needs_human = counsel(vectorstore, prompt, history)

    st.session_state.messages.append({
        "role": "bot", "content": answer, "escalated": needs_human, "time": now_time()
    })

    st.rerun()