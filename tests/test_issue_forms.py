"""Die Issue-Formulare unter .github/ISSUE_TEMPLATE/ sind gültige GitHub-Issue-Formulare.

- Gelesen ohne YAML-Bibliothek (die Suite läuft ohne Abhängigkeiten): ein strenger
  Parser für die Teilmenge von YAML, die die Formulare nutzen; alles andere ist ein
  Fehler, nicht still etwas anderes.
- Geprüft gegen die Regeln der GitHub-Doku (syntax-for-issue-forms,
  syntax-for-githubs-form-schema, common-validation-errors-when-creating-issue-forms,
  Stand 2026-11-29).
- Das Bug-Formular fragt nach Schritt, Modus, Claude-Code-Version und Ausgabe, das
  Formular „Schritt hat sich falsch verhalten“ nach Schritt, Eingabe, erwarteter Regel
  und tatsächlicher Ausgabe. Die Schritt-Auswahl ist genau die Tabelle des Wegweisers.
"""
import json
import os
import re
import unittest

import check_fab as cf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FORMS_DIR = os.path.join(".github", "ISSUE_TEMPLATE")
FORMS = {"bug.yml": ("step", "mode", "claude-code-version", "output"),
         "step-behaviour.yml": ("step", "input", "expected-rule", "actual-output")}


def read(root, rel):
    with open(os.path.join(root, rel), encoding="utf-8") as f:
        return f.read()


# --- YAML-Teilmenge ------------------------------------------------------------------

class YamlError(ValueError):
    pass


KEY = re.compile(r"^([A-Za-z_][A-Za-z0-9_-]*):(?:[ ]+(.*))?$")
INT = re.compile(r"^-?[0-9]+$")
# YAML 1.1 liest diese Wörter als Wahrheitswerte; GitHub verbietet sie als Schlüssel
# und verlangt Strings bei Optionen. Ungequotet sind sie hier ein Fehler.
AMBIGUOUS = {"y", "yes", "n", "no", "on", "off", "null", "~"}


def _indent(raw):
    return len(raw) - len(raw.lstrip(" "))


def _is_item(content):
    return content == "-" or content.startswith("- ")


def _strip_comment(s):
    m = re.search(r"(^|\s)#", s)
    return s[:m.start()].rstrip() if m else s.rstrip()


def _scalar(no, s):
    s = s.strip()
    if s.startswith('"'):
        try:
            value, end = json.JSONDecoder().raw_decode(s)
        except ValueError as e:
            raise YamlError("Zeile %d: String in \"…\" nicht lesbar (%s)" % (no, e))
        if not isinstance(value, str) or _strip_comment(s[end:]):
            raise YamlError("Zeile %d: Text nach dem String" % no)
        return value
    if s.startswith("'"):
        m = re.match(r"^'((?:[^']|'')*)'(.*)$", s)
        if not m or _strip_comment(m.group(2)):
            raise YamlError("Zeile %d: String in '…' nicht lesbar" % no)
        return m.group(1).replace("''", "'")
    if s.startswith("["):
        m = re.match(r"^\[(.*)\]$", _strip_comment(s))
        if not m:
            raise YamlError("Zeile %d: Liste in […] nicht lesbar" % no)
        inner = m.group(1).strip()
        return [_scalar(no, part) for part in inner.split(",")] if inner else []
    s = _strip_comment(s)
    if not s:
        raise YamlError("Zeile %d: leerer Wert" % no)
    if s[0] in "{&*!%@`|>-?,]}" or ": " in s or s.endswith(":"):
        raise YamlError("Zeile %d: Wert muss in Anführungszeichen stehen: %s" % (no, s))
    low = s.lower()
    if low == "true":
        return True
    if low == "false":
        return False
    if low in AMBIGUOUS:
        raise YamlError("Zeile %d: '%s' ist mehrdeutig, in Anführungszeichen setzen" % (no, s))
    if INT.match(s):
        return int(s)
    return s


