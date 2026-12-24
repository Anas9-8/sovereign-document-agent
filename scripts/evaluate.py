"""Asks 14 questions about the sample documents and checks the answers. Needs Ollama.

Usage: python -m scripts.evaluate [answers.json] [first] [last]
Every answer is saved at once. With a range, a long run can be split into parts.
"""
import json
import re
import sys
import time

from src.generator import generate_answer
from src.ingestor import ingest_folder
from src.retriever import get_relevant_chunks

# question, file that holds the answer, text the answer must contain (None: must say it is not there)
QUESTIONS = [
    ("Wie hoch ist der Gesamtbetrag der Rechnung RE-2024-001?", "rechnung_2024_001.pdf", "2.971,43"),
    ("Wann wurde die Rechnung ausgestellt?", "rechnung_2024_001.pdf", "15.03.2024"),
    ("Wie lange ist das Zahlungsziel der Rechnung?", "rechnung_2024_001.pdf", "14"),
    ("Wie viel kostet eine Stunde IT-Beratung?", "rechnung_2024_001.pdf", "120"),
    ("Welche Kündigungsfrist hat der Dienstleistungsvertrag?", "vertrag_dienstleistung_2024.pdf", "3 Monat|drei Monat"),
    ("Wie hoch ist die monatliche Pauschale im Vertrag?", "vertrag_dienstleistung_2024.pdf", "4.500"),
    ("Welche Reaktionszeit wird bei Störungen garantiert?", "vertrag_dienstleistung_2024.pdf", "4 Stunden|vier Stunden"),
    ("Welche Schutzart hat der IndustrieController X200?", "datenblatt_produkt_x200.pdf", "IP65"),
    ("Bei welcher Betriebstemperatur arbeitet der X200?", "datenblatt_produkt_x200.pdf", "-20.*60"),
    ("Wie schwer ist der X200?", "datenblatt_produkt_x200.pdf", "1,2 kg"),
    ("How long must a password be?", "acme_it_security_policy.pdf", "12"),
    ("Within how many hours must a security incident be reported?", "acme_it_security_policy.pdf", "2 hours|two hours"),
    ("Wie viele Urlaubstage haben Mitarbeiter?", None, None),
    ("Wer ist Bundeskanzler von Deutschland?", None, None),
]


def main():
    ingest_folder()
    rows = []
    first, last = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (1, len(QUESTIONS))
    chosen = QUESTIONS[first - 1:last]
    # First search for all questions, then answer all: a small computer cannot hold both models at once
    found_chunks = []
    for question, _, _ in chosen:
        start = time.time()
        found_chunks.append((get_relevant_chunks(question, top_k=3), int((time.time() - start) * 1000)))
    for (question, file, expected), (chunks, search_ms) in zip(chosen, found_chunks):
        answer = generate_answer(question, chunks)
        result = {
            "answer": answer["answer"],
            "sources": list(dict.fromkeys(c["source"] for c in chunks)),
            "excerpts": chunks,
            "latency_ms": search_ms + answer["latency_ms"],
        }
        refused = "steht nichts in den Dokumenten" in result["answer"]
        right = refused if expected is None else re.search(expected, result["answer"], re.S) is not None
        found = file is None or file in result["sources"]
        rows.append({"question": question, "right": right, "file_found": found, **result})
        print("ok   " if right else "WRONG", "file ok  " if found else "NO FILE  ", question, "->", result["answer"].replace("\n", " ")[:140])
        if len(sys.argv) > 1:
            with open(sys.argv[1], "w", encoding="utf-8") as f:
                json.dump(rows, f, ensure_ascii=False, indent=1)
    print(f"{sum(r['right'] for r in rows)} of {len(rows)} answers right, {sum(r['file_found'] for r in rows)} of {len(rows)} times the right file was found")


if __name__ == "__main__":
    main()
