#!/usr/bin/env python3
"""Validate Lab 3 - cryptography evidence (03-cryptography/crypto_evidence.md).

Run from the repository root. Standard library only. Deterministic. Fictional data.

  python labs/resources/lab03/check_lab03.py
  python labs/resources/lab03/check_lab03.py labs/work/northstar-security-pack/03-cryptography

Recomputes the facts from the synthetic files in labs/resources/lab03 (file hashes, the
manifest HMAC and toy signature, shared passwords, certificate properties) and checks that
crypto_evidence.md records them, plus the encryption-level table, transport encryption,
key management and obfuscation sections and the Lab 3 row in the pack README.md index.
Exit code 0 = PASS, 1 = FAIL. Failures name the problem, not the answer.
"""
import argparse
import csv
import hashlib
import hmac
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PT = os.path.join(HERE, "price_transfer")
DEFAULT_FOLDER = os.path.join("labs", "work", "northstar-security-pack", "03-cryptography")
SECTIONS = ["## 1. Price-file integrity", "## 2. HMAC and digital signature", "## 3. Salting", "## 4. Certificates",
            "## 5. Encryption levels", "## 6. Transport encryption", "## 7. Key management and obfuscation"]
LEVELS = {"full-disk", "full disk", "partition", "volume", "file", "database", "record"}
DATA_SETS = [("staff laptops", r"laptop"), ("employee records on FS01", r"FS01"),
             ("customer accounts database", r"customer"), ("backups", r"backup"),
             ("supplier and pricing data on ERPDB01", r"ERPDB01")]
TOOLS = r"\b(TPM|HSM|KMS|secure enclave|enclave)\b"


def sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def section(text, heading):
    if heading not in text:
        return ""
    return text.split(heading, 1)[1].split("\n## ", 1)[0]


def table_rows(block):
    rows = []
    for line in block.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if all(re.fullmatch(r":?-{3,}:?", c) for c in cells if c):
            continue
        rows.append(cells)
    return rows[1:] if rows else []


def field(block, label):
    m = re.search(rf"^\s*[-*]?\s*{re.escape(label)}\s*:\s*(.+)$", block, re.M | re.I)
    return m.group(1).strip().strip("`") if m else ""


def manifest_valid(path):
    with open(path, encoding="utf-8") as fh:
        man = json.load(fh)
    body = json.dumps({k: man[k] for k in ("transfer", "transfer_date", "files")},
                      sort_keys=True, separators=(",", ":")).encode()
    with open(os.path.join(PT, "transfer_hmac.key"), encoding="utf-8") as fh:
        key = bytes.fromhex(fh.read().strip())
    with open(os.path.join(PT, man["signing_key"]), encoding="utf-8") as fh:
        pub = json.load(fh)
    h = int.from_bytes(hashlib.sha256(body).digest(), "big")
    sig_ok = pow(int(man.get("signature", "0"), 16), int(pub["e"]), int(pub["n"], 16)) == h
    return hmac.compare_digest(hmac.new(key, body, hashlib.sha256).hexdigest(), man.get("hmac_sha256", "")) and sig_ok, man


def readme_check(folder, lab, slug):
    readme = os.path.join(os.path.dirname(os.path.abspath(folder)), "README.md")
    text = open(readme, encoding="utf-8").read() if os.path.exists(readme) else ""
    if "<!-- INDEX:START -->" not in text:
        return True, ""
    ok = re.search(rf"^\| {lab} \| {re.escape(slug)} \|", text, re.M) is not None
    return ok, f"run pack_index.py add --lab {lab} --folder {slug} ..."


