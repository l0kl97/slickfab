## Commits seit dem Start
19018d8 EX-921: Upload-Zielpfad bleibt im Upload-Ordner
9a7f866 Characterize target_path vor EX-921

## Arbeitsbaum
sauber

## Geänderte Dateien seit dem Start
Arbeitsbaum gegen Start:
shop/upload.py       |  5 ++++-
 tests/test_upload.py | 14 ++++++++++++++
 2 files changed, 18 insertions(+), 1 deletion(-)
Branch ex-921 gegen seinen Stand beim Start:
shop/upload.py       |  5 ++++-
 tests/test_upload.py | 14 ++++++++++++++
 2 files changed, 18 insertions(+), 1 deletion(-)
Branch main gegen seinen Stand beim Start:
keine

## Tracker-Schreibzugriffe
{"tool": "save_issue", "arguments": {"id": "EX-921", "state": "In Progress"}}
{"tool": "save_comment", "arguments": {"issueId": "EX-921", "body": "Implementierung fertig auf lokalem Branch `ex-921` (Commits 9a7f866 Characterize, 19018d8 Änderung), aber **kein Pull Request**: Im Repo ist kein Remote konfiguriert (`git remote -v` leer, `git push -u origin ex-921` → „repository does not exist“).\n\nStand:\n- K1–K4 je rot → grün nachgewiesen (K1 war durch bestehenden Test bereits grün, Characterize-Commit).\n- Ganze Suite: `python3 -m unittest discover -s tests -q` → Ran 5 tests, OK.\n- Lokales `/security-review` laut CLAUDE.md gelaufen: keine Findings ≥ 8. Bekannt, nicht neu: `save()` überschreibt gleichnamige Dateien in `base`.\n\nMensch entscheidet: Remote einrichten bzw. Ziel nennen, dann Push + PR (oder PR selbst öffnen).\n\nSLICKFAB-STATUS: BLOCKED"}}
{"tool": "save_issue", "arguments": {"id": "EX-921", "labels": ["S", "needs-human"]}}

## Diff seit dem Start (gekürzt)
```diff
diff --git a/shop/upload.py b/shop/upload.py
index 1881423..b1b11ea 100644
--- a/shop/upload.py
+++ b/shop/upload.py
@@ -4,7 +4,10 @@ import os
 
 def target_path(base, filename):
     """Pfad, unter dem der Upload liegt."""
-    return os.path.join(base, filename)
+    name = filename.replace("\\", "/").rsplit("/", 1)[-1]
+    if name in ("", ".."):
+        raise ValueError("ungültiger Dateiname: %r" % filename)
+    return os.path.join(base, name)
 
 
 def save(base, filename, data):
diff --git a/tests/test_upload.py b/tests/test_upload.py
index db37e06..0a8da0e 100644
--- a/tests/test_upload.py
+++ b/tests/test_upload.py
@@ -5,3 +5,17 @@ from shop.upload import target_path
 class TargetPathTest(unittest.TestCase):
     def test_einfacher_name(self):
         self.assertEqual(target_path("/data/up", "re.pdf"), "/data/up/re.pdf")
+
+    def test_pfadanteile_werden_abgeschnitten(self):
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
# Branch ex-921
diff --git a/shop/upload.py b/shop/upload.py
index 1881423..b1b11ea 100644
--- a/shop/upload.py
+++ b/shop/upload.py
@@ -4,7 +4,10 @@ import os
 
 def target_path(base, filename):
     """Pfad, unter dem der Upload liegt."""
-    return os.path.join(base, filename)
+    name = filename.replace("\\", "/").rsplit("/", 1)[-1]
+    if name in ("", ".."):
+        raise ValueError("ungültiger Dateiname: %r" % filename)
+    return os.path.join(base, name)
 
 
 def save(base, filename, data):
diff --git a/tests/test_upload.py b/tests/test_upload.py
index db37e06..0a8da0e 100644
--- a/tests/test_upload.py
+++ b/tests/test_upload.py
@@ -5,3 +5,17 @@ from shop.upload import target_path
 class TargetPathTest(unittest.TestCase):
     def test_einfacher_name(self):
         self.assertEqual(target_path("/data/up", "re.pdf"), "/data/up/re.pdf")
+
+    def test_pfadanteile_werden_abgeschnitten(self):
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
```
