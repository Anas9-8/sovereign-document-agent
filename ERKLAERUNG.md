# Sovereign Document Agent: einfach erklärt

## Was macht das Projekt?

Man stellt eine Frage zu eigenen Dokumenten. Ein kleines Sprachmodell auf dem eigenen Rechner antwortet. Unter der Antwort stehen die Textstellen. So kann man sie prüfen.

## Schritt für Schritt

1. Das Programm liest PDF-, Word-, Text- und CSV-Dateien.
2. Es teilt den Text in kurze Abschnitte.
3. Ein Suchmodell macht aus jedem Abschnitt eine Liste von Zahlen. Ähnlicher Inhalt hat ähnliche Zahlen.
4. Zu einer Frage sucht das Programm die drei Abschnitte, die am besten passen.
5. Das Sprachmodell bekommt nur diese Abschnitte und schreibt die Antwort.
6. Steht nichts dazu in den Dokumenten, soll es das sagen.

## Warum diese Werkzeuge?

- **Ollama:** Damit laufen Sprachmodelle auf dem eigenen Rechner.
- **ChromaDB:** Eine Datenbank, die nach Ähnlichkeit sucht.
- **Ein eigenes Suchmodell:** Es wurde für viele Sprachen trainiert und passt zu deutschen Texten.
- **FastAPI:** Es verbindet die Web-Seite mit dem Programm.

## 10 Fragen im Vorstellungsgespräch

**1. Was ist RAG?**

Retrieval Augmented Generation. Erst sucht das Programm passende Textstellen, dann schreibt das Modell daraus eine Antwort.

**2. Warum lokal und nicht in der Cloud?**

Die Dokumente verlassen den Rechner nicht. Das ist bei vertraulichen Texten wichtig.

**3. Ist es damit DSGVO-konform?**

Nicht automatisch. Es fehlen zum Beispiel Zugriffsrechte und Löschregeln.

**4. Wie oft stimmt die Antwort?**

In der Messung waren 14 von 14 Antworten richtig. Das waren nur vier kurze Dokumente.

**5. Kann das Modell etwas erfinden?**

Ja, das ist möglich. Darum zeigt die Seite immer die Textstellen.

**6. Warum ist es langsam?**

Es läuft ohne Grafikkarte. Das kostet Zeit, aber kein Geld.

**7. Warum zwei Modelle?**

Eines sucht, eines schreibt. Jedes ist für seine Aufgabe besser geeignet.

**8. Was passiert mit gescannten Seiten?**

Ohne Text kann das Programm sie nicht lesen. Es sagt das auch.

**9. Wie schützen Sie den Rechner?**

Der Dienst ist nur auf dem eigenen Rechner erreichbar. Dateinamen und Größe werden geprüft.

**10. Welchen Teil hat KI geschrieben?**

Ein großer Teil des Codes entstand mit KI-Werkzeugen. Tests und die Messung prüfen das Ergebnis.

## Vorführung in 2 Minuten

1. Seite öffnen und das Problem nennen: vertrauliche Dokumente und Cloud-KI passen oft nicht zusammen.
2. Die Frage nach dem Rechnungsbetrag anklicken. Die passenden Karten kommen heraus, dann die Antwort.
3. Die Textstelle zeigen und die Zahl vergleichen.
4. Die Frage nach den Urlaubstagen zeigen: Dazu steht nichts in den Dokumenten.
5. Die Tabelle zeigen: Fehler sind nicht herausgenommen.
