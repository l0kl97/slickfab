# Recherche: Architektur-Vokabular (Stand 10.12.2026)

Woher die Begriffe in [docs/architecture.md](../architecture.md) kommen. Alle Texte in slickfab sind eigene Formulierungen; nichts ist wörtlich übernommen, deshalb gibt es keinen Eintrag in `NOTICE`.

## Quellen

| Quelle | Was wir daraus nehmen | Lizenz |
|---|---|---|
| John Ousterhout, „A Philosophy of Software Design“ (Buch) | Tiefe Module: viel Verhalten hinter einer kleinen Schnittstelle; flache Module als Kosten; Komplexität nach unten ziehen statt zu den Aufrufern. | Buch, nur die Idee, kein Text |
| [mattpocock/skills](https://github.com/mattpocock/skills), Skill `codebase-design` | Ein festes Vokabular (Modul, Schnittstelle mit Invarianten, Reihenfolge und Fehlerfällen, Tiefe, Seam, Adapter, Leverage, Locality), der Löschtest, „die Schnittstelle ist die Testfläche“, „ein Adapter ist ein hypothetischer Seam, erst zwei sind ein echter“. | MIT |
| mattpocock/skills, Skill `improve-codebase-architecture` | Vorlage für den Skill `architecture`: in bestehenden Repos Kandidaten zum Vertiefen suchen, bei oft geänderten Dateien anfangen, Ergebnis ist eine Entscheidung oder ein ADR, kein Diff. | MIT |
| Matt Pocock, Vorträge auf der AI Engineer Europe 2026 („Software Fundamentals Matter More Than Ever“, Workshop „AI Coding Workflow“) | Der Mensch besitzt die Schnittstelle, der Agent die Implementierung; Tests halten beides ehrlich. Wenige große Bausteine statt vieler verflochtener Module. | Vortrag, nur die Idee |

## Was slickfab daraus macht

- Das Vokabular steht einmal, in `docs/architecture.md`. Der kompakte Kern ist dort ein Block, den Schritte wörtlich einbetten, weil ein Schritt Dateien im Plugin-Ordner nicht verlässlich lesen kann (siehe Dossier `planungs-schritte`, Review PR #2).
- Die Spec bekommt einen Abschnitt „Architektur“ mit vier Fragen: Besitzer, Schnittstelle, neues Modul oder Seam (mit Löschtest), ADR.
- Ohne Modulkarte im Repo ist alles eine Empfehlung.
- Der Skill `architecture` lehnt sich an `improve-codebase-architecture` an: bei oft geänderten Pfaden anfangen, Bericht außerhalb des Repos, danach ein Grilling; eigene Texte, eigene Einstufung (stark, prüfenswert, spekulativ).

## Bewusst nicht übernommen

- Pococks Texte selbst: Wir formulieren neu und kürzer, passend zu den Schritten.
- Microservices oder ein bestimmtes Framework als Pflicht.