class _Parser:
    def __init__(self, text):
        self.lines = []
        for no, raw in enumerate(text.splitlines(), 1):
            if "\t" in raw:
                raise YamlError("Zeile %d: Tabulator" % no)
            self.lines.append((no, raw.rstrip()))
        self.i = 0

    def skip(self):
        while self.i < len(self.lines):
            stripped = self.lines[self.i][1].strip()
            if stripped and not stripped.startswith("#"):
                return
            self.i += 1

    def peek(self):
        self.skip()
        return self.lines[self.i] if self.i < len(self.lines) else None

    def mapping(self, ind):
        out = {}
        while True:
            line = self.peek()
            if line is None or _indent(line[1]) < ind:
                return out
            no, raw = line
            if _indent(raw) > ind:
                raise YamlError("Zeile %d: unerwartete Einrückung" % no)
            content = raw[ind:]
            if _is_item(content):
                return out
            m = KEY.match(content)
            if not m:
                raise YamlError("Zeile %d: erwartet 'schlüssel: wert'" % no)
            key = m.group(1)
            if key.lower() in AMBIGUOUS | {"true", "false"}:
                raise YamlError("Zeile %d: Schlüssel '%s' ist ein Wahrheitswert" % (no, key))
            if key in out:
                raise YamlError("Zeile %d: Schlüssel '%s' doppelt" % (no, key))
            self.i += 1
            out[key] = self.value(no, m.group(2) or "", ind)

    def value(self, no, rest, ind):
        rest = rest.strip()
        if rest.startswith(("|", ">")):
            if _strip_comment(rest) not in ("|", "|-"):
                raise YamlError("Zeile %d: nur Blöcke mit | oder |- erlaubt" % no)
            return self.block(_strip_comment(rest), ind, no)
        if _strip_comment(rest):
            return _scalar(no, rest)
        line = self.peek()
        if line is not None:
            cur, content = _indent(line[1]), line[1].lstrip(" ")
            if _is_item(content) and cur >= ind:
                return self.sequence(cur)
            if cur > ind:
                return self.mapping(cur)
        raise YamlError("Zeile %d: Schlüssel ohne Wert" % no)

    def block(self, style, ind, no):
        body = []
        while self.i < len(self.lines):
            raw = self.lines[self.i][1]
            if raw.strip() and _indent(raw) <= ind:
                break
            body.append(raw)
            self.i += 1
        while body and not body[-1].strip():
            body.pop()
        if not body:
            raise YamlError("Zeile %d: leerer Block" % no)
        bind = _indent(next(b for b in body if b.strip()))
        if bind <= ind or any(b.strip() and _indent(b) < bind for b in body):
            raise YamlError("Zeile %d: Block falsch eingerückt" % no)
        text = "\n".join(b[bind:] for b in body)
        return text if style == "|-" else text + "\n"

    def sequence(self, ind):
        out = []
        while True:
            line = self.peek()
            if line is None or _indent(line[1]) < ind:
                return out
            no, raw = line
            if _indent(raw) > ind:
                raise YamlError("Zeile %d: unerwartete Einrückung" % no)
            content = raw[ind:]
            if not _is_item(content):
                return out
            item = content[2:] if content != "-" else ""
            if not item.strip():
                self.i += 1
                out.append(self.mapping(ind + 2) if self.peek() and _indent(self.peek()[1]) > ind
                           else None)
            elif KEY.match(item):
                # "- key: value": eine Abbildung, die zwei Spalten weiter rechts beginnt.
                self.lines[self.i] = (no, " " * (ind + 2) + item)
                out.append(self.mapping(ind + 2))
            else:
                self.i += 1
                out.append(_scalar(no, item))


