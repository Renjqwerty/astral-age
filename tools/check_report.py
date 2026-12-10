"""Print a makefun check report (--json) compactly.

usage: python tools/check_report.py check-report.json
"""
import json
import sys

r = json.load(open(sys.argv[1], encoding="utf-8"))
print("ok:", r.get("ok"), " failed:", r.get("failed"))
for c in r.get("checks", []):
    reason = (c.get("reason") or "").replace("\n", " ")
    print("%-5s %-28s %s" % (c["status"], c["check"], reason[:130]))
    if c["status"] == "fail" and c.get("fix"):
        print("      fix:", (c["fix"] or "").replace("\n", " ")[:200])
for n in r.get("notes", []) or []:
    print("note:", str(n)[:220])
