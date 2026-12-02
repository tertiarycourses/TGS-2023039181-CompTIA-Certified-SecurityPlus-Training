#!/usr/bin/env python3
"""Lab 3 helper - hashing, HMAC, digital signatures, salting and certificate checks.

Run from the repository root. Standard library only (hashlib, hmac, secrets). No network.
All files are synthetic. The RSA here is a TOY (no padding, small keys) to show the idea of
sign-with-private / verify-with-public - never use it for anything real.

  python labs/resources/lab03/crypto_tool.py init
  python labs/resources/lab03/crypto_tool.py hash FILE [--algo sha256|sha1|md5|sha3_256|sha512]
  python labs/resources/lab03/crypto_tool.py compare
  python labs/resources/lab03/crypto_tool.py verify-manifest MANIFEST [--files DIR]
  python labs/resources/lab03/crypto_tool.py salt-demo [--deterministic]
  python labs/resources/lab03/crypto_tool.py sign-demo "some text"
  python labs/resources/lab03/crypto_tool.py cert-check CERT_JSON [--on YYYY-MM-DD]
"""
import argparse
import csv
import datetime as dt
import hashlib
import hmac
import json
import os
import secrets
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PT = os.path.join(HERE, "price_transfer")
DEFAULT_PACK = os.path.join("labs", "work", "northstar-security-pack")
SIGNED_FIELDS = ("transfer", "transfer_date", "files")


def digest(path, algo="sha256"):
    h = hashlib.new(algo)
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical(manifest):
    payload = {k: manifest[k] for k in SIGNED_FIELDS}
    return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()


def cmd_init(args):
    if not os.path.exists(os.path.join(args.pack, "README.md")):
        sys.exit("ERROR: pack not found. Run Lab 1 step 1 first: python labs/resources/lab01/pack_index.py init")
    folder = os.path.join(args.pack, "03-cryptography")
    os.makedirs(folder, exist_ok=True)
    target = os.path.join(folder, "crypto_evidence.md")
    if os.path.exists(target):
        print(f"No changes  : {os.path.normpath(target)} already exists (nothing overwritten).")
    else:
        shutil.copyfile(os.path.join(HERE, "crypto_evidence_template.md"), target)
        print(f"CREATED     : {os.path.normpath(target)}")
    return 0


def cmd_hash(args):
    print(f"{args.algo:<9} {digest(args.file, args.algo)}  {args.file}")
    if args.algo in ("md5", "sha1"):
        print(f"WARNING   {args.algo} has practical collision attacks - do not use it for integrity decisions.")
    return 0


def cmd_compare(args):
    out_dir, in_dir = os.path.join(PT, "outbound"), os.path.join(PT, "received")
    print("Comparing LEGACY01 outbound files with the copies received at the stores (SHA-256)\n")
    for name in sorted(os.listdir(out_dir)):
        a = digest(os.path.join(out_dir, name))
        b = digest(os.path.join(in_dir, name)) if os.path.exists(os.path.join(in_dir, name)) else "missing"
        print(f"{name}\n  sent     {a}\n  received {b}\n  -> {'MATCH' if a == b else 'MISMATCH'}\n")
    return 0


def cmd_verify(args):
    with open(args.manifest, encoding="utf-8") as fh:
        man = json.load(fh)
    body = canonical(man)
    key_path = os.path.join(os.path.dirname(os.path.abspath(args.manifest)), "transfer_hmac.key")
    with open(key_path, encoding="utf-8") as fh:
        key = bytes.fromhex(fh.read().strip())
    tag = hmac.new(key, body, hashlib.sha256).hexdigest()
    hmac_ok = hmac.compare_digest(tag, man.get("hmac_sha256", ""))
    with open(os.path.join(os.path.dirname(os.path.abspath(args.manifest)), man["signing_key"]), encoding="utf-8") as fh:
        pub = json.load(fh)
    n, e = int(pub["n"], 16), int(pub["e"])
    h = int.from_bytes(hashlib.sha256(body).digest(), "big")
    sig_ok = pow(int(man.get("signature", "0"), 16), e, n) == h
    print(f"Manifest           : {args.manifest}")
    if man.get("note"):
        print(f"Note in manifest   : {man['note']}")
    print(f"HMAC-SHA256        : {'VALID' if hmac_ok else 'INVALID'} (shared key transfer_hmac.key)")
    print(f"Digital signature  : {'VALID' if sig_ok else 'INVALID'} (public key {pub['key_id']})")
    files_dir = args.files or os.path.join(PT, "received")
    print(f"\nFile hashes listed in the manifest vs files in {files_dir}:")
    for f in man["files"]:
        p = os.path.join(files_dir, f["name"])
        actual = digest(p) if os.path.exists(p) else "missing"
        print(f"  {f['name']}\n    manifest {f['sha256']}\n    actual   {actual}\n    -> {'MATCH' if actual == f['sha256'] else 'MISMATCH'}")
    return 0