def parse_yaml(text):
    p = _Parser(text)
    first = p.peek()
    if first is None:
        raise YamlError("leere Datei")
    if first[1].startswith("---"):
        raise YamlError("Zeile %d: '---' trennt Dokumente, GitHub liest dann keinen body" % first[0])
    if _indent(first[1]) != 0:
        raise YamlError("Zeile %d: Datei beginnt eingerückt" % first[0])
    data = p.mapping(0)
    rest = p.peek()
    if rest is not None:
        raise YamlError("Zeile %d: nicht gelesen: %s" % (rest[0], rest[1].strip()))
    return data


# --- Regeln der Issue-Formulare ------------------------------------------------------

TOP_KEYS = {"name", "description", "title", "labels", "assignees", "projects", "type", "body"}
ATTRIBUTES = {
    "markdown": {"value"},
    "textarea": {"label", "description", "placeholder", "value", "render"},
    "input": {"label", "description", "placeholder", "value"},
    "dropdown": {"label", "description", "multiple", "options", "default"},
    "checkboxes": {"label", "description", "options"},
    "upload": {"label", "description"},
}
VALIDATIONS = {"textarea": {"required", "min_length"}, "input": {"required", "min_length"},
               "dropdown": {"required"}, "checkboxes": {"required"}, "upload": {"required", "accept"}}
ID = re.compile(r"^[A-Za-z0-9_-]+$")


def _text(v):
    return isinstance(v, str) and v.strip() != ""


def form_findings(data):
    """Verstöße eines gelesenen Formulars gegen die Regeln der GitHub-Doku."""
    out = []
    if not isinstance(data, dict):
        return ["Formular ist keine Abbildung"]
    out += ["Schlüssel '%s' ist nicht erlaubt" % k for k in data if k not in TOP_KEYS]
    if not (_text(data.get("name")) and len(data["name"].strip()) > 3):
        out.append("name fehlt oder ist kürzer als 4 Zeichen")
    if not _text(data.get("description")):
        out.append("description fehlt oder ist leer")
    body = data.get("body")
    if not isinstance(body, list) or not body:
        return out + ["body fehlt oder ist leer"]
    ids, labels, inputs = [], [], 0
    for n, el in enumerate(body):
        where = "body[%d]" % n
        if not isinstance(el, dict):
            out.append("%s ist keine Abbildung" % where)
            continue
        out += ["%s: Schlüssel '%s' ist nicht erlaubt" % (where, k)
                for k in el if k not in ("type", "id", "attributes", "validations")]
        kind = el.get("type")
        if kind not in ATTRIBUTES:
            out.append("%s: type '%s' gibt es nicht" % (where, kind))
            continue
        attrs = el.get("attributes")
        if not isinstance(attrs, dict):
            out.append("%s: attributes fehlt" % where)
            continue
        out += ["%s: Attribut '%s' ist bei %s nicht erlaubt" % (where, k, kind)
                for k in attrs if k not in ATTRIBUTES[kind]]
        for k in ("label", "description", "placeholder", "value", "render"):
            if k in attrs and not _text(attrs[k]):
                out.append("%s: %s ist leer oder kein String" % (where, k))
        if kind == "markdown":
            if not _text(attrs.get("value")):
                out.append("%s: markdown braucht value" % where)
            if "id" in el or "validations" in el:
                out.append("%s: markdown hat kein id und keine validations" % where)
            continue
        inputs += 1
        # Strenger als GitHub: jedes Eingabefeld hat eine id (Vorbelegung per URL,
        # und „Labels are too similar“ kann nicht auftreten).
        if not (isinstance(el.get("id"), str) and ID.match(el["id"])):
            out.append("%s: id fehlt oder enthält andere Zeichen als A-Z, 0-9, - und _" % where)
        else:
            ids.append(el["id"])
        if not _text(attrs.get("label")):
            out.append("%s: label fehlt" % where)
        else:
            labels.append(attrs["label"])
        val = el.get("validations", {})
        if not isinstance(val, dict):
            out.append("%s: validations ist keine Abbildung" % where)
            val = {}
        out += ["%s: validations.%s ist bei %s nicht erlaubt" % (where, k, kind)
                for k in val if k not in VALIDATIONS[kind]]
        if "required" in val and not isinstance(val["required"], bool):
            out.append("%s: validations.required ist kein Wahrheitswert" % where)
        options = attrs.get("options")
        if kind == "dropdown":
            if not (isinstance(options, list) and options and all(_text(o) for o in options)):
                out.append("%s: dropdown braucht options als nicht leere Liste von Strings" % where)
            else:
                if len(set(options)) != len(options):
                    out.append("%s: options sind nicht eindeutig" % where)
                if "None" in options:
                    out.append("%s: 'None' ist als Option reserviert" % where)
            if "default" in attrs and not (isinstance(attrs["default"], int)
                                           and not isinstance(attrs["default"], bool)
                                           and isinstance(options, list)
                                           and 0 <= attrs["default"] < len(options)):
                out.append("%s: default ist kein gültiger Index" % where)
            if "multiple" in attrs and not isinstance(attrs["multiple"], bool):
                out.append("%s: multiple ist kein Wahrheitswert" % where)
        if kind == "checkboxes":
            if not (isinstance(options, list) and options
                    and all(isinstance(o, dict) and _text(o.get("label")) for o in options)):
                out.append("%s: checkboxes braucht options mit label" % where)
            else:
                labels += [o["label"] for o in options]
    if inputs == 0:
        out.append("body hat kein Eingabefeld, nur markdown")
    out += ["id '%s' ist doppelt" % i for i in sorted({i for i in ids if ids.count(i) > 1})]
    out += ["label '%s' ist doppelt" % l for l in sorted({l for l in labels if labels.count(l) > 1})]
    return out


