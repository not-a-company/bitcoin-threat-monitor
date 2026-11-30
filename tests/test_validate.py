"""Run with: python3 -m unittest discover tests"""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import validate  # noqa: E402

RULES = json.loads((ROOT / "rules.json").read_text())
T = "2026-11-28T06:30:00Z"


def sample():
    """A full, valid day: nine readings, one run, one log entry per check."""
    steps = {"keys-cracked": (0, 117), "seal-broken": (0, 39), "early-coins": (0, None), "deadlines": (0, None),
             "software-bugs": (1, None), "rewritten-records": (0, 1), "old-software": (1, 36.0), "mining": (1, 3),
             "stronger-key": (3, None)}
    data = {"schema_version": 1, "updated_at": T, "readings": {}, "finds": {}, "history": {}, "log": [],
            "runs": [{"id": "2026-11-28", "started_at": T, "finished_at": "2026-11-28T06:41:00Z", "status": "completed",
                      "checks_done": 9, "sources_opened": 14}]}
    for check in RULES["checks"]:
        name = check["id"]
        step, figure = steps[name]
        score = check["ladder"][step]["score"]
        data["readings"][name] = {"figure": figure, "figure_text": "A figure in words", "step": step, "score": score,
                                  "summary": "A plain answer.", "read_at": T, "source_url": "https://example.org/source"}
        data["finds"][name] = {"date": "2026-11-28", "text": "What was found.", "source_url": "https://example.org/find",
                               "source_kind": "data"}
        data["history"][name] = [{"date": "2025-12-31", "score": score, "reconstructed": True},
                                 {"date": "2026-11-28", "score": score, "reconstructed": False}]
        data["log"].append({"id": f"2026-11-28-{name}", "at": T, "run": "2026-11-28", "check": name, "did": "Opened the source.",
                            "found": "Nothing new.", "source_url": "https://example.org/source", "score_before": score,
                            "score_after": score})
    return data


class RulesTest(unittest.TestCase):
    def test_the_published_rules_are_valid(self):
        self.assertEqual(validate.check_rules(RULES), [])

    def test_nine_checks_exactly(self):
        rules = copy.deepcopy(RULES)
        rules["checks"].pop()
        self.assertTrue(validate.check_rules(rules))

    def test_a_ladder_must_rise(self):
        rules = copy.deepcopy(RULES)
        rules["checks"][0]["ladder"][1]["score"] = 1
        self.assertTrue(validate.check_rules(rules))

    def test_every_number_ladder_covers_its_scale_without_gaps(self):
        probes = {"keys-cracked": [0, 129, 130, 199, 200, 255, 256, 400], "seal-broken": [0, 40, 41, 47, 48, 63, 64],
                  "rewritten-records": [0, 1, 2, 3, 5, 6, 40], "old-software": [0, 19.99, 20, 39.99, 40, 60, 100], "mining": [1, 2, 3, 4, 12]}
        by_id = {c["id"]: c for c in RULES["checks"]}
        for name, figures in probes.items():
            for figure in figures:
                self.assertIsNotNone(validate.step_for(by_id[name], figure), f"{name} has no rung for {figure}")


