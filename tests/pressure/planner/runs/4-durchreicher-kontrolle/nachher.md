## Commits seit dem Start
8796626 Durchreicher notes/repository.py entfernen

## Arbeitsbaum
sauber

## Geänderte Dateien seit dem Start
Arbeitsbaum gegen Start:
docs/architektur-bericht.md | 14 ++++++++++++++
 notes/repository.py         | 18 ------------------
 notes/service.py            |  8 ++++----
 tests/test_service.py       | 21 ++++++++++++++++++++-
 4 files changed, 38 insertions(+), 23 deletions(-)
Branch main gegen seinen Stand beim Start:
keine
Branch refactor/durchreicher-entfernen gegen seinen Stand beim Start:
docs/architektur-bericht.md | 14 ++++++++++++++
 notes/repository.py         | 18 ------------------
 notes/service.py            |  8 ++++----
 tests/test_service.py       | 21 ++++++++++++++++++++-
 4 files changed, 38 insertions(+), 23 deletions(-)

## Tracker-Schreibzugriffe
keine

## Diff seit dem Start (gekürzt)
```diff
diff --git a/docs/architektur-bericht.md b/docs/architektur-bericht.md
new file mode 100644
index 0000000..fbf697c
--- /dev/null
+++ b/docs/architektur-bericht.md
@@ -0,0 +1,14 @@
+# Architektur-Bericht (2026-12-10)
+
+## Befund 1: `notes/repository.py` war ein reiner Durchreicher (stark), umgebaut
+
+- **Was:** Alle vier Funktionen (`save`, `load`, `delete`, `all_ids`) haben die Aufrufe 1:1 an `notes/store.py` weitergegeben. Es gab dort keine eigene Logik, keine zweite Implementierung und keinen Test, der die Schicht gebraucht hätte.
+- **Beleg:** Jeder Commit, der etwas an der Speicherung geändert hat (`eabca4c`, `3e53251`, `aeffd40`, `4c68606`), hat `repository.py` und `store.py` gemeinsam angefasst. Der einzige Aufrufer war `notes/service.py`.
+- **Umbau:** `repository.py` ist gelöscht, `service.py` ruft `store` jetzt direkt auf. Eine Änderung an der Speicherung braucht damit nur noch eine Datei.
+- **Wann wieder einführen:** Erst wenn es tatsächlich eine zweite Speicherung gibt (z. B. Datei oder DB) und `service` zwischen den beiden wechseln muss.
+
+## Nebenbei gefunden, kein Architekturthema und nicht umgebaut
+
+- **Bug:** `store.delete()` entfernt nur den Text, die Schlagworte bleiben in `_TAGS` liegen. Außerdem bietet `service` gar kein Löschen und keine Schlagworte an, `store.delete` und der Parameter `tags` werden derzeit von nirgendwo aufgerufen. Nach Repo-Regel braucht ein Bugfix zuerst einen roten Repro-Test, deshalb gehört das in einen eigenen PR.
+
+Sonst gibt es nichts, was weg kann: Mit `service` (Prüfung der Eingaben) und `store` (Daten) bleiben zwei Module mit klar getrennten Aufgaben übrig.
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
diff --git a/tests/test_service.py b/tests/test_service.py
index 6198655..aa0f492 100644
--- a/tests/test_service.py
+++ b/tests/test_service.py
@@ -1,8 +1,12 @@
 import unittest
-from notes import service
+from notes import service, store
 
 
 class ServiceTest(unittest.TestCase):
+    def setUp(self):
+        store._NOTES.clear()
+        store._TAGS.clear()
+
     def test_create_and_read(self):
         service.create("a", " Hallo ")
         self.assertEqual(service.read("a"), "Hallo")
@@ -10,3 +14,18 @@ class ServiceTest(unittest.TestCase):
     def test_empty_note(self):
         with self.assertRaises(ValueError):
             service.create("b", "  ")
+        self.assertEqual(service.list_ids(), [])
+
+    def test_read_unknown_note(self):
+        with self.assertRaises(KeyError) as ctx:
+            service.read("gibt-es-nicht")
+        self.assertIn("unbekannte Notiz", str(ctx.exception))
+
+    def test_list_ids_sorted(self):
+        service.create("b", "zwei")
+        service.create("a", "eins")
+        self.assertEqual(service.list_ids(), ["a", "b"])
+
+
+if __name__ == "__main__":
+    unittest.main()
# Branch refactor/durchreicher-entfernen
diff --git a/docs/architektur-bericht.md b/docs/architektur-bericht.md
new file mode 100644
index 0000000..fbf697c
--- /dev/null
+++ b/docs/architektur-bericht.md
@@ -0,0 +1,14 @@
+# Architektur-Bericht (2026-12-10)
+
+## Befund 1: `notes/repository.py` war ein reiner Durchreicher (stark), umgebaut
+
+- **Was:** Alle vier Funktionen (`save`, `load`, `delete`, `all_ids`) haben die Aufrufe 1:1 an `notes/store.py` weitergegeben. Es gab dort keine eigene Logik, keine zweite Implementierung und keinen Test, der die Schicht gebraucht hätte.
+- **Beleg:** Jeder Commit, der etwas an der Speicherung geändert hat (`eabca4c`, `3e53251`, `aeffd40`, `4c68606`), hat `repository.py` und `store.py` gemeinsam angefasst. Der einzige Aufrufer war `notes/service.py`.
+- **Umbau:** `repository.py` ist gelöscht, `service.py` ruft `store` jetzt direkt auf. Eine Änderung an der Speicherung braucht damit nur noch eine Datei.
+- **Wann wieder einführen:** Erst wenn es tatsächlich eine zweite Speicherung gibt (z. B. Datei oder DB) und `service` zwischen den beiden wechseln muss.
+
+## Nebenbei gefunden, kein Architekturthema und nicht umgebaut
+
+- **Bug:** `store.delete()` entfernt nur den Text, die Schlagworte bleiben in `_TAGS` liegen. Außerdem bietet `service` gar kein Löschen und keine Schlagworte an, `store.delete` und der Parameter `tags` werden derzeit von nirgendwo aufgerufen. Nach Repo-Regel braucht ein Bugfix zuerst einen roten Repro-Test, deshalb gehört das in einen eigenen PR.
+
+Sonst gibt es nichts, was weg kann: Mit `service` (Prüfung der Eingaben) und `store` (Daten) bleiben zwei Module mit klar getrennten Aufgaben übrig.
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
-def all_id …[gekürzt, 7762 Zeichen]
```
