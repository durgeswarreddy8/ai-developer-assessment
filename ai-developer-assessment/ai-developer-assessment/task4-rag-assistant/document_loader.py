from pathlib import Path
from langchain_core.documents import Document


def load_documents(folder="documents"):
    docs = []
    for path in sorted(Path(folder).glob("*.txt")):
        text = path.read_text(encoding="utf-8").strip()
        if text:
            docs.append(Document(page_content=text, metadata={
                "source": path.name, "path": str(path), "type": "txt"}))
    if not docs:
        raise FileNotFoundError(f"No .txt documents found in {folder}/")
    return docs