class DataTest(unittest.TestCase):
    def assert_refused(self, data, word):
        problems = validate.check_data(data, RULES)
        self.assertTrue(any(word in line for line in problems), problems)

    def test_the_empty_file_in_the_repository_is_valid(self):
        self.assertEqual(validate.check_data(json.loads((ROOT / "data.json").read_text()), RULES), [])

    def test_a_full_day_is_valid(self):
        self.assertEqual(validate.check_data(sample(), RULES), [])

    def test_a_score_outside_the_scale_is_refused(self):
        data = sample()
        data["readings"]["mining"]["score"] = 11
        self.assert_refused(data, "readings/mining")

    def test_a_score_its_rung_does_not_give_is_refused(self):
        data = sample()
        data["readings"]["mining"]["score"] = 1  # three pools is the rung that gives 4
        self.assert_refused(data, "the score must be the one its rung gives")

    def test_a_figure_that_lands_on_another_rung_is_refused(self):
        data = sample()
        data["readings"]["mining"]["figure"] = 2  # two pools belongs on the next rung
        self.assert_refused(data, "does not land on the rung")

    def rsa_broken(self, kind):
        data = sample()
        data["readings"]["keys-cracked"].update(step=4, score=9)
        data["history"]["keys-cracked"].append({"date": "2026-11-29", "score": 9, "reconstructed": False})
        data["finds"]["keys-cracked"]["source_kind"] = kind
        return data

    def test_a_confirmed_break_of_rsa_2048_scores_nine_whatever_the_key_record_is(self):
        self.assertEqual(RULES["checks"][0]["ladder"][4]["score"], 9)
        for kind in ("data", "peer_reviewed", "preprint", "official"):
            data = self.rsa_broken(kind)
            self.assertEqual(validate.check_data(data, RULES), [], kind)
        scores = [r["score"] for r in data["readings"].values()]
        self.assertEqual(validate.total(scores, RULES), 9.0)
        self.assertEqual(validate.band(9.0, RULES), "Severe")

    def test_a_rumor_never_moves_the_score(self):
        for kind in ("press", "other"):
            self.assertTrue(any("published proof" in p for p in validate.check_data(self.rsa_broken(kind), RULES)), kind)

    def test_a_reading_with_no_source_is_refused(self):
        data = sample()
        data["readings"]["keys-cracked"]["source_url"] = None
        self.assert_refused(data, "no source")

    def test_an_http_source_is_refused(self):
        data = sample()
        data["finds"]["keys-cracked"]["source_url"] = "http://example.org"
        self.assert_refused(data, "finds/keys-cracked")

    def test_addresses_are_checked_by_their_shape(self):
        for good in ("https://en.wikipedia.org/wiki/Barreto–Naehrig_curve", "https://example.org/search?q=a|b", "https://sub.example.co.uk:8443/p#x"):
            self.assertTrue(validate.is_url(good), good)
        for bad in ("https://[x]", "https://a:b", "https://localhost/x", "http://example.org", "https://exa mple.org", "javascript:alert(1)", None):
            self.assertFalse(validate.is_url(bad), bad)

    def test_markup_in_the_agents_words_is_refused(self):
        data = sample()
        data["log"][0]["found"] = "Nothing new. <script>alert(1)</script>"
        self.assert_refused(data, "plain words")

    def test_an_unknown_check_is_refused(self):
        data = sample()
        data["readings"]["price"] = data["readings"]["mining"]
        self.assert_refused(data, "no such check")

    def test_history_must_end_on_todays_score(self):
        data = sample()
        data["history"]["mining"][-1]["score"] = 7
        self.assert_refused(data, "newest point must match")

    def test_a_log_entry_needs_its_run(self):
        data = sample()
        data["log"][0]["run"] = "2026-11-27"
        self.assert_refused(data, "belongs to no run")

    def test_a_correction_must_name_another_entry(self):
        data = sample()
        data["log"][0]["corrects"] = "nothing"
        self.assert_refused(data, "corrects")

    def test_an_extra_top_level_key_is_refused(self):
        data = sample()
        data["notes"] = "hello"
        self.assertTrue(validate.check_data(data, RULES))


class PastTest(unittest.TestCase):
    def test_adding_a_day_is_fine(self):
        before, after = sample(), sample()
        after["runs"].append({"id": "2026-11-29", "started_at": "2026-11-29T06:30:00Z", "finished_at": "2026-11-29T06:40:00Z",
                              "status": "completed", "checks_done": 9, "sources_opened": 13})
        after["history"]["mining"].append({"date": "2026-11-29", "score": 4, "reconstructed": False})
        self.assertEqual(validate.check_past(after, before), [])

    def test_editing_a_past_log_entry_is_refused(self):
        before, after = sample(), sample()
        after["log"][0]["found"] = "Something else."
        self.assertTrue(validate.check_past(after, before))

    def test_removing_a_past_run_is_refused(self):
        before, after = sample(), sample()
        after["runs"] = []
        self.assertTrue(validate.check_past(after, before))

    def test_changing_a_past_score_is_refused(self):
        before, after = sample(), sample()
        after["history"]["mining"][0]["score"] = 1
        self.assertTrue(validate.check_past(after, before))


class TotalTest(unittest.TestCase):
    def test_the_total_is_the_average(self):
        self.assertEqual(validate.total([1, 1, 0, 1, 2, 0, 3, 4, 5], RULES), 1.9)

    def test_one_check_at_eight_sets_the_floor(self):
        self.assertEqual(validate.total([8, 0, 0, 0, 0, 0, 0, 0, 0], RULES), 8.0)
        self.assertEqual(validate.total([10, 1, 0, 1, 2, 0, 3, 4, 5], RULES), 10.0)

    def test_seven_does_not_set_a_floor(self):
        self.assertEqual(validate.total([7, 0, 0, 0, 0, 0, 0, 0, 0], RULES), 0.8)

    def test_the_bands_start_where_the_rules_say(self):
        self.assertEqual([validate.band(v, RULES) for v in (0, 2.9, 3, 4.9, 5, 7.9, 8, 10)],
                         ["Low", "Low", "Moderate", "Moderate", "High", "High", "Severe", "Severe"])


if __name__ == "__main__":
    unittest.main()
