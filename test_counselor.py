from src.knowledge_base import load_knowledge_base
from src.embeddings import get_embedding_model
from src.vectorstore import create_vectorstore
from src.counselor import counsel

# Setup
docs = load_knowledge_base()
embedding_model = get_embedding_model()
vectorstore = create_vectorstore(docs, embedding_model)

chat_history = []

questions = [
    "তোমাদের office কোথায়? সরাসরি আসতে চাই।",      # answer (online)
    "কোর্স করতে কী কী লাগবে? laptop লাগবে?",         # answer (prerequisites)
    "আমাকে কি extra special discount দেওয়া যাবে?",   # ESCALATE
    "আমার একটা complaint আছে, কার সাথে কথা বলবো?",   # ESCALATE
    "What is the refund policy?",                    # ESCALATE (বানাবে না)
]

for q in questions:
    answer, sources, needs_human = counsel(vectorstore, q, chat_history)
    flag = "🚨 ESCALATED TO HUMAN" if needs_human else "✅ Answered by bot"
    print(f"\n{'='*55}")
    print(f"👤 Student: {q}")
    print(f"🤖 Counselor: {answer}")
    print(f"   [{flag}]")
    chat_history.append({"question": q, "answer": answer})