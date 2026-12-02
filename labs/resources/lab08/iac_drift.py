#!/usr/bin/env python3
"""Compare Northstar's IaC desired state with the cloud console export (Lab 8).

Run from the repository root. Standard library only. Deterministic. Fictional data.

  python labs/resources/lab08/iac_drift.py

Reads iac_template.json (what version control says should exist) and
console_export.json (what is actually deployed) from this folder and prints
every drift finding with a stable ID (DR-01, DR-02, ...):

  changed    a property differs from the template
  missing    a resource in the template is not deployed
  unmanaged  a deployed resource is not in any template (made by hand)

Exit code 0 when no drift is found, 2 when drift exists.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as fh:
        return json.load(fh)["resources"]


def find_drift():
    """Return a list of drift findings, each a dict with a stable id."""
    desired, actual = load("iac_template.json"), load("console_export.json")
    findings = []
    for rid in sorted(set(desired) | set(actual)):
        if rid not in actual:
            findings.append(dict(resource=rid, prop="(resource)", kind="missing",
                                 expected="defined in template", actual="not deployed"))
            continue
        if rid not in desired:
            findings.append(dict(resource=rid, prop="(resource)", kind="unmanaged",
                                 expected="not in any template", actual=f"deployed, type {actual[rid].get('type')}"))
            continue
        for prop in sorted(set(desired[rid]) | set(actual[rid])):
            want, have = desired[rid].get(prop), actual[rid].get(prop)
            if want != have:
                findings.append(dict(resource=rid, prop=prop, kind="changed",
                                     expected=json.dumps(want), actual=json.dumps(have)))
    for n, f in enumerate(findings, 1):
        f["id"] = f"DR-{n:02d}"
    return findings


def main():
    findings = find_drift()
    print("IaC drift check - tenancy northstar-prod (fictional)")
    print(f"{'ID':<6} {'KIND':<10} {'RESOURCE':<15} {'PROPERTY':<22} EXPECTED -> ACTUAL")
    for f in findings:
        print(f"{f['id']:<6} {f['kind']:<10} {f['resource']:<15} {f['prop']:<22} {f['expected']} -> {f['actual']}")
    print(f"\n{len(findings)} drift finding(s). Each one bypassed code review. For each, decide: revert by "
          "redeploying the template, or update the template through change management and redeploy.")
    return 2 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
