<a href="https://anas9-8.github.io/dokumente/"><img src="docs/bild.jpg" width="100%" alt="An archive in the evening: old and new ring binder, laptop with an answer, page with a marked passage"></a>

<h1 align="center">Sovereign Document Agent</h1>

<p align="center">Ask your working instructions a question. A small language model <b>on your own computer</b> answers, shows the exact place and never uses an instruction that is no longer valid.</p>

<p align="center"><a href="https://anas9-8.github.io/dokumente/"><img src="docs/demo.svg" height="48" alt="Try it live in the browser"></a></p>

> [!IMPORTANT]
> **You can try parts of it in the browser, not only watch the 3D.**
> **[▶ Try it yourself](https://anas9-8.github.io/dokumente/#pruefen)** – change a number in an answer and the check notices it, or ask a question with a date. No sign-up.
> The web page uses recorded model answers and a simple keyword search. The local language model runs with the code here.

<p align="center"><code>Python</code> <code>Ollama</code> <code>ChromaDB</code> <code>FastAPI</code> <code>RAG</code> <code>pytest</code> <code>BPMN 2.0</code></p>

> [!TIP]
> **10 minutes or 30?** A tube breaks in the centrifuge. The old instruction says wait 10 minutes, the new one says 30, and both files are in the same folder. Ask the demo, then change a number in the answer and watch what happens.

<table><tr><td width="33%" valign="top"><b>The problem</b><br><br>Instructions exist in several versions. An AI assistant with access to the folder finds all of them and cannot tell which one is valid.</td><td width="33%" valign="top"><b>The agent</b><br><br>searches only what is valid today, lets a small local model write the answer, then compares every number with the original text.</td><td width="33%" valign="top"><b>The result</b><br><br>An answer with document, version, page and section, or the honest sentence that nothing is written about it.</td></tr></table>

## How it works

![BPMN plan of the project](docs/prozess.svg)

The model writes only one step. Which version is valid and whether a number is true is decided by fixed rules. The plan is a real BPMN 2.0 file: [docs/prozess.bpmn](docs/prozess.bpmn). It opens, for example, at [bpmn.io](https://demo.bpmn.io/).

## Risks and what the program does

| Risk | Answer |
|---|---|
| Old version | uses only the version that is valid today, and says which old one it held back |
| Invented number | compares every number in the answer with the passages and warns |
| Nobody can check it | shows document, version, page, section and the passage itself |
| Nothing written about it | says so instead of guessing |
| Confidential documents | search, model and files stay on one computer |

The problem is real: an assistant with access to a file server finds three versions and cannot tell which one counts ([OMR, 12/2026](https://omr.com/de/reviews/contenthub/ki-im-qualitaetsmanagement), in German).

## How good are the answers?

20 questions about five short documents (four instructions, one of them in two versions), three of them without an answer in the documents. Recorded on 2026-12-25 with `qwen2.5:3b`: **18 of 20 answers right, 18 with the right place.** A small test with invented texts, not a general value.

The first version got 11 of 14 right. One mistake came from the search and two from the language model, so the search was improved and several prompts were compared on these 14 questions. To see whether that is a real gain, six more questions were written before their first run, and nothing was changed afterwards: 6 of these 6 were right.

<details>
<summary><b>All 20 questions and answers, also the wrong ones</b></summary>

| Question | Answer | Place | Result |
|---|---|---|---|
| Ein Röhrchen ist in der Zentrifuge gebrochen. Wie lange muss ich warten, bevor ich öffne? | 30 Minuten warten, erst dann öffnen. | SOP-012, version 2, page 2, section 4 | right |
| Wie groß darf der Gewichtsunterschied der Röhrchen in der Zentrifuge sein? | Der Gewichtsunterschied der Röhrchen in der Zentrifuge darf höchstens 0,1 g betragen. | SOP-012, version 2, page 1, section 2 | right |
| Wie oft wird der Rotor der Zentrifuge gereinigt? | Der Rotor wird einmal pro Woche ausgebaut und gereinigt. | SOP-012, version 2, page 2, section 5 | right |
| Wem melde ich ein gebrochenes Röhrchen in der Zentrifuge? | Du meldest ein gebrochenes Röhrchen in der Zentrifuge noch am selben Tag der Laborleitung an. | SOP-012, version 2, page 2, section 4 | right |
| Wie oft wird eine Pipette kalibriert? | Jede Pipette wird alle 12 Monate kalibriert. | SOP-021, version 3, page 2, section 4 | right |
| Wie prüfe ich, ob eine Pipette dicht ist? | Dazu steht nichts in den Dokumenten. | none | **wrong** |
| Was mache ich mit einer defekten Pipette? | Mit rotem Aufkleber sperre die defekte Pipette in die Kiste für Reparaturen und legen Sie sie dort ab. | SOP-021, version 3, page 2, section 5 | right |
| Welche Temperatur muss der Kühlschrank haben? | Die Temperatur des Kühlschranks muss zwischen 2 und 8 °C liegen. | SOP-007, version 2, page 1, section 2 | right |
| Der Kühlschrank ist zu warm. Was mache ich zuerst? | Der Kühlschrank ist zu warm. Zuerst wird der Wert nach 30 Minuten noch einmal gemessen. Wenn er weiter außerhalb des normalen Bereichs liegt, den Inhalt in einen anderen Kühlschrank umlagern und die Laborleitung anrufen. | SOP-007, version 2, page 2, section 3 | right |
| Wie lange werden die Temperaturlisten aufbewahrt? | Die Temperaturlisten werden 5 Jahre aufbewahrt. | SOP-007, version 2, page 2, section 4 | right |
| Blut ist ausgelaufen. In welchen Behälter kommen die Tücher? | Tücher kommen in den gelben Behälter für infektiösen Abfall. | SOP-015, version 1, page 2, section 4 | right |
| Where do I find the exposure time of the disinfectant? | Dazu steht nichts in den Dokumenten. | none | **wrong** |
| Wie oft wird der Autoklav geprüft? | Dazu steht nichts in den Dokumenten. | none | right |
| Wie viele Urlaubstage haben Mitarbeiter? | Dazu steht nichts in den Dokumenten. | none | right |
| Um wie viel Uhr wird die Temperatur im Kühlschrank abgelesen? | Um 8 Uhr wird die Temperatur im Kühlschrank abgelesen. | SOP-007, version 2, page 1, section 2 | right |
| Wo steht, wann eine Pipette das nächste Mal kalibriert wird? | Das Datum der nächsten Kalibrierung steht auf dem Aufkleber am Griff. | SOP-021, version 3, page 2, section 4 | right |
| Was ziehe ich an, bevor ich Blut aufwische? | Andere warnen, Handschuhe, Kittel und Schutzbrille tragen. | SOP-015, version 1, page 1, section 2 | right |
| How large may the weight difference between two centrifuge tubes be? | Der Gewichtsunterschied zwischen den beiden Zentrifugentöpfen darf höchstens 0,1 g betragen. | SOP-012, version 2, page 1, section 2 | right |
| Wen rufe ich an, wenn der Kühlschrank zu warm bleibt? | Die Laborleitung anrufen. | SOP-007, version 2, page 2, section 3 | right |
| Wie entsorge ich alte Batterien? | Dazu steht nichts in den Dokumenten. | none | right |

</details>

## Files and folders

```text
src/ingestor.py       reads files, cuts them into passages with page and section
src/registry.py       knows which version is valid on which day
src/retriever.py      finds the passages, holds back old versions (ChromaDB)
src/generator.py      asks the language model (Ollama)
src/checker.py        compares the numbers, finds the passage behind the answer
api/, static/         web service and page
data/docs/            four invented instructions as PDF, one of them in two versions
scripts/evaluate.py   the measurement above
tests/                need no language model
```

## Run it

<details>
<summary><b>With make (Python 3.11 or newer and Ollama)</b></summary>

[Ollama](https://ollama.com) runs the language model. Both models need about 3 GB on the disk and 8 GB of memory.

```bash
git clone https://github.com/Anas9-8/sovereign-document-agent.git
cd sovereign-document-agent
make run        # installs, loads the models, reads the sample instructions, starts http://localhost:8000
```

</details>

<details>
<summary><b>Without make (Windows)</b></summary>

```powershell
python -m venv venv
venv\Scripts\pip install -r requirements.txt
ollama pull qwen2.5:3b
ollama pull paraphrase-multilingual
venv\Scripts\python -m scripts.ingest_cli
venv\Scripts\python -m uvicorn api.main:app
```

Then open http://localhost:8000.

</details>

<details>
<summary><b>Tests and measurement</b></summary>

```bash
make test       # needs no Ollama
make evaluate   # asks the 20 questions again
```

</details>

## Limits

- Measured on five short, invented documents only. Real files can give worse results.
- The version is read from a line such as "Dokument: SOP-012 Version: 2 Gültig ab: 01.10.2026". Files without it are always used.
- The small model sometimes says that nothing is written about a question although the search had found the passage. That is why the page then shows the most similar passages. It also sometimes answers an English question in German.
- The check finds invented numbers, not every wrong sentence. People still have to read the passage.
- It cannot read scanned pages without text.
- No login and no permissions per person. The service only listens on the own computer. Without a graphics card an answer can take minutes.
- Local processing helps with data protection, but does not make a system GDPR-compliant by itself.

Built with the help of AI tools. Simple explanation in German, with interview questions: [ERKLAERUNG.md](ERKLAERUNG.md).
