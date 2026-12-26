from chromadb.utils.embedding_functions import ONNXMiniLM_L6_V2
from langchain_core.embeddings import Embeddings


class LocalEmbeddings(Embeddings):
    """all-MiniLM-L6-v2 running locally on ONNX Runtime."""

    def __init__(self):
        self.model = ONNXMiniLM_L6_V2()

    def embed_documents(self, texts):
        return [vector.tolist() for vector in self.model(texts)]

    def embed_query(self, text):
        return self.embed_documents([text])[0]


def get_embedding_model():
    return LocalEmbeddings()
