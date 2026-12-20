"""Exercise severe diagnostics independently of scoring optimism."""
import copy
import unittest
from test_engine import PROFILE, SNAP, RULE, REPO, URL
from engineering_maturity.score import score, compare
from engineering_maturity.report import dashboard, markdown


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.profile = copy.deepcopy(PROFILE)
        self.snapshot = copy.deepcopy(SNAP)
        self.repo = self.snapshot["repos"][REPO["name"]]

    def finding(self, cap=0):
        return {"id":"control-missing", "criterion":f"{REPO['name']}:test",
                "revisions":{REPO["name"]:REPO["sha"]}, "kind":"defect", "priority":"P1", "grade_cap":cap,
                "reviewer":"operator", "title":"Missing write guard", "observation":"The checked branch lacks the guard.",
                "impact":"The invariant can fail.", "action":"Enforce the guard.", "acceptance":"Fail before repair, pass after.",
                "evidence":[URL + "/blob/" + REPO["sha"] + "/src/main.py#L1"]}

    def test_missing_control_zero_and_unknown_not_defect(self):
        self.profile["rules"] = [dict(RULE, kind="ci", dimension="reliability")]
        self.repo["paths"].remove(".github/workflows/ci.yml")
        missing = score(self.profile, self.snapshot)
        self.assertEqual(missing["checks"][0]["level"], 0)
        self.assertEqual(missing["audit"]["findings"][0]["kind"], "control_gap")
        self.assertEqual(missing["axes"]["system"]["demonstrated_floor"], 0)
        self.assertEqual(missing["audit"]["axis_status"]["system"], "action_required")
        self.repo["tree_complete"] = False
        unknown = score(self.profile, self.snapshot)
        self.assertIsNone(unknown["checks"][0]["level"])
        self.assertFalse(unknown["audit"]["findings"])
        self.assertEqual(unknown["audit"]["investigations"][0]["priority"], "P1")
        self.assertEqual(unknown["audit"]["axis_status"]["system"], "verification_required")

    def test_ci_policy_drift_and_observed_failure(self):
        self.profile["rules"] = [dict(RULE, kind="ci")]
        self.repo["paths"] = [".github/workflows/other.yml"]
        result = score(self.profile,self.snapshot)
        self.assertFalse(result["audit"]["findings"])
        self.assertIn("Other workflows", result["audit"]["investigations"][0]["observation"])
        self.repo["paths"] = [".github/workflows/ci.yml"]
        self.repo["ci"] = {"ci.yml":[{"head_sha":REPO["sha"],"head_branch":"main","status":"completed","conclusion":"failure"}]}
        result = score(self.profile,self.snapshot)
        self.assertEqual(result["audit"]["findings"][0]["kind"], "verification_failure")
        self.assertNotIn("reviewed_defect", str(result["audit"]))

    def test_adverse_review_reduces_score_without_claiming_execution(self):
        before = score(self.profile, self.snapshot)
        self.snapshot["findings"] = [self.finding()]
        after = score(self.profile, self.snapshot)
        self.assertGreater(before["axes"]["system"]["score"], after["axes"]["system"]["score"])
        self.assertEqual(after["checks"][0]["level"], 0)
        self.assertEqual(after["checks"][0]["evidence_method"], "audit_finding")
        self.assertEqual(after["audit"]["findings"][0]["kind"], "reviewed_defect")
        self.assertEqual(compare(after,before)["changes"][0]["after"],0)
        for output in (dashboard(after),markdown(after)):
            self.assertIn("Acceptance:",output)
            self.assertIn("Missing write guard",output)
            self.assertIn("Grade cap: 0/5",output)

    def test_stale_or_unpinned_finding_never_changes_score(self):
        old = self.finding()
        old["revisions"][REPO["name"]] = "stale"
        missing_path = self.finding()
        missing_path["id"] = "missing"
        missing_path["evidence"] = [URL + "/blob/" + REPO["sha"] + "/imaginary.py"]
        self.snapshot["findings"] = [old, missing_path]
        r = score(self.profile,self.snapshot)
        self.assertEqual(r["checks"][0]["level"],1)
        self.assertEqual(len(r["audit"]["rejected_findings"]),2)

    def test_cap_never_awards_positive_credit(self):
        self.profile["rules"] = [dict(RULE,kind="review")]
        self.snapshot["findings"] = [self.finding(2)]
        result = score(self.profile,self.snapshot)
        self.assertIsNone(result["checks"][0]["level"])
        self.snapshot["findings"] = [self.finding(0)]
        result = score(self.profile,self.snapshot)
        self.assertEqual(result["checks"][0]["level"],0)
        self.assertEqual(result["axes"]["system"]["score"],0)

    def test_unverified_high_consequence_retained_regardless_of_points(self):
        self.profile["rules"] = [dict(RULE,id="high",kind="review",dimension="automation",weight=1),
                                 dict(RULE,id="low",axis="signal",kind="description",dimension="discoverability",weight=100)]
        result = score(self.profile,self.snapshot)
        self.assertEqual(result["audit"]["investigations"][0]["priority"],"P1")
        self.assertEqual(result["audit"]["improvements"][0]["priority"],"P3")