def main():
    ap = argparse.ArgumentParser(description="Validate the Lab 3 cryptography evidence.")
    ap.add_argument("folder", nargs="?", default=None, help="the 03-cryptography folder")
    ap.add_argument("--pack", default=None, help="pack folder; checks PACK/03-cryptography")
    args = ap.parse_args()
    folder = args.folder or (os.path.join(args.pack, "03-cryptography") if args.pack else DEFAULT_FOLDER)
    if not os.path.isdir(folder):
        sys.exit(f"ERROR: {folder} not found. Run: python labs/resources/lab03/crypto_tool.py init")
    path = os.path.join(folder, "crypto_evidence.md")
    text = open(path, encoding="utf-8").read() if os.path.exists(path) else ""

    # ---- facts recomputed from the synthetic resources
    manifests = sorted(f for f in os.listdir(PT) if f.endswith(".json") and f.startswith("price_manifest"))
    genuine = [m for m in manifests if manifest_valid(os.path.join(PT, m))[0]]
    _, gman = manifest_valid(os.path.join(PT, genuine[0]))
    expected = {f["name"]: f["sha256"] for f in gman["files"]}
    tampered = {n: (h, sha256(os.path.join(PT, "received", n))) for n, h in expected.items()
                if sha256(os.path.join(PT, "received", n)) != h}
    with open(os.path.join(HERE, "staff_password_sample.csv"), encoding="utf-8", newline="") as fh:
        pw = list(csv.DictReader(fh))
    shared = {r["user_id"] for r in pw if sum(1 for o in pw if o["password"] == r["password"]) > 1}
    certs = {}
    for f in os.listdir(os.path.join(HERE, "certificates")):
        if f.endswith("_certificate.json"):
            with open(os.path.join(HERE, "certificates", f), encoding="utf-8") as fh:
                certs[f] = json.load(fh)
    self_signed = {f for f, c in certs.items() if c["subject_cn"] == c["issuer_cn"]}
    wildcard = {f for f, c in certs.items() if c["subject_cn"].startswith("*.")}

    results = []

    def check(name, ok, why=""):
        results.append((name, bool(ok), why))

    check("crypto_evidence.md exists", bool(text), "run crypto_tool.py init")
    for h in SECTIONS:
        check(f"section '{h[3:]}' present", h in text, "restore the heading from the template")
    check("no TODO placeholders remain", text and "TODO" not in text, f"{text.count('TODO')} TODO(s) left")

    s1 = section(text, SECTIONS[0])
    named = {n for n in re.findall(r"prices_\w+\.csv", field(s1, "Tampered file"))}
    check("Tampered file names the received file that fails its integrity check", named == set(tampered),
          "compare every received file with the genuine manifest")
    hashes = set(re.findall(r"\b[0-9a-f]{64}\b", s1.lower()))
    check("section 1 records the expected and actual SHA-256 of that file",
          tampered and all(a in hashes and b in hashes for a, b in tampered.values()), "copy both digests exactly")
    check("section 1 explains why MD5 or SHA-1 is unsuitable", re.search(r"\bMD5\b|SHA-?1\b", s1, re.I)
          and re.search(r"collision", s1, re.I), "name the weak algorithm and the property it lost")

    s2 = section(text, SECTIONS[1])
    gm = set(re.findall(r"price_manifest\w*\.json", field(s2, "Genuine manifest")))
    check("Genuine manifest names the manifest whose HMAC and signature both verify", gm == set(genuine),
          "run verify-manifest on every manifest")
    check("section 2 contrasts HMAC with the digital signature on non-repudiation",
          re.search(r"HMAC", s2) and re.search(r"non-?repudiation", s2, re.I) and re.search(r"private key", s2, re.I),
          "who holds which key?")
    check("section 2 has at least 60 words", len(s2.split()) >= 60, f"{len(s2.split())} words")

    s3 = section(text, SECTIONS[2])
    users = set(re.findall(r"\bU\d\d\b", field(s3, "Shared-password users")))
    check("Shared-password users lists exactly the users with identical unsalted hashes", users == shared,
          "re-read the unsalted list from salt-demo")
    check("section 3 explains what salting defeats", re.search(r"rainbow|precomput", s3, re.I),
          "which attack does a per-user salt break?")

    s4 = section(text, SECTIONS[3])
    ss = set(re.findall(r"\w+_certificate\.json", field(s4, "Self-signed")))
    wc = set(re.findall(r"\w+_certificate\.json", field(s4, "Wildcard")))
    check("Self-signed names the self-signed certificate file", ss == self_signed, "check issuer against subject")
    check("Wildcard names the wildcard certificate file", wc == wildcard, "check the subject name")
    check("section 4 flags the weak key length or signature hash", re.search(r"\b1024\b|sha-?1", s4, re.I),
          "compare key sizes and signature algorithms")
    check("section 4 covers the root of trust and revocation (CRL or OCSP)",
          re.search(r"\broot\b", s4, re.I) and re.search(r"\bOCSP\b|\bCRL\b", s4), "how is trust and revocation checked?")
    check("section 4 recommends a replacement through a CSR", re.search(r"\bCSR\b|certificate signing request", s4, re.I),
          "how is a new certificate requested?")

    rows = [r for r in table_rows(section(text, SECTIONS[4])) if len(r) >= 5]
    found = {name: next((r for r in rows if re.search(rx, r[0], re.I)), None) for name, rx in DATA_SETS}
    missing = [n for n, r in found.items() if r is None]
    check("encryption table covers the five required data sets", not missing, "missing: " + ", ".join(missing))
    bad_level = [r[0] for r in rows if r[1].strip().lower() not in LEVELS]
    check("every level is one of the six SY0-801 encryption levels", rows and not bad_level, ", ".join(bad_level[:4]))
    lap = found.get("staff laptops")
    check("the laptop level protects a lost or stolen device", lap and lap[1].lower() in {"full-disk", "full disk"},
          "which level covers the whole drive?")
    cust = found.get("customer accounts database")
    check("the customer accounts level fits a managed database", cust and cust[1].lower() in {"database", "record"},
          "which levels apply inside a database?")
    check("at-rest algorithms are symmetric (AES)", rows and all(re.search(r"\bAES\b", r[2]) for r in rows),
          "bulk data at rest uses a symmetric cipher")
    check("key lengths are valid AES key sizes", rows and all(re.sub(r"\D", "", r[3]) in {"128", "192", "256"} for r in rows),
          "AES keys are 128, 192 or 256 bits")
    check("every key holder names a key management tool", rows and all(re.search(TOOLS, r[4], re.I) for r in rows),
          "where does each key live?")

    s6 = section(text, SECTIONS[5])
    check("section 6 names TLS and IPSec for the right flows", re.search(r"\bTLS\b", s6) and re.search(r"IPSec", s6, re.I),
          "web/API and site-to-site flows")
    check("section 6 explains key exchange", re.search(r"key exchange|Diffie-Hellman|ECDHE", s6, re.I),
          "how are session keys agreed?")

    s7 = section(text, SECTIONS[6])
    check("section 7 names at least two key management tools", len({t.lower() for t in re.findall(TOOLS, s7, re.I)}) >= 2,
          "TPM, HSM, KMS or secure enclave")
    check("section 7 explains key escrow", re.search(r"escrow", s7, re.I), "where would a recovery copy live?")
    check("section 7 covers obfuscation, including tokenisation", re.search(r"token", s7, re.I)
          and re.search(r"mask|steganograph", s7, re.I), "how does Northstar handle card data and display fields?")

    ok, why = readme_check(folder, 3, "03-cryptography")
    check("pack README.md index has a Lab 3 row", ok, why)

    fails = 0
    for name, ok, why in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}" + ("" if ok or not why else f"  -> {why}"))
        fails += 0 if ok else 1
    print(f"RESULT: {'PASS' if fails == 0 else 'FAIL'} - {fails} failure(s) in {len(results)} checks")
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
