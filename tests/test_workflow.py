import copy
import unittest
from test_engine import PROFILE, SNAP, RULE, REPO, URL
from engineering_maturity.workflow import analyze
from engineering_maturity.rules import ci_check
from engineering_maturity.score import score, validate_profile
from engineering_maturity.collect import capture_repo, CollectionError
import base64

HEAD_RUN = {"head_sha": REPO["sha"], "head_branch": "main", "status": "completed", "conclusion": "success", "html_url": URL + "/actions/runs/9"}


def wf(body, on="on:\n  push:\n  pull_request:\n"):
    return on + "jobs:\n  build:\n    runs-on: ubuntu-latest\n    steps:\n" + body


class AnalyzerTests(unittest.TestCase):
    def test_recognises_real_verification_forms(self):
        text = wf("      - uses: actions/checkout@v4\n      - run: npm ci\n      - run: |\n          npm --prefix client test -- --run\n          node --test\n      - name: py\n        run: python -m unittest discover -s tests\n")
        found = analyze(text)
        self.assertEqual(found["verification"], ["npm --prefix client test -- --run", "node --test", "python -m unittest discover -s tests"])
        self.assertEqual(found["ignored"], [])
        self.assertEqual(found["triggers"], ["push", "pull_request"])

    def test_deploy_only_workflow_verifies_nothing(self):
        found = analyze(wf("      - uses: actions/checkout@v4\n      - run: npm ci\n      - run: npm run build\n      - uses: actions/deploy-pages@v4\n", "on:\n  push:\n    branches: [main]\n"))
        self.assertEqual(found["verification"], [])
        self.assertEqual(found["ignored"], [])

    def test_swallowed_or_disabled_verification_is_ignored_not_credited(self):
        text = wf("      - run: pytest || true\n      - name: lint\n        run: ruff check .\n        continue-on-error: true\n      - run: node --test\n        if: false\n")
        found = analyze(text)
        self.assertEqual(found["verification"], [])
        self.assertEqual([i["reason"] for i in found["ignored"]],
                         ["failure is swallowed (|| true)", "step has continue-on-error: true", "step is disabled with if: false"])

    def test_one_swallowed_does_not_hide_a_real_gate_nor_the_reverse(self):
        found = analyze(wf("      - run: ruff check . || true\n      - run: pytest\n"))
        self.assertEqual(found["verification"], ["pytest"]); self.assertEqual(len(found["ignored"]), 1)

    def test_sibling_step_flag_does_not_leak_to_neighbour(self):
        found = analyze(wf("      - run: echo hi\n        continue-on-error: true\n      - run: pytest\n"))
        self.assertEqual(found["verification"], ["pytest"])

    def test_triggers_and_path_filters(self):
        self.assertEqual(analyze(wf("      - run: pytest\n", "on: push\n"))["triggers"], ["push"])
        found = analyze(wf("      - run: pytest\n", "on:\n  push:\n    paths:\n      - 'src/**'\n"))
        self.assertTrue(found["path_filtered"]); self.assertEqual(found["triggers"], ["push"])
        self.assertEqual(analyze(wf("      - run: pytest\n", "on:\n  workflow_dispatch:\n"))["triggers"], ["workflow_dispatch"])

    def test_declared_pattern_extends_recognition_literally(self):
        text = wf("      - run: ./scripts/ci.sh\n")
        self.assertEqual(analyze(text)["verification"], [])
        self.assertEqual(analyze(text, ["scripts/ci.sh"])["verification"], ["./scripts/ci.sh"])


