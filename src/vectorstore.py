import shutil
import os
from langchain_chroma import Chroma


def create_vectorstore(documents, embedding_model, persist_dir="chroma_db"):
    """
    Documents গুলোকে embed করে ChromaDB তে store করে।
    নতুন build এর আগে পুরনো store clear করে।
    """
    if os.path.exists(persist_dir):
        shutil.rmtree(persist_dir)
        print(f" Cleared old vectorstore")

    vectorstore = Chroma.from_documents(
        documents=documents,
        embedding=embedding_model,
        persist_directory=persist_dir,
    )
    print(f" Stored {len(documents)} documents in ChromaDB")
    return vectorstore


def load_existing_vectorstore(embedding_model, persist_dir="chroma_db"):
    """আগে তৈরি ChromaDB load করে।"""
    vectorstore = Chroma(
        persist_directory=persist_dir,
        embedding_function=embedding_model,
    )
    return vectorstore