"""Prüft die Modelltabelle Rolle × Größe × Bahn in `runtime/herdr/slickfab_models.py`.

Jede Zeile der Tabelle steht hier einzeln, die Werte kommen aus der Spec (Abschnitt
„Drei Bahnen“), nicht aus dem Modul. Kein Netz, kein Herdr.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "runtime", "herdr"))

import slickfab_models as models  # noqa: E402

OFF = {"review_model_fast": False, "lane_mech": False}
MECH_ON = {"review_model_fast": False, "lane_mech": True}
FAST_REVIEW_ON = {"review_model_fast": True, "lane_mech": False}
BOTH_ON = {"review_model_fast": True, "lane_mech": True}
ALWAYS_OPUS = ("planner", "challenger", "verifier", "debugger", "retro")


class WithoutLane(unittest.TestCase):
    def test_implementer_by_size(self):
        for size, model in (("S", "sonnet"), ("M", "opus"), ("L", "opus")):
            with self.subTest(size=size):
                self.assertEqual(models.model_for("implementer", size), model)

    def test_implementer_without_size_falls_back_to_opus(self):
        self.assertEqual(models.model_for("implementer"), "opus")
        self.assertEqual(models.FALLBACK_MODEL, "opus")

    def test_reviewer_is_opus_for_every_size(self):
        for size in ("S", "M", "L", None):
            with self.subTest(size=size):
                self.assertEqual(models.model_for("reviewer", size), "opus")


class FastLane(unittest.TestCase):
    def test_implementer_is_sonnet(self):
        for size in ("S", "M", "L"):
            for sw in (OFF, BOTH_ON):
                with self.subTest(size=size, switches=sw):
                    self.assertEqual(models.model_for("implementer", size, "fast", sw), "sonnet")

    def test_implementer_without_size_falls_back_to_opus_even_in_a_lane(self):
        # Review: Ohne Größe startet der Umsetzer immer mit Opus, auch mit Bahn (Entscheidung am Ticket)
        for lane, sw in (("fast", OFF), ("fast", BOTH_ON), ("mech", MECH_ON), ("mech", OFF)):
            with self.subTest(lane=lane, switches=sw):
                self.assertEqual(models.model_for("implementer", None, lane, sw), "opus")

    def test_reviewer_is_opus_until_the_switch(self):
        self.assertEqual(models.model_for("reviewer", "S", "fast", OFF), "opus")
        self.assertEqual(models.model_for("reviewer", "S", "fast", MECH_ON), "opus")
        self.assertEqual(models.model_for("reviewer", "S", "fast"), "opus")   # Standard: Schalter aus

    def test_review_model_fast_switches_reviewer_to_sonnet(self):
        self.assertEqual(models.model_for("reviewer", "S", "fast", FAST_REVIEW_ON), "sonnet")
        # Der Schalter gilt nur in der Fast Lane
        self.assertEqual(models.model_for("reviewer", "S", None, FAST_REVIEW_ON), "opus")


class MechLane(unittest.TestCase):
    def test_with_switch_on_implementer_haiku_reviewer_sonnet(self):
        for size in ("S", "M", "L", None):
            with self.subTest(size=size):
                self.assertEqual(models.model_for("implementer", size, "mech", MECH_ON), "opus" if size is None else "haiku")
                self.assertEqual(models.model_for("reviewer", size, "mech", MECH_ON), "sonnet")

    def test_with_switch_off_it_counts_as_no_lane(self):
        for size, impl in (("S", "sonnet"), ("M", "opus"), ("L", "opus"), (None, "opus")):
            with self.subTest(size=size):
                self.assertEqual(models.model_for("implementer", size, "mech", OFF), impl)
                self.assertEqual(models.model_for("reviewer", size, "mech", OFF), "opus")
        self.assertEqual(models.model_for("implementer", "S", "mech"), "sonnet")   # Standard: Schalter aus

    def test_default_switches_are_off(self):
        self.assertEqual(models.SWITCHES, OFF)


class AlwaysOpus(unittest.TestCase):
    def test_planning_and_checking_roles(self):
        for role in ALWAYS_OPUS:
            for size in ("S", "M", "L", None):
                for lane, sw in ((None, OFF), ("fast", BOTH_ON), ("mech", BOTH_ON)):
                    with self.subTest(role=role, size=size, lane=lane):
                        self.assertEqual(models.model_for(role, size, lane, sw), "opus")


class InTable(unittest.TestCase):
    def test_known_and_own_roles(self):
        for role in ALWAYS_OPUS + ("implementer", "reviewer"):
            with self.subTest(role=role):
                self.assertTrue(models.in_table(role))
        for role in ("scout", "docs-reader", "Implementer", ""):
            with self.subTest(role=role):
                self.assertFalse(models.in_table(role))


class Refused(unittest.TestCase):
    def assert_refused(self, reason, *args):
        with self.assertRaises(ValueError) as cm:
            models.model_for(*args)
        self.assertEqual(str(cm.exception), reason)

    def test_unknown_role(self):
        self.assert_refused("Rolle 'docs-reader' steht nicht in der Modelltabelle", "docs-reader")
        self.assert_refused("Rolle 'debug' steht nicht in der Modelltabelle", "debug", "S")

    def test_unknown_size(self):
        self.assert_refused("ungültige Größe 's' (erlaubt: S, M, L)", "implementer", "s")
        self.assert_refused("ungültige Größe 'XL' (erlaubt: S, M, L)", "reviewer", "XL")

    def test_unknown_lane(self):
        self.assert_refused("ungültige Bahn 'lane:fast' (erlaubt: fast, mech)", "implementer", "S", "lane:fast")
        self.assert_refused("ungültige Bahn 'slow' (erlaubt: fast, mech)", "planner", None, "slow")

    def test_unknown_or_non_bool_switch(self):
        self.assert_refused("unbekannter Schalter 'mech' (bekannt: lane_mech, review_model_fast)",
                            "implementer", "S", "mech", {"mech": True})
        self.assert_refused("Schalter lane_mech ist nicht true/false: 'ja'",
                            "implementer", "S", "mech", {"lane_mech": "ja"})


class LaneOfLabels(unittest.TestCase):
    def test_lane_label(self):
        self.assertEqual(models.lane_of(["S", "lane:fast"]), "fast")
        self.assertEqual(models.lane_of(["lane:mech", "M"], MECH_ON), "mech")
        self.assertIsNone(models.lane_of(["S"]))
        self.assertIsNone(models.lane_of([]))

    def test_mech_label_counts_only_with_switch(self):
        self.assertIsNone(models.lane_of(["lane:mech"], OFF))
        self.assertIsNone(models.lane_of(["lane:mech"]))

    def test_unknown_lane_label_is_no_lane(self):
        self.assertIsNone(models.lane_of(["lane:slow", "lane:"]))

    def test_label_of_lane(self):
        self.assertEqual(models.lane_label("fast"), "lane:fast")
        self.assertEqual(models.lane_label("mech"), "lane:mech")

    def test_two_lane_labels_are_refused(self):
        with self.assertRaises(ValueError) as cm:
            models.lane_of(["lane:mech", "lane:fast"], MECH_ON)
        self.assertEqual(str(cm.exception), "mehrere Bahn-Labels: lane:fast, lane:mech")


if __name__ == "__main__":
    unittest.main()
