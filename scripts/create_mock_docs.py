"""Writes the sample documents: four invented working instructions (SOP) of an invented laboratory, one of them in two versions.

SOP-012 exists in two versions on purpose. They differ in one number that matters for safety,
so the project can show what happens when somebody still has the old file.
"""
from pathlib import Path

from fpdf import FPDF

LAB = "Musterlabor (erfunden)"
# document, version, valid from, title, pages: [[(section, [lines])]]
SOPS = [
    ("SOP-012", 1, "01.02.2024", "Arbeiten mit der Zentrifuge", [
        [("1 Zweck", ["Diese Anweisung beschreibt, wie die Tischzentrifuge sicher benutzt wird."]),
         ("2 Beladen", ["Röhrchen immer paarweise und gleich schwer gegenüber einsetzen.",
                        "Der Gewichtsunterschied darf höchstens 0,5 g betragen."]),
         ("3 Start", ["Deckel schließen, Drehzahl und Zeit einstellen, bis zur Enddrehzahl daneben bleiben."])],
        [("4 Röhrchen gebrochen", ["Gerät ausschalten und den Deckel geschlossen lassen.",
                                   "10 Minuten warten, erst dann öffnen. Handschuhe und Schutzbrille tragen."]),
         ("5 Reinigung", ["Rotor einmal pro Monat ausbauen und reinigen."])],
    ]),
    ("SOP-012", 2, "01.10.2026", "Arbeiten mit der Zentrifuge", [
        [("1 Zweck", ["Diese Anweisung beschreibt, wie die Tischzentrifuge sicher benutzt wird.",
                      "Sie ersetzt Version 1."]),
         ("2 Beladen", ["Röhrchen immer paarweise und gleich schwer gegenüber einsetzen.",
                        "Der Gewichtsunterschied darf höchstens 0,1 g betragen."]),
         ("3 Start", ["Deckel schließen, Drehzahl und Zeit einstellen, bis zur Enddrehzahl daneben bleiben."])],
        [("4 Röhrchen gebrochen", ["Gerät ausschalten und den Deckel geschlossen lassen.",
                                   "30 Minuten warten, erst dann öffnen. Handschuhe und Schutzbrille tragen.",
                                   "Den Vorfall noch am selben Tag der Laborleitung melden."]),
         ("5 Reinigung", ["Rotor einmal pro Woche ausbauen und reinigen."])],
    ]),
    ("SOP-021", 3, "15.01.2026", "Pipetten prüfen und kalibrieren", [
        [("1 Zweck", ["Diese Anweisung gilt für alle Kolbenhubpipetten im Labor."]),
         ("2 Tägliche Kontrolle", ["Vor der ersten Benutzung auf Risse, Schmutz und festen Sitz der Spitze prüfen."]),
         ("3 Dichtheit", ["Größtes Volumen aufnehmen und 20 Sekunden senkrecht halten. Es darf kein Tropfen fallen."])],
        [("4 Kalibrierung", ["Jede Pipette wird alle 12 Monate kalibriert.",
                             "Das Datum der nächsten Kalibrierung steht auf dem Aufkleber am Griff."]),
         ("5 Defekte Pipetten", ["Mit rotem Aufkleber sperren und in die Kiste für Reparaturen legen."])],
    ]),
    ("SOP-007", 2, "01.03.2026", "Kühlschränke überwachen", [
        [("1 Zweck", ["Diese Anweisung gilt für Kühlschränke, in denen Reagenzien und Proben lagern."]),
         ("2 Temperatur", ["Die Temperatur muss zwischen 2 und 8 °C liegen.",
                           "Sie wird jeden Arbeitstag um 8 Uhr abgelesen und eingetragen."])],
        [("3 Abweichung", ["Liegt der Wert außerhalb, nach 30 Minuten noch einmal messen.",
                           "Ist er weiter falsch, den Inhalt in Kühlschrank B umlagern und die Laborleitung anrufen."]),
         ("4 Aufbewahrung der Listen", ["Die Temperaturlisten werden 5 Jahre aufbewahrt."])],
    ]),
    ("SOP-015", 1, "01.06.2025", "Verschüttete Blutproben", [
        [("1 Zweck", ["Diese Anweisung beschreibt, was nach dem Verschütten von Blut zu tun ist."]),
         ("2 Sofort", ["Andere warnen, Handschuhe, Kittel und Schutzbrille tragen.",
                       "Flüssigkeit mit Papiertüchern abdecken."])],
        [("3 Desinfektion", ["Desinfektionsmittel auf die Tücher geben.",
                             "Die Einwirkzeit steht auf der Flasche und muss eingehalten werden."]),
         ("4 Entsorgung", ["Tücher und Scherben kommen in den gelben Behälter für infektiösen Abfall."])],
    ]),
]


def write(doc_id, version, valid_from, title, pages, folder):
    pdf = FPDF()
    for number, sections in enumerate(pages, 1):
        pdf.add_page()
        pdf.set_font("Helvetica", size=9)
        pdf.cell(0, 6, f"Dokument: {doc_id}   Version: {version}   Gültig ab: {valid_from}   Seite {number} von {len(pages)}",
                 new_x="LMARGIN", new_y="NEXT")
        pdf.cell(0, 6, LAB, new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "B", 16)
        pdf.cell(0, 14, title, new_x="LMARGIN", new_y="NEXT")
        for heading, lines in sections:
            pdf.set_font("Helvetica", "B", 12)
            pdf.cell(0, 9, heading, new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("Helvetica", size=11)
            for line in lines:
                pdf.multi_cell(0, 6, line, new_x="LMARGIN", new_y="NEXT")
            pdf.ln(3)
    path = Path(folder) / f"{doc_id}_v{version}.pdf"
    pdf.output(str(path))
    return path


def main(folder="data/docs"):
    Path(folder).mkdir(parents=True, exist_ok=True)
    for sop in SOPS:
        print("Created:", write(*sop, folder).name)


if __name__ == "__main__":
    main()
