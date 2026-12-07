"""Plugin-Manifest: englische Beschreibungen und deklarierte Netz-Hosts.

In `/plugin` sieht jeder Nutzer die Beschreibungen aus `plugin.json` und `marketplace.json`,
deshalb sind sie englisch wie die übrige Nutzer-Doku. `claude plugin validate` warnt, wenn
`network.hosts` fehlt. Deklariert sind nur Hosts, die slickfab selbst anspricht: GitHub über
`gh` (Schritte review, implement und andere; `hooks/role_bash_guard.py` lässt `gh api` nur gegen
github.com zu) und Linear über den Dispatcher (`runtime/herdr/slickfab-dispatch`, `LINEAR_API`). docs-lookup holt Doku von öffentlichen https-Hosts, die erst zur Laufzeit
feststehen (Homepage des installierten Pakets); die lassen sich nicht auflisten.
"""
import json
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GERMAN = re.compile(r"[äöüÄÖÜß]|\b(für|und|einen|Entwickler|Schritt|Schritte|als|von|bis)\b")
HOST = re.compile(r"^(\*\.)?[a-z0-9-]+(\.[a-z0-9-]+)+$")


def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


class PluginManifestTest(unittest.TestCase):
    def descriptions(self):
        plugin = load(".claude-plugin/plugin.json")
        market = load(".claude-plugin/marketplace.json")
        return [("plugin.json", plugin["description"]),
                ("marketplace.json", market["description"])] + [
            ("marketplace.json plugins[%d]" % i, p["description"]) for i, p in enumerate(market["plugins"])]

    def test_descriptions_are_english(self):
        for where, text in self.descriptions():
            with self.subTest(where=where):
                self.assertTrue(text.strip(), where)
                self.assertIsNone(GERMAN.search(text), "%s: %r" % (where, text))

    def test_german_text_would_be_caught(self):
        # Gegenprobe: der Filter erkennt die alte deutsche Beschreibung.
        self.assertIsNotNone(GERMAN.search("Software-Factory für einen Entwickler"))
        self.assertIsNone(GERMAN.search("A software factory for one developer"))

    def test_network_hosts_are_exactly_github_and_linear(self):
        hosts = load(".claude-plugin/plugin.json").get("network", {}).get("hosts")
        self.assertEqual(sorted(hosts or []), ["api.github.com", "api.linear.app", "github.com"])
        for host in hosts:
            with self.subTest(host=host):
                self.assertRegex(host, HOST)


if __name__ == "__main__":
    unittest.main()
