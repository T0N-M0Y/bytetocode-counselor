from src.knowledge_base import load_knowledge_base
from src.embeddings import get_embedding_model
from src.vectorstore import create_vectorstore

# ১. KB load
docs = load_knowledge_base()

# ২. Embedding model
embedding_model = get_embedding_model()

# ৩. Store
vectorstore = create_vectorstore(docs, embedding_model)

# ৪. Test
queries = [
    "Can a beginner join?",
    "ক্লাস মিস করলে কী হবে?",  
    "Who is the teacher?",
]

for q in queries:
    print(f"\n{'='*50}")
    print(f"প্রশ্ন: {q}")
    results = vectorstore.similarity_search(q, k=4)
    for i, doc in enumerate(results, 1):
        print(f"\n[{i}] ({doc.metadata['category']})")
        print(doc.page_content[:150])