def cmd_salt(args):
    with open(os.path.join(HERE, "staff_password_sample.csv"), encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    print("Synthetic passwords only. Unsalted SHA-256 (what NOT to store):")
    for r in rows:
        print(f"  {r['user_id']}  {hashlib.sha256(r['password'].encode()).hexdigest()}")
    print("\nSalted PBKDF2-HMAC-SHA256, 16-byte salt per user, 100000 iterations (what to store):")
    for r in rows:
        if args.deterministic:
            salt = hashlib.sha256(("lab03-salt-" + r["user_id"]).encode()).digest()[:16]
        else:
            salt = secrets.token_bytes(16)
        dk = hashlib.pbkdf2_hmac("sha256", r["password"].encode(), salt, 100000)
        print(f"  {r['user_id']}  salt={salt.hex()}  hash={dk.hex()}")
    print("\nCompare the two lists: which users share an unsalted hash, and do they still match once salted?")
    return 0


def cmd_sign_demo(args):
    with open(os.path.join(HERE, "toy_rsa_demo_keypair.json"), encoding="utf-8") as fh:
        k = json.load(fh)
    n, e, d = int(k["n"], 16), int(k["e"]), int(k["d"], 16)
    msg = args.text.encode()
    h = int.from_bytes(hashlib.sha256(msg).digest(), "big")
    sig = pow(h, d, n)
    print(f"Message            : {args.text!r}")
    print(f"SHA-256            : {format(h, '064x')}")
    print(f"Signature (private): {format(sig, 'x')[:64]}...")
    print(f"Verify (public)    : {'VALID' if pow(sig, e, n) == h else 'INVALID'}")
    tampered = msg + b"."
    th = int.from_bytes(hashlib.sha256(tampered).digest(), "big")
    print(f"Verify after adding one character to the message: {'VALID' if pow(sig, e, n) == th else 'INVALID'}")
    print("Toy RSA without padding - for learning only.")
    return 0


def cmd_cert(args):
    with open(args.cert, encoding="utf-8") as fh:
        c = json.load(fh)
    with open(os.path.join(HERE, "certificates", "trust_store.json"), encoding="utf-8") as fh:
        roots = set(json.load(fh)["trusted_roots"])
    on = dt.date.fromisoformat(args.on)
    nb, na = dt.date.fromisoformat(c["not_before"]), dt.date.fromisoformat(c["not_after"])
    self_signed = c["subject_cn"] == c["issuer_cn"]
    print(f"Certificate        : {os.path.basename(args.cert)}")
    print(f"Subject / issuer   : {c['subject_cn']}  /  {c['issuer_cn']}")
    print(f"Self-signed        : {'yes' if self_signed else 'no'}")
    print(f"Wildcard           : {'yes' if c['subject_cn'].startswith('*.') else 'no'}  SANs: {', '.join(c['subject_alt_names']) or 'none'}")
    print(f"Key                : {c['public_key_algorithm']} {c['key_bits']}-bit"
          + ("  <- below the 2048-bit minimum" if c["public_key_algorithm"] == "RSA" and c["key_bits"] < 2048 else ""))
    print(f"Signature algorithm: {c['signature_algorithm']}" + ("  <- SHA-1 is deprecated" if "sha1" in c["signature_algorithm"].lower() else ""))
    state = "not yet valid" if on < nb else ("EXPIRED" if on > na else "valid")
    print(f"Validity on {on}: {state} ({c['not_before']} to {c['not_after']})")
    print(f"Chain              : {' -> '.join(c['chain'])}")
    print(f"Chains to a trusted root: {'yes' if c['chain'][-1] in roots and not self_signed else 'no'}")
    print(f"Revocation         : CRL {c['crl_distribution_point'] or 'none'}; OCSP {c['ocsp_url'] or 'none'} "
          f"(status: {c['ocsp_status']}, stapling: {'yes' if c['ocsp_stapling'] else 'no'})")
    print(f"Used by            : {', '.join(c['used_by'])}")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Lab 3 cryptography helper (synthetic data, standard library).")
    ap.add_argument("--pack", default=DEFAULT_PACK, help="pack folder (default: %(default)s)")
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("init", help="copy the evidence template into 03-cryptography/")
    p = sub.add_parser("hash", help="hash one file")
    p.add_argument("file")
    p.add_argument("--algo", default="sha256", choices=["sha256", "sha1", "md5", "sha3_256", "sha512"])
    sub.add_parser("compare", help="compare outbound and received price files by SHA-256")
    p = sub.add_parser("verify-manifest", help="check a manifest's HMAC, signature and file hashes")
    p.add_argument("manifest")
    p.add_argument("--files", default=None, help="folder of files to check (default: received/)")
    p = sub.add_parser("salt-demo", help="unsalted vs salted password hashes")
    p.add_argument("--deterministic", action="store_true", help="derive fixed salts so output repeats")
    p = sub.add_parser("sign-demo", help="toy sign/verify round trip with the demo key pair")
    p.add_argument("text")
    p = sub.add_parser("cert-check", help="summarise a synthetic certificate details file")
    p.add_argument("cert")
    p.add_argument("--on", default="2026-11-19", help="date to test validity against (default: %(default)s)")
    args = ap.parse_args()
    return {"init": cmd_init, "hash": cmd_hash, "compare": cmd_compare, "verify-manifest": cmd_verify,
            "salt-demo": cmd_salt, "sign-demo": cmd_sign_demo, "cert-check": cmd_cert}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