class CiDefinitionTests(unittest.TestCase):
    def repo(self, text):
        r = dict(REPO, ci={"ci.yml": [dict(HEAD_RUN)]}, workflows={} if text is None else {"ci.yml": text})
        return r

    def test_green_run_without_captured_definition_is_unknown(self):
        self.assertEqual(ci_check(self.repo(None), ["ci.yml"])["status"], "unknown")

    def test_green_deploy_workflow_gets_no_credit(self):
        r = ci_check(self.repo(wf("      - run: npm run build\n")), ["ci.yml"])
        self.assertEqual(r["status"], "unknown"); self.assertIn("no recognised", r["detail"])

    def test_swallowed_tests_are_a_gap_and_a_control_gap_finding(self):
        text = wf("      - run: pytest || true\n")
        self.assertEqual(ci_check(self.repo(text), ["ci.yml"])["status"], "gap")
        p = copy.deepcopy(PROFILE); p["rules"] = [dict(RULE, kind="ci", dimension="reliability")]
        s = copy.deepcopy(SNAP); s["repos"][REPO["name"]] = self.repo(text)
        r = score(p, s)
        self.assertEqual(r["checks"][0]["level"], 0)
        self.assertEqual(r["audit"]["findings"][0]["kind"], "control_gap")
        self.assertIn("swallowed", r["audit"]["findings"][0]["observation"])

    def test_declared_pattern_restores_credit_and_is_validated(self):
        text = wf("      - run: ./scripts/ci.sh\n")
        self.assertEqual(ci_check(self.repo(text), ["ci.yml"], ["scripts/ci.sh"])["status"], "pass")
        p = copy.deepcopy(PROFILE); p["repositories"][0]["verification_patterns"] = ["x"]
        with self.assertRaises(ValueError): validate_profile(p)

    def test_path_filter_hint_in_no_run_investigation(self):
        old = dict(HEAD_RUN, head_sha="old")
        text = wf("      - run: pytest\n", "on:\n  push:\n    paths: ['src/**']\n")
        p = copy.deepcopy(PROFILE); p["rules"] = [dict(RULE, kind="ci", dimension="reliability")]
        s = copy.deepcopy(SNAP); s["repos"][REPO["name"]] = dict(self.repo(text), ci={"ci.yml": [old]})
        r = score(p, s)
        self.assertEqual(r["checks"][0]["level"], 0)
        self.assertIn("path filters", r["audit"]["investigations"][0]["observation"])
        s["repos"][REPO["name"]]["workflows"]["ci.yml"] = wf("      - run: pytest\n", "on:\n  pull_request:\n  workflow_dispatch:\n")
        r = score(p, s)
        self.assertEqual(r["checks"][0]["level"], 0)
        self.assertIn("no push trigger", r["audit"]["investigations"][0]["observation"])


class CaptureTests(unittest.TestCase):
    def test_definition_captured_at_pinned_sha_and_failure_kept_separate(self):
        calls = []
        def api(path):
            calls.append(path)
            if path.endswith("demo"): return {"private": False, "visibility": "public", "default_branch": "main", "html_url": URL}
            if "commits/main" in path: return {"sha": REPO["sha"], "commit": {"tree": {"sha": "b" * 40}}}
            if "git/trees" in path: return {"truncated": False, "tree": [{"path": ".github/workflows/ci.yml", "type": "blob"}, {"path": ".github/workflows/x.yml", "type": "blob"}]}
            if "workflows/ci.yml/runs" in path: return {"workflow_runs": []}
            if "contents/.github/workflows/ci.yml" in path: return {"content": base64.b64encode(b"run: pytest").decode()}
            if "workflows/x.yml/runs" in path: return {"workflow_runs": []}
            if "contents/.github/workflows/x.yml" in path: raise CollectionError("HTTPError")
            raise AssertionError(path)
        d = capture_repo({"name": "example/demo", "quality_workflows": ["ci.yml", "x.yml"]}, api)
        self.assertEqual(d["workflows"], {"ci.yml": "run: pytest"})
        self.assertIn("workflow:x.yml", d["errors"])
        self.assertTrue(any(f"contents/.github/workflows/ci.yml?ref={REPO['sha']}" in c for c in calls))


if __name__ == "__main__":
    unittest.main()
