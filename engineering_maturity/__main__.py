"""Capture once; evaluate and compare locally, without network on replay."""
import argparse
import json
from pathlib import Path
from .collect import capture
from .report import dashboard, markdown, score_text
from .score import compare, score, validate_profile
from .maturity import review_queue


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True, help="JSON assessment profile")
    parser.add_argument("--snapshot", help="Replay previously captured evidence without GitHub")
    parser.add_argument("--reviews", help="JSON operator review ledger; pinned to captured revisions")
    parser.add_argument("--findings", help="Local revision-bound operator findings ledger; supported defects cap grades")
    parser.add_argument("--previous", help="Previous report.json for comparison")
    parser.add_argument("--out", default="reports/latest", help="New output directory (must not exist)")
    args = parser.parse_args(argv)
    profile = read(args.profile)
    validate_profile(profile)
    snapshot = read(args.snapshot) if args.snapshot else capture(profile)
    if args.reviews:
        snapshot["reviews"] = read(args.reviews)
    if args.findings:
        snapshot["findings"] = read(args.findings)
    report = score(profile, snapshot)
    if args.previous:
        report["comparison"] = compare(report, read(args.previous))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=False)
    write(out / "snapshot.json", snapshot)
    write(out / "report.json", report)
    write(out / "review-queue.json", review_queue(report, snapshot.get("reviews", {})))
    (out / "report.md").write_text(markdown(report), encoding="utf-8")
    (out / "index.html").write_text(dashboard(report), encoding="utf-8")
    for axis, s in report["axes"].items():
        print(f"{axis.title()}: {score_text(s)}")
    print("Audit: " + " · ".join(f"{len(report['audit'][k])} {k}" for k in ("findings", "investigations", "improvements")))
    print(f"Report: {out / 'index.html'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
