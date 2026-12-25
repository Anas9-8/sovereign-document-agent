# Document Agent: einfach erklärt

## Was macht das Projekt?

In jedem Labor gibt es Arbeitsanweisungen. Man stellt eine Frage in eigenen Worten, und ein kleines Sprachmodell auf dem eigenen Rechner antwortet. Dazu zeigt es die genaue Stelle. Alte Anweisungen benutzt es nie.

## Schritt für Schritt

1. Das Programm liest die Anweisungen und teilt sie in Abschnitte. Zu jedem Abschnitt merkt es sich Dokument, Version, Seite und Kapitel.
2. Zu einer Frage sucht es die drei Abschnitte, die am besten passen.
3. Abschnitte aus alten Versionen legt es zurück und sagt das auch.
4. Das Sprachmodell bekommt nur die gültigen Abschnitte und schreibt eine kurze Antwort.
5. Das Programm vergleicht jede Zahl in der Antwort mit den Abschnitten. Eine erfundene Zahl gibt eine Warnung.
6. Steht nichts dazu in den Anweisungen, sagt es das.

## Warum diese Werkzeuge?

- **Ollama:** Damit laufen Sprachmodelle auf dem eigenen Rechner.
- **ChromaDB:** Eine Datenbank, die nach Ähnlichkeit sucht.
- **Feste Regeln für Version und Zahlen:** Hier darf nichts geraten werden, darum macht es nicht die KI.
- **FastAPI:** Es verbindet die Web-Seite mit dem Programm.
- **BPMN:** Der Plan zeigt, was das Modell macht und was feste Regeln machen.

## 10 Fragen im Vorstellungsgespräch

**1. Was ist RAG?**

Retrieval Augmented Generation. Erst sucht das Programm passende Textstellen, dann schreibt das Modell daraus eine Antwort.

**2. Warum sind alte Versionen ein Problem?**

In meinem Beispiel steht in der alten Anweisung 10 Minuten warten, in der neuen 30. Eine KI ohne diese Prüfung könnte die alte Zahl nennen.

**3. Woher weiß das Programm, welche Version gilt?**

In jeder Anweisung stehen Nummer, Version und „Gültig ab“. Die höchste Version, die schon gilt, zählt.

**4. Kann das Modell etwas erfinden?**

Ja. Darum prüft das Programm jede Zahl und zeigt immer die Stelle. Ganz sicher ist das nicht, der Mensch liest nach.

**5. Wie oft stimmt die Antwort?**

In der Messung waren 18 von 20 Antworten richtig. Das waren nur fünf kurze, erfundene Anweisungen. Sechs Fragen hat das Programm vorher nie gesehen, davon waren 6 richtig.

**6. Warum lokal und nicht in der Cloud?**

Die Dokumente verlassen den Rechner nicht. Das ist bei vertraulichen Texten wichtig.

**7. Ist es damit DSGVO-konform?**

Nicht automatisch. Es fehlen zum Beispiel Zugriffsrechte und Löschregeln.

**8. Warum ist es langsam?**

Es läuft ohne Grafikkarte. Das kostet Zeit, aber kein Geld.

**9. Was würden Sie für den echten Einsatz ändern?**

Anmeldung, eine Verbindung zur Dokumentenlenkung des Labors und ein Test mit echten Anweisungen.

**10. Welchen Teil hat KI geschrieben?**

Ein großer Teil des Codes entstand mit KI-Werkzeugen. Ich habe die Aufgabe festgelegt, und Tests prüfen das Ergebnis. Die Teile und ihre Grenzen kann ich erklären.

## Vorführung in 2 Minuten

1. Die Seite öffnen und den Rundgang starten. Den roten und den grünen Ordner zeigen: gleicher Name, andere Zahl.
2. „Röhrchen gebrochen“ wählen: Antwort 30 Minuten, Beleg gelb markiert.
3. „Steht nicht drin“ wählen: Das Programm sagt, dass es nichts findet.
4. Unten die 30 in eine 45 ändern. Sofort kommt die Warnung.
5. Die Tabelle mit allen 20 Fragen zeigen, auch die Fehler.
