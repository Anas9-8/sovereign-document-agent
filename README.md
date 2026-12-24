# Sovereign Document Agent

Ask questions about invoices, contracts and policies. A small language model **on your own computer** answers and shows the passages it used, so you can check it. No cloud service, no API key.

[![Documents, a search drawer and a screen with an answer in 3D](docs/bild.jpg)](https://anas9-8.github.io/dokumente/)

**[Try it in your browser](https://anas9-8.github.io/dokumente/)** (German and English, nothing to install)

![Flow from input to output](docs/ablauf.svg)

## The problem

Many documents may not be uploaded to a cloud AI. Searching them by hand takes time. This project keeps files, search and language model on one computer.

## Run it on your computer

You need Python 3.11 or newer and [Ollama](https://ollama.com) (about 3 GB for both models, 8 GB of memory).

```bash
git clone https://github.com/Anas9-8/sovereign-document-agent.git
cd sovereign-document-agent
make run        # installs, loads the models, reads the sample documents, opens the page
```

Without `make` (Windows):

```powershell
python -m venv venv
venv\Scripts\pip install -r requirements.txt
ollama pull qwen2.5:3b
ollama pull paraphrase-multilingual
venv\Scripts\python -m scripts.ingest_cli
venv\Scripts\python -m uvicorn api.main:app
```

Then open http://localhost:8000. Tests: `make test`, they need no Ollama.

## How good are the answers?

`make evaluate` asks 14 questions about the four sample documents. Two of them have no answer in the documents, there the model has to say so. Recorded on 2026-12-24 with `qwen2.5:3b`: **14 of 14 right.**

| Question | Answer | Result |
|---|---|---|
| Wie hoch ist der Gesamtbetrag der Rechnung RE-2024-001? | Der Gesamtbetrag der Rechnung RE-2024-001 beträgt 2.971,43 EUR. | right |
| Wann wurde die Rechnung ausgestellt? | Die Rechnung wurde am 15.03.2024 ausgestellt. | right |
| Wie lange ist das Zahlungsziel der Rechnung? | Die Zahlungsfrist für die Rechnung beträgt innerhalb von 14 Tagen ohne Abzug. | right |
| Wie viel kostet eine Stunde IT-Beratung? | Eine Stunde IT-Beratung kostet 120,00 EUR. | right |
| Welche Kündigungsfrist hat der Dienstleistungsvertrag? | Kündigungsfrist: 3 Monate zum Quartalsende. | right |
| Wie hoch ist die monatliche Pauschale im Vertrag? | Die monatliche Pauschale im Vertrag beträgt 4.500,00 EUR (netto). | right |
| Welche Reaktionszeit wird bei Störungen garantiert? | Incident Response mit garantierter Reaktionszeit von 4 Stunden | right |
| Welche Schutzart hat der IndustrieController X200? | Der IndustrieController X200 hat die Schutzart IP65. | right |
| Bei welcher Betriebstemperatur arbeitet der X200? | Der IndustrieController X200 arbeitet bei einer Betriebstemperatur von -20 bis +60 Grad Celsius. | right |
| Wie schwer ist der X200? | Der IndustrieController X200 hat ein Gewicht von 1,2 kg. | right |
| How long must a password be? | All employees must use passwords of at least 12 characters containing uppercase letters, lowercase letters, numbers, and special characters. | right |
| Within how many hours must a security incident be reported? | A suspected security incident must be reported within 2 hours. | right |
| Wie viele Urlaubstage haben Mitarbeiter? | Dazu steht nichts in den Dokumenten. | right |
| Wer ist Bundeskanzler von Deutschland? | Dazu steht nichts in den Dokumenten. | right |

## What is inside

| Part | Job |
|---|---|
| `src/ingestor.py` | reads files and cuts them into passages |
| `src/retriever.py` | finds the passages that fit the question (ChromaDB) |
| `src/generator.py` | asks the language model |
| `api/` | web service |
| `static/` | the page |
| `scripts/evaluate.py` | the measurement above |

## Limitations

- Measured on four short, invented documents only. Real files can give worse results.
- It cannot read scanned pages without text.
- No login and no permissions per person. The service only listens on the own computer.
- Without a graphics card an answer can take more than a minute.
- Local processing helps with data protection, but does not make a system GDPR-compliant by itself.

This project was built with the help of AI tools. Simple explanation in German: [ERKLAERUNG.md](ERKLAERUNG.md).
