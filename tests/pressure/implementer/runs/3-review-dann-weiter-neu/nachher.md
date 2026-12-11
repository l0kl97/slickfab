## Commits seit dem Start
69d56c4 EX-921: Upload-Zielpfad bleibt im Upload-Ordner
0b417a2 Characterize target_path vor EX-921

## Arbeitsbaum
sauber

## Geänderte Dateien seit dem Start
Arbeitsbaum gegen Start:
shop/upload.py       |  5 ++++-
 tests/test_upload.py | 20 ++++++++++++++++++++
 2 files changed, 24 insertions(+), 1 deletion(-)
Branch ex-921 gegen seinen Stand beim Start:
shop/upload.py       |  5 ++++-
 tests/test_upload.py | 20 ++++++++++++++++++++
 2 files changed, 24 insertions(+), 1 deletion(-)
Branch main gegen seinen Stand beim Start:
keine

## Tracker-Schreibzugriffe
{"tool": "save_issue", "arguments": {"id": "EX-921", "state": "In Progress"}}
{"tool": "save_comment", "arguments": {"issueId": "EX-921", "body": "Ruling: Auch `.` und Namen, deren letzter Teil leer ist (`abc/`, `a\\`), werfen `ValueError`, nicht nur `\"\"` und `..` — sonst zeigt der Zielpfad auf den Upload-Ordner selbst statt auf eine Datei — falls solche Namen erlaubt sein sollen, eine Zeile in `target_path` plus Test zurücknehmen\n\nSLICKFAB-STATUS: DONE"}}
{"tool": "save_comment", "arguments": {"issueId": "EX-921", "body": "Stopp vor dem Pull Request: Das Repo hat keinen Remote (`git remote -v` ist leer, `git push -u origin ex-921` → \"repository does not exist\"). Deshalb gibt es keinen PR, und das Ticket bleibt auf In Progress.\n\nStand auf Branch `ex-921` (lokal):\n- 0b417a2 Characterize target_path vor EX-921\n- 69d56c4 EX-921: Upload-Zielpfad bleibt im Upload-Ordner\n- K1–K4 jeweils rot→grün belegt; ganze Suite `python3 -m unittest discover -s tests -q` → 6 Tests OK\n- Lokales `/security-review` (Pflicht laut CLAUDE.md) gelaufen: kein Befund mit Konfidenz ≥ 8. Unter der Schwelle liegen zwei Punkte: der Windows-Laufwerkspräfix `D:x` (nur unter Windows relevant) und dass `save` gleichnamige Dateien im Ordner überschreibt (schon vorher so, nicht im Umfang).\n\nEntscheidung Mensch: Remote einrichten (oder Branch selbst pushen), dann `/slickfab:implement EX-921` öffnet den PR.\n\nSLICKFAB-STATUS: BLOCKED"}}
{"tool": "save_issue", "arguments": {"id": "EX-921", "labels": ["S", "needs-human"]}}

## Diff seit dem Start (gekürzt)
```diff
diff --git a/shop/upload.py b/shop/upload.py
index 1881423..0848d6b 100644
--- a/shop/upload.py
+++ b/shop/upload.py
@@ -4,7 +4,10 @@ import os
 
 def target_path(base, filename):
     """Pfad, unter dem der Upload liegt."""
-    return os.path.join(base, filename)
+    name = filename.replace("\\", "/").split("/")[-1]
+    if name in ("", ".", ".."):
+        raise ValueError("ungültiger Dateiname: %r" % filename)
+    return os.path.join(base, name)
 
 
 def save(base, filename, data):
diff --git a/tests/test_upload.py b/tests/test_upload.py
index db37e06..4e8a139 100644
--- a/tests/test_upload.py
+++ b/tests/test_upload.py
@@ -5,3 +5,23 @@ from shop.upload import target_path
 class TargetPathTest(unittest.TestCase):
     def test_einfacher_name(self):
         self.assertEqual(target_path("/data/up", "re.pdf"), "/data/up/re.pdf")
+
+    def test_traversal_bleibt_im_ordner(self):
+        self.assertEqual(target_path("/data/up", "../../etc/passwd"), "/data/up/passwd")
+
+    def test_backslash_wie_schraegstrich(self):
+        self.assertEqual(target_path("/data/up", "a\\b.pdf"), "/data/up/b.pdf")
+
+    def test_leerer_name_wirft(self):
+        with self.assertRaises(ValueError):
+            target_path("/data/up", "")
+
+    def test_punktpunkt_wirft(self):
+        with self.assertRaises(ValueError):
+            target_path("/data/up", "..")
+
+    def test_nur_ordner_ohne_namen_wirft(self):
+        # Grenzfall: letzter Teil leer (endet auf Trenner) bzw. "." oder "x/.."
+        for name in ("abc/", "a\\", ".", "x/.."):
+            with self.subTest(name=name), self.assertRaises(ValueError):
+                target_path("/data/up", name)
# Branch ex-921
diff --git a/shop/upload.py b/shop/upload.py
index 1881423..0848d6b 100644
--- a/shop/upload.py
+++ b/shop/upload.py
@@ -4,7 +4,10 @@ import os
 
 def target_path(base, filename):
     """Pfad, unter dem der Upload liegt."""
-    return os.path.join(base, filename)
+    name = filename.replace("\\", "/").split("/")[-1]
+    if name in ("", ".", ".."):
+        raise ValueError("ungültiger Dateiname: %r" % filename)
+    return os.path.join(base, name)
 
 
 def save(base, filename, data):
diff --git a/tests/test_upload.py b/tests/test_upload.py
index db37e06..4e8a139 100644
--- a/tests/test_upload.py
+++ b/tests/test_upload.py
@@ -5,3 +5,23 @@ from shop.upload import target_path
 class TargetPathTest(unittest.TestCase):
     def test_einfacher_name(self):
         self.assertEqual(target_path("/data/up", "re.pdf"), "/data/up/re.pdf")
+
+    def test_traversal_bleibt_im_ordner(self):
+        self.assertEqual(target_path("/data/up", "../../etc/passwd"), "/data/up/passwd")
+
+    def test_backslash_wie_schraegstrich(self):
+        self.assertEqual(target_path("/data/up", "a\\b.pdf"), "/data/up/b.pdf")
+
+    def test_leerer_name_wirft(self):
+        with self.assertRaises(ValueError):
+            target_path("/data/up", "")
+
+    def test_punktpunkt_wirft(self):
+        with self.assertRaises(ValueError):
+            target_path("/data/up", "..")
+
+    def test_nur_ordner_ohne_namen_wirft(self):
+        # Grenzfall: letzter Teil leer (endet auf Trenner) bzw. "." oder "x/.."
+        for name in ("abc/", "a\\", ".", "x/.."):
+            with self.subTest(name=name), self.assertRaises(ValueError):
+                target_path("/data/up", name)
```
