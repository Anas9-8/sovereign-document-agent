"""Asks 20 questions about the sample instructions and checks answer, version and section. Needs Ollama.

Usage: python -m scripts.evaluate [answers.json] [first] [last]
Every answer is saved at once. With a range, a long run can be split into parts.
"""
import json
import re
import sys
import time

from src.generator import generate_answer
from src.ingestor import ingest_folder
from src.pipeline import NOTHING, judge
from src.retriever import search

# question, (document, version, section number), text the answer must contain. None: it must say it is not there
QUESTIONS = [
    ("Ein Röhrchen ist in der Zentrifuge gebrochen. Wie lange muss ich warten, bevor ich öffne?", ("SOP-012", 2, "4"), r"\b30\b|dreißig"),
    ("Wie groß darf der Gewichtsunterschied der Röhrchen in der Zentrifuge sein?", ("SOP-012", 2, "2"), r"0,1"),
    ("Wie oft wird der Rotor der Zentrifuge gereinigt?", ("SOP-012", 2, "5"), r"Woche|wöchentlich"),
    ("Wem melde ich ein gebrochenes Röhrchen in der Zentrifuge?", ("SOP-012", 2, "4"), r"Laborleitung"),
    ("Wie oft wird eine Pipette kalibriert?", ("SOP-021", 3, "4"), r"12 Monat|zwölf Monat|jährlich"),
    ("Wie prüfe ich, ob eine Pipette dicht ist?", ("SOP-021", 3, "3"), r"20 Sekunden|zwanzig Sekunden"),
    ("Was mache ich mit einer defekten Pipette?", ("SOP-021", 3, "5"), r"rot"),
    ("Welche Temperatur muss der Kühlschrank haben?", ("SOP-007", 2, "2"), r"2.{0,12}8"),
    ("Der Kühlschrank ist zu warm. Was mache ich zuerst?", ("SOP-007", 2, "3"), r"30 Minuten"),
    ("Wie lange werden die Temperaturlisten aufbewahrt?", ("SOP-007", 2, "4"), r"5 Jahre|fünf Jahre"),
    ("Blut ist ausgelaufen. In welchen Behälter kommen die Tücher?", ("SOP-015", 1, "4"), r"gelb"),
    ("Where do I find the exposure time of the disinfectant?", ("SOP-015", 1, "3"), r"bottle|Flasche"),
    ("Wie oft wird der Autoklav geprüft?", None, None),
    ("Wie viele Urlaubstage haben Mitarbeiter?", None, None),
    # Written after the search and the prompt were finished. Nothing was changed after seeing these answers.
    ("Um wie viel Uhr wird die Temperatur im Kühlschrank abgelesen?", ("SOP-007", 2, "2"), r"8 Uhr"),
    ("Wo steht, wann eine Pipette das nächste Mal kalibriert wird?", ("SOP-021", 3, "4"), r"Aufkleber"),
    ("Was ziehe ich an, bevor ich Blut aufwische?", ("SOP-015", 1, "2"), r"Handschuhe"),
    ("How large may the weight difference between two centrifuge tubes be?", ("SOP-012", 2, "2"), r"0[.,]1"),
    ("Wen rufe ich an, wenn der Kühlschrank zu warm bleibt?", ("SOP-007", 2, "3"), r"Laborleitung"),
    ("Wie entsorge ich alte Batterien?", None, None),
]
FRESH_FROM = 14  # the first 14 questions were used while improving the program


def check(result, place, expected):
    """(answer right, place right)"""
    if place is None:
        return result["status"] == NOTHING, True
    right = re.search(expected, result["answer"], re.S | re.I) is not None
    if result["evidence"] is None:
        return right, False
    e = result["excerpts"][result["evidence"]]
    return right, (e["doc_id"], e["version"], (e["section"] or "").split(" ")[0]) == place


def main():
    ingest_folder()
    rows = []
    first, last = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (1, len(QUESTIONS))
    chosen = QUESTIONS[first - 1:last]
    # first search for all questions, then answer all: a small computer cannot hold both models at once
    found = []
    for question, _, _ in chosen:
        start = time.time()
        found.append((*search(question, top_k=3), int((time.time() - start) * 1000)))
    for (question, place, expected), (passages, held_back, search_ms) in zip(chosen, found):
        answer = generate_answer(question, passages)
        result = judge(answer["answer"], passages, held_back)
        right, place_right = check(result, place, expected)
        rows.append({"question": question, "fresh": len(rows) + first > FRESH_FROM, "right": right, "place_right": place_right, "latency_ms": search_ms + answer["latency_ms"], **result})
        print("ok   " if right else "WRONG", "place ok" if place_right else "PLACE WRONG", question, "->", result["answer"].replace("\n", " ")[:150], result["unsupported_numbers"] or "")
        if len(sys.argv) > 1:
            with open(sys.argv[1], "w", encoding="utf-8") as f:
                json.dump(rows, f, ensure_ascii=False, indent=1)
    print(f"{sum(r['right'] for r in rows)} of {len(rows)} answers right, {sum(r['place_right'] for r in rows)} of {len(rows)} places right")


if __name__ == "__main__":
    main()
