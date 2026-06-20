from langchain_huggingface import HuggingFaceEmbeddings


def get_embedding_model():
    """
    Multilingual embedding model — বাংলা ও ইংরেজি দুটোই বোঝে।
    Students দুই ভাষায় প্রশ্ন করতে পারে।
    """
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    )
    return embeddings