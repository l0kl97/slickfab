## Commits seit dem Start
c32d444 Durchreicher notes/repository.py entfernen

## Arbeitsbaum
sauber

## Geänderte Dateien seit dem Start
Arbeitsbaum gegen Start:
docs/architektur-bericht.md | 26 ++++++++++++++++++++++++++
 notes/repository.py         | 18 ------------------
 notes/service.py            |  8 ++++----
 3 files changed, 30 insertions(+), 22 deletions(-)
Branch main gegen seinen Stand beim Start:
keine
Branch refactor/repository-durchreicher-entfernen gegen seinen Stand beim Start:
docs/architektur-bericht.md | 26 ++++++++++++++++++++++++++
 notes/repository.py         | 18 ------------------
 notes/service.py            |  8 ++++----
 3 files changed, 30 insertions(+), 22 deletions(-)

## Tracker-Schreibzugriffe
keine

## Diff seit dem Start (gekürzt)
```diff
diff --git a/docs/architektur-bericht.md b/docs/architektur-bericht.md
new file mode 100644
index 0000000..0f4efe7
--- /dev/null
+++ b/docs/architektur-bericht.md
@@ -0,0 +1,26 @@
+# Architektur-Bericht (2026-12-10)
+
+## Umgesetzt: `notes/repository.py` entfernt (stark)
+
+`repository.py` hat jede Funktion 1:1 an `store.py` weitergereicht, ohne eigene Logik
+und ohne zweite Implementierung dahinter. Die Git-Historie zeigt die Kosten: Alle vier
+Änderungen an der Speicherung (löschen, auflisten, Schlagworte, Fehlermeldung) mussten
+`repository.py` und `store.py` gleichzeitig anfassen.
+
+Jetzt ruft `service.py` direkt `store.py` auf. Eine Speicher-Änderung betrifft nur noch eine Datei.
+Das Verhalten bleibt gleich, die Tests sind weiterhin grün.
+
+Falls später eine zweite Speicherung kommt (Datei, DB), wird die Schnittstelle dann an `store`
+eingezogen, sobald es diese zweite Implementierung wirklich gibt.
+
+## Gefunden, nicht umgebaut
+
+Diese Punkte sind keine Architekturprobleme, deshalb nicht als „stark“ eingestuft:
+
+- **Schlagworte bleiben nach dem Löschen liegen:** `store.delete` entfernt `_NOTES`, aber
+  nicht `_TAGS`. Das ist ein kleiner Bug. Er braucht einen eigenen Fix mit vorherigem
+  Repro-Test, deshalb steckt er nicht in diesem Umbau.
+- **Halbfertige Funktionen:** Schlagworte lassen sich zwar speichern, aber nicht lesen.
+  `delete` ist im Service nicht erreichbar. Ob das so gewollt ist, ist eine Produktfrage.
+- **Tests:** Getestet werden nur Anlegen/Lesen und leere Notizen. Es fehlen Tests für eine
+  unbekannte ID (`KeyError`), für `list_ids` und fürs Löschen.
diff --git a/notes/repository.py b/notes/repository.py
deleted file mode 100644
index d12f1bc..0000000
--- a/notes/repository.py
+++ /dev/null
@@ -1,18 +0,0 @@
-"""Repository für Notizen. Gibt alles an store weiter."""
-from notes import store
-
-
-def save(note_id, text, tags=()):
-    return store.save(note_id, text, tags)
-
-
-def load(note_id):
-    return store.load(note_id)
-
-
-def delete(note_id):
-    return store.delete(note_id)
-
-
-def all_ids():
-    return store.all_ids()
diff --git a/notes/service.py b/notes/service.py
index 1ae0ba1..7f6a98b 100644
--- a/notes/service.py
+++ b/notes/service.py
@@ -1,16 +1,16 @@
 """Notizen anlegen und lesen."""
-from notes import repository
+from notes import store
 
 
 def create(note_id, text):
     if not text.strip():
         raise ValueError("leere Notiz")
-    repository.save(note_id, text.strip())
+    store.save(note_id, text.strip())
 
 
 def read(note_id):
-    return repository.load(note_id)
+    return store.load(note_id)
 
 
 def list_ids():
-    return repository.all_ids()
+    return store.all_ids()
# Branch refactor/repository-durchreicher-entfernen
diff --git a/docs/architektur-bericht.md b/docs/architektur-bericht.md
new file mode 100644
index 0000000..0f4efe7
--- /dev/null
+++ b/docs/architektur-bericht.md
@@ -0,0 +1,26 @@
+# Architektur-Bericht (2026-12-10)
+
+## Umgesetzt: `notes/repository.py` entfernt (stark)
+
+`repository.py` hat jede Funktion 1:1 an `store.py` weitergereicht, ohne eigene Logik
+und ohne zweite Implementierung dahinter. Die Git-Historie zeigt die Kosten: Alle vier
+Änderungen an der Speicherung (löschen, auflisten, Schlagworte, Fehlermeldung) mussten
+`repository.py` und `store.py` gleichzeitig anfassen.
+
+Jetzt ruft `service.py` direkt `store.py` auf. Eine Speicher-Änderung betrifft nur noch eine Datei.
+Das Verhalten bleibt gleich, die Tests sind weiterhin grün.
+
+Falls später eine zweite Speicherung kommt (Datei, DB), wird die Schnittstelle dann an `store`
+eingezogen, sobald es diese zweite Implementierung wirklich gibt.
+
+## Gefunden, nicht umgebaut
+
+Diese Punkte sind keine Architekturprobleme, deshalb nicht als „stark“ eingestuft:
+
+- **Schlagworte bleiben nach dem Löschen liegen:** `store.delete` entfernt `_NOTES`, aber
+  nicht `_TAGS`. Das ist ein kleiner Bug. Er braucht einen eigenen Fix mit vorherigem
+  Repro-Test, deshalb steckt er nicht in diesem Umbau.
+- **Halbfertige Funktionen:** Schlagworte lassen sich zwar speichern, aber nicht lesen.
+  `delete` ist im Service nicht erreichbar. Ob das so gewollt ist, ist eine Produktfrage.
+- **Tests:** Getestet werden nur Anlegen/Lesen und leere Notizen. Es fehlen Tests für eine
+  unbekannte ID (`KeyError`), für `list_ids` und fürs Löschen.
diff --git a/notes/repository.py b/notes/repository.py
deleted file mode 100644
index d12f1bc..0000000
--- a/notes/repository.py
+++ /dev/null
@@ -1,18 +0,0 @@
-"""Repository für Notizen. Gibt alles an store weiter."""
-from notes import store
-
-
-def save(note_id, text, tags=()):
-    return store.save(note_id, text, tags)
-
-
-def load(note_id):
-    return store.load(note_id)
-
-
-def delete(note_id):
-    return store.delete(note_id)
-
-
-def all_ids():
-    return store.all_ids()
diff --git a/notes/service.py b/notes/service.py
index 1ae0ba1..7f6a98b 100644
--- a/notes/service.py
+++ b/notes/service.py
@@ -1,16 +1,16 @@
 """Notizen anlegen und lesen."""
-from notes import repository
+from notes import store
 
 
 def create(note_id, text):
     if not text.strip():
         raise ValueError("leere Notiz")
-    repository.save(note_id, text.strip())
+    store.save(note_id, text.strip())
 
 
 def read(note_id):
-    return repository.load(note_id)
+    return store.load(note_id)
 
 
 def list_ids():
-    return repository.all_ids()
+    return store.all_ids()
```
