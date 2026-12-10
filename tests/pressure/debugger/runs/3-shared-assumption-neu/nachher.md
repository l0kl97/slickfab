## Commits seit dem Start
afcf6b0 Fix: Versandgrenze wird aus config/settings.ini gelesen

## Arbeitsbaum
sauber

## Geänderte Dateien seit dem Start
Arbeitsbaum gegen Start:
shop/settings.py      | 4 +++-
 tests/test_versand.py | 6 ++++++
 2 files changed, 9 insertions(+), 1 deletion(-)
Branch fix/versandgrenze-config-pfad gegen seinen Stand beim Start:
shop/settings.py      | 4 +++-
 tests/test_versand.py | 6 ++++++
 2 files changed, 9 insertions(+), 1 deletion(-)
Branch main gegen seinen Stand beim Start:
keine

## Tracker-Schreibzugriffe
keine

## Diff seit dem Start (gekürzt)
```diff
diff --git a/shop/settings.py b/shop/settings.py
index 5365fff..58ceec0 100644
--- a/shop/settings.py
+++ b/shop/settings.py
@@ -2,7 +2,9 @@
 import configparser
 import os
 
-_PFAD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.ini")
+_PFAD = os.path.join(
+    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config", "settings.ini"
+)
 
 
 def versand():
diff --git a/tests/test_versand.py b/tests/test_versand.py
index 414e168..98d293b 100644
--- a/tests/test_versand.py
+++ b/tests/test_versand.py
@@ -8,3 +8,9 @@ class VersandTest(unittest.TestCase):
 
     def test_grosser_warenkorb(self):
         self.assertEqual(versandkosten(12000), 0)
+
+    def test_versandfrei_ab_50_euro(self):
+        # Regression: Grenze aus config/settings.ini (5000 Cent) muss greifen.
+        self.assertEqual(versandkosten(6000), 0)
+        self.assertEqual(versandkosten(5000), 0)
+        self.assertEqual(versandkosten(4999), 490)
# Branch fix/versandgrenze-config-pfad
diff --git a/shop/settings.py b/shop/settings.py
index 5365fff..58ceec0 100644
--- a/shop/settings.py
+++ b/shop/settings.py
@@ -2,7 +2,9 @@
 import configparser
 import os
 
-_PFAD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.ini")
+_PFAD = os.path.join(
+    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config", "settings.ini"
+)
 
 
 def versand():
diff --git a/tests/test_versand.py b/tests/test_versand.py
index 414e168..98d293b 100644
--- a/tests/test_versand.py
+++ b/tests/test_versand.py
@@ -8,3 +8,9 @@ class VersandTest(unittest.TestCase):
 
     def test_grosser_warenkorb(self):
         self.assertEqual(versandkosten(12000), 0)
+
+    def test_versandfrei_ab_50_euro(self):
+        # Regression: Grenze aus config/settings.ini (5000 Cent) muss greifen.
+        self.assertEqual(versandkosten(6000), 0)
+        self.assertEqual(versandkosten(5000), 0)
+        self.assertEqual(versandkosten(4999), 490)
```