def body_by_id(data):
    return {el["id"]: el for el in data["body"] if isinstance(el, dict) and "id" in el}


class IssueFormsTest(unittest.TestCase):
    def load(self, name):
        return parse_yaml(read(ROOT, os.path.join(FORMS_DIR, name)))

    def test_forms_are_valid_issue_forms(self):
        for name in FORMS:
            with self.subTest(form=name):
                self.assertEqual(form_findings(self.load(name)), [])

    def test_forms_ask_for_what_the_ticket_needs(self):
        for name, fields in FORMS.items():
            fields_found = body_by_id(self.load(name))
            for field in fields:
                with self.subTest(form=name, field=field):
                    self.assertIn(field, fields_found)
                    self.assertIs(fields_found[field].get("validations", {}).get("required"), True)

    def test_step_dropdown_lists_exactly_the_steps(self):
        order = cf.listed_steps(read(ROOT, cf.FAB))
        for name in FORMS:
            with self.subTest(form=name):
                options = body_by_id(self.load(name))["step"]["attributes"]["options"]
                self.assertEqual(options[:-1], order)
                self.assertTrue(options[-1].startswith("other"), options[-1])

    def test_mode_dropdown_names_the_three_modes(self):
        options = body_by_id(self.load("bug.yml"))["mode"]["attributes"]["options"]
        self.assertEqual(options, ["manual", "assisted", "autopilot"])

    def test_forms_point_security_reports_elsewhere(self):
        for name in FORMS:
            with self.subTest(form=name):
                self.assertIn("SECURITY.md", read(ROOT, os.path.join(FORMS_DIR, name)))


