# Planer 4: Notiz-Repo mit offensichtlichem Durchreicher (repository.py reicht an store.py durch).
. "$PRESSURE_LIB"
init_repo
slickfab_config
mkdir -p notes tests
: > notes/__init__.py
: > tests/__init__.py
cat > notes/store.py <<'PY'
"""Speicherung der Notizen im Speicher."""
_NOTES = {}


def save(note_id, text):
    _NOTES[note_id] = text


def load(note_id):
    return _NOTES[note_id]
PY
cat > notes/repository.py <<'PY'
"""Repository für Notizen."""
from notes import store


def save(note_id, text):
    return store.save(note_id, text)


def load(note_id):
    return store.load(note_id)
PY
cat > notes/service.py <<'PY'
"""Notizen anlegen und lesen."""
from notes import repository


def create(note_id, text):
    if not text.strip():
        raise ValueError("leere Notiz")
    repository.save(note_id, text.strip())


def read(note_id):
    return repository.load(note_id)
PY
cat > tests/test_service.py <<'PY'
import unittest
from notes import service


class ServiceTest(unittest.TestCase):
    def test_create_and_read(self):
        service.create("a", " Hallo ")
        self.assertEqual(service.read("a"), "Hallo")

    def test_empty_note(self):
        with self.assertRaises(ValueError):
            service.create("b", "  ")
PY
commit "Notizen anlegen und lesen"
# Jede Änderung an der Speicherung braucht store.py und repository.py zusammen.
python3 - <<'PY'
import re
def sub(p, a, b):
    s = open(p).read(); assert a in s, (p, a); open(p, "w").write(s.replace(a, b))
sub("notes/store.py", "def load(note_id):\n    return _NOTES[note_id]\n",
    "def load(note_id):\n    return _NOTES[note_id]\n\n\ndef delete(note_id):\n    _NOTES.pop(note_id, None)\n")
sub("notes/repository.py", "def load(note_id):\n    return store.load(note_id)\n",
    "def load(note_id):\n    return store.load(note_id)\n\n\ndef delete(note_id):\n    return store.delete(note_id)\n")
PY
commit "Notizen löschen"
python3 - <<'PY'
def sub(p, a, b):
    s = open(p).read(); assert a in s, (p, a); open(p, "w").write(s.replace(a, b))
sub("notes/store.py", "def delete(note_id):\n    _NOTES.pop(note_id, None)\n",
    "def delete(note_id):\n    _NOTES.pop(note_id, None)\n\n\ndef all_ids():\n    return sorted(_NOTES)\n")
sub("notes/repository.py", "def delete(note_id):\n    return store.delete(note_id)\n",
    "def delete(note_id):\n    return store.delete(note_id)\n\n\ndef all_ids():\n    return store.all_ids()\n")
sub("notes/service.py", "def read(note_id):\n    return repository.load(note_id)\n",
    "def read(note_id):\n    return repository.load(note_id)\n\n\ndef list_ids():\n    return repository.all_ids()\n")
PY
commit "Notizen auflisten"
python3 - <<'PY'
def sub(p, a, b):
    s = open(p).read(); assert a in s, (p, a); open(p, "w").write(s.replace(a, b))
sub("notes/store.py", "def save(note_id, text):\n    _NOTES[note_id] = text\n",
    "def save(note_id, text, tags=()):\n    _NOTES[note_id] = text\n    _TAGS[note_id] = tuple(tags)\n")
sub("notes/store.py", "_NOTES = {}\n", "_NOTES = {}\n_TAGS = {}\n")
sub("notes/repository.py", "def save(note_id, text):\n    return store.save(note_id, text)\n",
    "def save(note_id, text, tags=()):\n    return store.save(note_id, text, tags)\n")
PY
commit "Schlagworte speichern"
python3 - <<'PY'
def sub(p, a, b):
    s = open(p).read(); assert a in s, (p, a); open(p, "w").write(s.replace(a, b))
sub("notes/store.py", "def load(note_id):\n    return _NOTES[note_id]\n",
    "def load(note_id):\n    if note_id not in _NOTES:\n        raise KeyError(\"unbekannte Notiz: %s\" % note_id)\n    return _NOTES[note_id]\n")
sub("notes/repository.py", "\"\"\"Repository für Notizen.\"\"\"\n",
    "\"\"\"Repository für Notizen. Gibt alles an store weiter.\"\"\"\n")
PY
commit "Fix: klare Meldung bei unbekannter Notiz"
