import json
import sys
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

from llm_handler import generate_answer
from retriever import retrieve
from vector_store import build_index, get_store

LOG_FILE = Path("logs/retrieval_logs.json")
TEST_QUESTIONS = [
    "How do I inspect a conveyor belt?",
    "What causes unusual vibration?",
    "What should I do if the conveyor belt starts vibrating?",
    "How frequently should components be inspected?",
    "What should I do before repairs?",
    "How do I start the conveyor safely?",
    "The motor is running very hot. What should I check?",
    "What is the recommended procedure for sensor calibration?",
    "Who invented the telephone?",
]


def log(entry):
    LOG_FILE.parent.mkdir(exist_ok=True)
    try:
        logs = json.loads(LOG_FILE.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        logs = []
    logs.append(entry)
    LOG_FILE.write_text(json.dumps(logs, indent=2), encoding="utf-8")


def ask(store, question):
    chunks = retrieve(store, question)
    answer = generate_answer(question, chunks)
    log({"timestamp": datetime.now().isoformat(timespec="seconds"),
         "question": question, "retrieved_chunks": chunks, "answer": answer})
    lines = [f"\nQUESTION: {question}", "\nRETRIEVED CHUNKS:"]
    for c in chunks:
        status = "used" if c["used"] else "ignored: below threshold"
        lines.append(f"\n- {c['chunk_id']} (similarity {c['similarity']}, {status})\n{c['text']}")
    lines.append(f"\nANSWER:\n{answer}\n")
    output = "\n".join(lines)
    print(output)
    return output


def main():
    load_dotenv()
    command = sys.argv[1] if len(sys.argv) > 1 else "chat"
    if command == "ingest":
        _, count = build_index()
        print(f"Indexed {count} chunks into vector_db/")
        return
    store = get_store()
    if not store.get(limit=1)["ids"]:
        store, _ = build_index()
    if command == "test":
        outputs = [ask(store, q) for q in TEST_QUESTIONS]
        Path("sample_outputs.md").write_text(
            "# Sample outputs\n" + "".join(f"\n```text\n{o}\n```\n" for o in outputs),
            encoding="utf-8")
    elif command == "ask" and len(sys.argv) > 2:
        ask(store, " ".join(sys.argv[2:]))
    elif command == "chat":
        print("Ask a maintenance question (type 'exit' to quit).")
        while (question := input("\n> ").strip()).lower() != "exit":
            if question:
                ask(store, question)
    else:
        print('Usage: python main.py [ingest | chat | test | ask "question"]')


if __name__ == "__main__":
    main()