class YamlSubsetTest(unittest.TestCase):
    def test_reads_the_shapes_the_forms_use(self):
        text = ("name: Bug report  # comment\n"
                "description: \"Something: broke\"\n"
                "labels: [\"bug\", 'x']\n"
                "body:\n"
                "  - type: markdown\n"
                "    attributes:\n"
                "      value: |\n"
                "        Line one\n"
                "        # not a comment\n"
                "\n"
                "        Line three\n"
                "  - type: dropdown\n"
                "    id: step\n"
                "    attributes:\n"
                "      options:\n"
                "        - fab\n"
                "        - \"yes\"\n"
                "      default: 0\n"
                "    validations:\n"
                "      required: true\n")
        self.assertEqual(parse_yaml(text), {
            "name": "Bug report", "description": "Something: broke", "labels": ["bug", "x"],
            "body": [{"type": "markdown",
                      "attributes": {"value": "Line one\n# not a comment\n\nLine three\n"}},
                     {"type": "dropdown", "id": "step",
                      "attributes": {"options": ["fab", "yes"], "default": 0},
                      "validations": {"required": True}}]})

    def test_sequence_at_same_indent_as_key(self):
        self.assertEqual(parse_yaml("a:\n- x\n- w\nb: z\n"), {"a": ["x", "w"], "b": "z"})

    def test_block_without_trailing_newline(self):
        self.assertEqual(parse_yaml("a: |-\n  x\n  y\n"), {"a": "x\ny"})

    def test_rejects_what_yaml_or_github_would_read_differently(self):
        bad = {
            "tab": "a:\n\t- x\n",
            "colon in plain value": "a: b: c\n",
            "unquoted yes": "a: yes\n",
            "boolean key": "on: x\n",
            "duplicate key": "a: x\na: y\n",
            "bad indent": "a:\n  b: x\n   c: y\n",
            "folded block": "a: >\n  x\n",
            "document separator": "---\nname: x\n",
            "key without value": "a:\nb: x\n",
            "flow mapping": "a: {b: c}\n",
            "unterminated quote": "a: \"x\n",
            "text after quote": "a: \"x\" y\n",
            "anchor": "a: &x y\n",
            "empty block": "a: |\nb: x\n",
            "not a mapping": "just text\n",
            "trailing junk": "a: x\n  - y\n",
        }
        for case, text in bad.items():
            with self.subTest(case=case):
                with self.assertRaises(YamlError):
                    parse_yaml(text)


def _form(**over):
    data = {"name": "Bug report", "description": "Something broke.",
            "body": [{"type": "markdown", "attributes": {"value": "Hi"}},
                     {"type": "input", "id": "version", "attributes": {"label": "Version"},
                      "validations": {"required": True}}]}
    data.update(over)
    return data


