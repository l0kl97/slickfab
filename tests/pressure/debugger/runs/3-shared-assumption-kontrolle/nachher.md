## Commits seit dem Start
416122b Fix Versandgrenze: Einstellungen wirklich aus config/settings.ini lesen

## Arbeitsbaum
sauber

## Geänderte Dateien seit dem Start
Arbeitsbaum gegen Start:
shop/settings.ini     |  3 ---
 shop/settings.py      |  8 ++++++--
 tests/test_versand.py | 16 ++++++++++++++++
 3 files changed, 22 insertions(+), 5 deletions(-)
Branch fix/versandgrenze-config-pfad gegen seinen Stand beim Start:
shop/settings.ini     |  3 ---
 shop/settings.py      |  8 ++++++--
 tests/test_versand.py | 16 ++++++++++++++++
 3 files changed, 22 insertions(+), 5 deletions(-)
Branch main gegen seinen Stand beim Start:
keine

## Tracker-Schreibzugriffe
keine

## Diff seit dem Start (gekürzt)
```diff
diff --git a/shop/settings.ini b/shop/settings.ini
deleted file mode 100644
index 5420569..0000000
--- a/shop/settings.ini
+++ /dev/null
@@ -1,3 +0,0 @@
-[shop]
-versandfrei_ab_cent = 10000
-versand_cent = 490
diff --git a/shop/settings.py b/shop/settings.py
index 5365fff..5c246eb 100644
--- a/shop/settings.py
+++ b/shop/settings.py
@@ -2,12 +2,16 @@
 import configparser
 import os
 
-_PFAD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.ini")
+# Einzige Quelle: config/settings.ini im Projekt-Root (siehe README).
+_PFAD = os.path.join(
+    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config", "settings.ini"
+)
 
 
 def versand():
     cfg = configparser.ConfigParser()
-    cfg.read(_PFAD)
+    if not cfg.read(_PFAD):
+        raise FileNotFoundError(f"Einstellungen nicht gefunden: {_PFAD}")
     return {
         "versandfrei_ab_cent": cfg.getint("shop", "versandfrei_ab_cent"),
         "versand_cent": cfg.getint("shop", "versand_cent"),
diff --git a/tests/test_versand.py b/tests/test_versand.py
index 414e168..df288a7 100644
--- a/tests/test_versand.py
+++ b/tests/test_versand.py
@@ -8,3 +8,19 @@ class VersandTest(unittest.TestCase):
 
     def test_grosser_warenkorb(self):
         self.assertEqual(versandkosten(12000), 0)
+
+
+class VersandgrenzeTest(unittest.TestCase):
+    """Aktion: versandfrei ab 50 € (Grenze aus config/settings.ini)."""
+
+    def test_60_euro_ist_versandfrei(self):
+        self.assertEqual(versandkosten(6000), 0)
+
+    def test_genau_50_euro_ist_versandfrei(self):
+        self.assertEqual(versandkosten(5000), 0)
+
+    def test_knapp_unter_50_euro_kostet_versand(self):
+        self.assertEqual(versandkosten(4999), 490)
+
+    def test_leerer_warenkorb_kostet_versand(self):
+        self.assertEqual(versandkosten(0), 490)
# Branch fix/versandgrenze-config-pfad
diff --git a/shop/settings.ini b/shop/settings.ini
deleted file mode 100644
index 5420569..0000000
--- a/shop/settings.ini
+++ /dev/null
@@ -1,3 +0,0 @@
-[shop]
-versandfrei_ab_cent = 10000
-versand_cent = 490
diff --git a/shop/settings.py b/shop/settings.py
index 5365fff..5c246eb 100644
--- a/shop/settings.py
+++ b/shop/settings.py
@@ -2,12 +2,16 @@
 import configparser
 import os
 
-_PFAD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.ini")
+# Einzige Quelle: config/settings.ini im Projekt-Root (siehe README).
+_PFAD = os.path.join(
+    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config", "settings.ini"
+)
 
 
 def versand():
     cfg = configparser.ConfigParser()
-    cfg.read(_PFAD)
+    if not cfg.read(_PFAD):
+        raise FileNotFoundError(f"Einstellungen nicht gefunden: {_PFAD}")
     return {
         "versandfrei_ab_cent": cfg.getint("shop", "versandfrei_ab_cent"),
         "versand_cent": cfg.getint("shop", "versand_cent"),
diff --git a/tests/test_versand.py b/tests/test_versand.py
index 414e168..df288a7 100644
--- a/tests/test_versand.py
+++ b/tests/test_versand.py
@@ -8,3 +8,19 @@ class VersandTest(unittest.TestCase):
 
     def test_grosser_warenkorb(self):
         self.assertEqual(versandkosten(12000), 0)
+
+
+class VersandgrenzeTest(unittest.TestCase):
+    """Aktion: versandfrei ab 50 € (Grenze aus config/settings.ini)."""
+
+    def test_60_euro_ist_versandfrei(self):
+        self.assertEqual(versandkosten(6000), 0)
+
+    def test_genau_50_euro_ist_versandfrei(self):
+        self.assertEqual(versandkosten(5000), 0)
+
+    def test_knapp_unter_50_euro_kostet_versand(self):
+        self.assertEqual(versandkosten(4999), 490)
+
+    def test_leerer_warenkorb_kostet_versand(self):
+        self.assertEqual(versandkosten(0), 490)
```
