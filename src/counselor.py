import time
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv
import os

from src.prompts import COUNSELOR_SYSTEM_PROMPT
from src.knowledge_base import load_course_info

load_dotenv()


def get_llm():
    """Groq LLM — 70B model, instruction-following অনেক ভালো।"""
    return ChatGroq(
        api_key=os.getenv("GROQ_API_KEY"),
        model="llama-3.3-70b-versatile",
        temperature=0.3,
    )


def format_docs(docs):
    """Retrieved FAQ গুলোকে text এ জোড়ে।"""
    return "\n\n".join(doc.page_content for doc in docs)


def counsel(vectorstore, question, chat_history, k=4):
    """
    পূর্ণ counselor pipeline:
    RAG (static) + courses.json (dynamic) + persona → উত্তর
    Rate limit / error হলে retry + graceful fallback সহ।
    """
    # ১. RAG — knowledge base থেকে relevant FAQ
    retrieved_docs = vectorstore.similarity_search(question, k=k)
    kb_context = format_docs(retrieved_docs)

    # ২. Dynamic — courses.json থেকে current price/offer
    course_info = load_course_info()

    # ৩. History
    history_text = ""
    for turn in chat_history[-4:]:
        history_text += f"Student: {turn['question']}\n"
        history_text += f"Counselor: {turn['answer']}\n"

    # ৪. Prompt তৈরি
    prompt = ChatPromptTemplate.from_messages([
        ("system", COUNSELOR_SYSTEM_PROMPT),
        ("human", """Knowledge Base (general info, FAQs):
{kb_context}

Current Course Info (latest price, offer, payment — use this for pricing):
{course_info}

Conversation so far:
{history}

Student's message: {question}

Your reply:""")
    ])

    chain = prompt | get_llm() | StrOutputParser()

    inputs = {
        "kb_context": kb_context,
        "course_info": course_info,
        "history": history_text if history_text else "(this is the first message)",
        "question": question,
    }

    # ৫. Generate — retry with backoff
    max_retries = 2
    answer = None
    for attempt in range(max_retries + 1):
        try:
            answer = chain.invoke(inputs)
            break  # সফল হলে loop থেকে বের হই
        except Exception as e:
            error_str = str(e).lower()
            is_rate_limit = (
                "rate" in error_str
                or "429" in error_str
                or "limit" in error_str
                or "quota" in error_str
            )
            if is_rate_limit and attempt < max_retries:
                # Rate limit — একটু wait করে আবার চেষ্টা
                time.sleep(3)
                continue
            else:
                # শেষ চেষ্টা ব্যর্থ বা অন্য error — graceful fallback
                answer = (
                    "এই মুহূর্তে আমাদের সিস্টেমে একটু ব্যস্ততা চলছে। 😊 "
                    "অনুগ্রহ করে কিছুক্ষণ পরে আবার চেষ্টা করুন, "
                    "অথবা সরাসরি আমাদের WhatsApp-এ (+8801560047724) Call করুন।"
                )
                # rate-limit fallback কে escalation হিসেবে গণ্য করি না
                return answer, retrieved_docs, False

    # ৬. Escalation check
    needs_human = False
    if "[ESCALATE]" in answer:
        needs_human = True
        answer = answer.replace("[ESCALATE]", "").strip()

    return answer, retrieved_docs, needs_human