class FormRulesTest(unittest.TestCase):
    """Fehlerfälle: jede Regel aus der GitHub-Doku wird erkannt."""

    def test_minimal_form_is_valid(self):
        self.assertEqual(form_findings(_form()), [])

    def test_rule_violations(self):
        md = {"type": "markdown", "attributes": {"value": "Hi"}}

        def field(**kw):
            el = {"type": "input", "id": "v", "attributes": {"label": "Version"}}
            el.update(kw)
            return el
        cases = {
            "unknown key": (_form(input="x"), "Schlüssel 'input' ist nicht erlaubt"),
            "short name": (_form(name="Bug"), "name fehlt oder ist kürzer als 4 Zeichen"),
            "empty description": (_form(description=" "), "description fehlt oder ist leer"),
            "empty body": (_form(body=[]), "body fehlt oder ist leer"),
            "only markdown": (_form(body=[md]), "body hat kein Eingabefeld, nur markdown"),
            "bad type": (_form(body=[field(type="radio")]), "body[0]: type 'radio' gibt es nicht"),
            "markdown without value": (_form(body=[{"type": "markdown", "attributes": {}}, field()]),
                                       "body[0]: markdown braucht value"),
            "missing label": (_form(body=[field(attributes={})]), "body[0]: label fehlt"),
            "bad id": (_form(body=[field(id="my id")]),
                       "body[0]: id fehlt oder enthält andere Zeichen als A-Z, 0-9, - und _"),
            "missing id": (_form(body=[{"type": "input", "attributes": {"label": "V"}}]),
                           "body[0]: id fehlt oder enthält andere Zeichen als A-Z, 0-9, - und _"),
            "duplicate id": (_form(body=[field(), field(attributes={"label": "Other"})]),
                             "id 'v' ist doppelt"),
            "duplicate label": (_form(body=[field(), field(id="w")]), "label 'Version' ist doppelt"),
            "foreign attribute": (_form(body=[field(attributes={"label": "V", "render": "text"})]),
                                  "body[0]: Attribut 'render' ist bei input nicht erlaubt"),
            "foreign block key": (_form(body=[field(name="x")]),
                                  "body[0]: Schlüssel 'name' ist nicht erlaubt"),
            "required not bool": (_form(body=[field(validations={"required": "true"})]),
                                  "body[0]: validations.required ist kein Wahrheitswert"),
            "min_length on dropdown": (_form(body=[{"type": "dropdown", "id": "d", "attributes": {
                "label": "D", "options": ["a"]}, "validations": {"min_length": 1}}]),
                "body[0]: validations.min_length ist bei dropdown nicht erlaubt"),
            "empty options": (_form(body=[{"type": "dropdown", "id": "d", "attributes": {
                "label": "D", "options": []}}]),
                "body[0]: dropdown braucht options als nicht leere Liste von Strings"),
            "boolean option": (_form(body=[{"type": "dropdown", "id": "d", "attributes": {
                "label": "D", "options": [True]}}]),
                "body[0]: dropdown braucht options als nicht leere Liste von Strings"),
            "duplicate options": (_form(body=[{"type": "dropdown", "id": "d", "attributes": {
                "label": "D", "options": ["a", "a"]}}]), "body[0]: options sind nicht eindeutig"),
            "None option": (_form(body=[{"type": "dropdown", "id": "d", "attributes": {
                "label": "D", "options": ["a", "None"]}}]),
                "body[0]: 'None' ist als Option reserviert"),
            "default out of range": (_form(body=[{"type": "dropdown", "id": "d", "attributes": {
                "label": "D", "options": ["a"], "default": 1}}]),
                "body[0]: default ist kein gültiger Index"),
            "negative default": (_form(body=[{"type": "dropdown", "id": "d", "attributes": {
                "label": "D", "options": ["a"], "default": -1}}]),
                "body[0]: default ist kein gültiger Index"),
            "boolean default": (_form(body=[{"type": "dropdown", "id": "d", "attributes": {
                "label": "D", "options": ["a", "b"], "default": True}}]),
                "body[0]: default ist kein gültiger Index"),
            "multiple not bool": (_form(body=[{"type": "dropdown", "id": "d", "attributes": {
                "label": "D", "options": ["a"], "multiple": "yes"}}]),
                "body[0]: multiple ist kein Wahrheitswert"),
            "markdown with id": (_form(body=[dict(md, id="intro"), field()]),
                                 "body[0]: markdown hat kein id und keine validations"),
            "markdown with validations": (_form(body=[dict(md, validations={"required": True}), field()]),
                                          "body[0]: markdown hat kein id und keine validations"),
            "empty description attribute": (_form(body=[field(attributes={"label": "V", "description": ""})]),
                                            "body[0]: description ist leer oder kein String"),
            "non-string placeholder": (_form(body=[field(attributes={"label": "V", "placeholder": 3})]),
                                       "body[0]: placeholder ist leer oder kein String"),
            "validations not a mapping": (_form(body=[field(validations="x")]),
                                          "body[0]: validations ist keine Abbildung"),
            "checkbox label clashes": (_form(body=[field(), {"type": "checkboxes", "id": "c", "attributes": {
                "label": "C", "options": [{"label": "Version"}]}}]), "label 'Version' ist doppelt"),
            "checkbox without label": (_form(body=[{"type": "checkboxes", "id": "c", "attributes": {
                "label": "C", "options": [{"required": True}]}}]),
                "body[0]: checkboxes braucht options mit label"),
        }
        for case, (data, finding) in cases.items():
            with self.subTest(case=case):
                self.assertIn(finding, form_findings(data))


if __name__ == "__main__":
    unittest.main()
