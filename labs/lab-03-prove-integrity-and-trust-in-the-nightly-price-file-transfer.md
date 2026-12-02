# Lab 3 — Prove Integrity and Trust in the Nightly Price-File Transfer

- **Course:** CompTIA Security+ Certification (SY0-801 V8)
- **Version:** v4.0 (30 November 2026)
- **Topic 1:** General Security Concepts
- **Maps to:** SY0-801 objective 1.3: apply hashing algorithms, HMAC, digital signatures, salting, PKI and certificates (self-signed, third-party, wildcard, CSR, CRL and OCSP), encryption levels, transport encryption, key exchange, key management tools and obfuscation to Northstar's data
- **Tools:** Python 3.10+ standard library (hashlib, hmac, secrets), labs/resources/lab03 (crypto_tool.py, check_lab03.py, synthetic files)

**Duration:** 45 minutes

---

> **Lab Simulator - try it first.** [A Hash Anyone Can Recompute: Protecting the Price-File Manifest](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=3) (SY0-801 objective 1.3). Answer the exam-style question, press **Simulate it** to watch the trap, then **Proceed** to the fix. It runs in your browser; nothing to install.

## Goal

crypto_evidence.md proving which price file was tampered with and which manifest is genuine, with salting, certificate, encryption-level and key-management decisions, and check_lab03.py reporting RESULT: PASS.

## What You Will Do

Every night the store-pricing application on LEGACY01 sends price files to the stores. This morning a store reported a TV priced at a tenth of its value, and a 'corrected' manifest arrived by email. Using Python hashlib, hmac and secrets on synthetic files, you prove which file was altered and which manifest is genuine, show why salting matters, inspect a wildcard and a self-signed certificate, and record the encryption level, algorithm, key length and key holder for Northstar's main data sets.

## What You Will Build

03-cryptography/crypto_evidence.md in the evidence pack, with the Lab 3 row added to the pack README.md index

## Prerequisites

- Lab 1 complete, or the trainer's reference pack folders copied into labs/work/northstar-security-pack/ with README.md.
- You can explain the difference between symmetric and asymmetric keys, and between a hash, an HMAC and a signature.
- You have read the 'Data' table and 'Network and sites' in labs/resources/scenario_brief.md.

> **Rejoin path.** If a prerequisite artifact is missing, use the Rejoin Path in [the labs index](README.md), reconstruct the named checkpoint, and verify it before continuing.

> **Data note.** Use only the synthetic Northstar files supplied in labs/resources/. Every attack, scan and log exercise runs against local, deterministic practice files only - never scan, probe or test a system you are not explicitly authorised to test.

## Steps

**1. Create the evidence file from its template. The helper copies crypto_evidence_template.md into 03-cryptography/crypto_evidence.md inside the pack and never overwrites an existing file. Keep every heading and every 'Label:' line exactly as written, because the checker reads them. All keys and passwords in this lab are synthetic.**

```text
python labs/resources/lab03/crypto_tool.py init
```

**2. Compare the files LEGACY01 sent with the copies the stores received, using SHA-256. One file shows MISMATCH. In section 1, write 'Tampered file:' with its file name, then record both digests. Open the two copies in a text editor and find the changed line: one character can change the whole digest.**

```text
python labs/resources/lab03/crypto_tool.py compare
```

**3. Hash the same received file with MD5 and with SHA-256 and compare the output. Both detect this accidental or crude change, but MD5 and SHA-1 have practical collision attacks, so a careful attacker could craft a different file with the same digest. In section 1, explain why that rules them out for integrity decisions.**

```text
python labs/resources/lab03/crypto_tool.py hash labs/resources/lab03/price_transfer/received/prices_S07_20261119.csv --algo md5
```

**4. Verify the original manifest. The tool recomputes its HMAC-SHA256 with the shared transfer key and checks its signature with LEGACY01's public key, then compares the listed hashes with the received files. Note which checks are VALID and which file hash does not match.**

```text
python labs/resources/lab03/crypto_tool.py verify-manifest labs/resources/lab03/price_transfer/price_manifest.json
```

**5. Verify the re-sent 'corrected' manifest. Its file hashes all match the received files - so a hash check alone would accept it. Look at its HMAC and signature. In section 2, write 'Genuine manifest:' with the right file name and explain what the HMAC proves, what the signature proves, and why only the signature gives non-repudiation.**

```text
python labs/resources/lab03/crypto_tool.py verify-manifest labs/resources/lab03/price_transfer/price_manifest_resent.json
```

**6. Run the toy signing demonstration. It hashes your text, signs the hash with a private key, verifies it with the public key, then shows verification failing after one character changes. The RSA here has no padding and is for learning only; real signatures use RSA-PSS or ECDSA with keys protected in an HSM.**

```text
python labs/resources/lab03/crypto_tool.py sign-demo "Northstar price file S07 2026-11-19"
```

**7. Run the salting demonstration on six synthetic staff passwords. Compare the unsalted SHA-256 list with the salted PBKDF2 list. In section 3, write 'Shared-password users:' with the user IDs whose unsalted hashes are identical, then explain what a unique per-user salt defeats and why a slow algorithm helps.**

```text
python labs/resources/lab03/crypto_tool.py salt-demo --deterministic
```

**8. Inspect the certificate used by shop.northstar.example. Note the subject, the subject alternative names, the issuer, the chain up to the root of trust, the key length, the signature algorithm, the validity dates and the revocation method. Record what a wildcard certificate covers and the risk if its private key is stolen.**

```text
python labs/resources/lab03/crypto_tool.py cert-check labs/resources/lab03/certificates/shop_certificate.json
```

**9. Inspect the LEGACY01 certificate and complete section 4 with 'Self-signed:' and 'Wildcard:' lines naming the right files. Flag every weakness you find, explain how CRL and OCSP revocation would work, and recommend a replacement: a new key pair, a CSR, and a certificate from an internal CA that clients trust.**

```text
python labs/resources/lab03/crypto_tool.py cert-check labs/resources/lab03/certificates/legacy01_certificate.json
```

**10. Complete sections 5 to 7. In section 5, fill the table for staff laptops, FS01 employee records, the customer accounts database, backups and ERPDB01, choosing an SY0-801 encryption level, an AES algorithm, a key length and a key holder for each. In section 6, map TLS and IPSec to Northstar's flows and explain key exchange. In section 7, cover TPM, HSM or KMS use, key escrow, tokenisation and masking.**

**11. Record Lab 3 in the pack index so README.md points reviewers to the cryptography evidence. The add command replaces the row if you run it again, so it is safe to repeat after edits. Run it from the repository root, and keep the folder name exactly as shown because later labs read 03-cryptography by path.**

```text
python labs/resources/lab01/pack_index.py add --lab 3 --folder 03-cryptography --files "crypto_evidence.md" --proves "Price-file integrity, authenticity and Northstar's encryption and key choices are evidenced"
```

**12. Validate the evidence. The checker recomputes every fact from the synthetic files, runs 35 checks and names each failure without revealing the expected value. Fix every FAIL by re-running the relevant crypto_tool.py command, then re-run the checker until it reports RESULT: PASS.**

```text
python labs/resources/lab03/check_lab03.py labs/work/northstar-security-pack/03-cryptography
```

## Test It

Run `python labs/resources/lab03/check_lab03.py labs/work/northstar-security-pack/03-cryptography`. It must end with RESULT: PASS - 0 failure(s) in 35 checks. That means all seven sections are present with no TODO text; the tampered file, both of its digests and the genuine manifest are correct; HMAC and signature are contrasted on non-repudiation; the shared-password users are right; the self-signed and wildcard certificates are named with weaknesses, root of trust, revocation and a CSR; the encryption table is valid; TLS, IPSec, key exchange, key tools, escrow and tokenisation are covered; and README.md lists Lab 3.

## Checkpoint for the Next Lab

Keep 03-cryptography/crypto_evidence.md at the same path. Lab 10 uses your encryption-level table when it classifies Northstar's data and protection methods, Lab 11 hardens LEGACY01 using the certificate findings, and the Lab 17 capstone cites the price-file evidence when it reports integrity controls to the board.

## Troubleshooting

- **verify-manifest says the key file or public key is missing:** Run the command from the repository root and pass the manifest path inside labs/resources/lab03/price_transfer/; the tool looks for transfer_hmac.key and the public key beside the manifest.
- **Every file shows MISMATCH, not just one:** Something changed the line endings of the synthetic files, for example a Git setting or an editor that saved them. Restore labs/resources/lab03/price_transfer/ from the course copy and do not edit those files.
- **The 'Label:' checks fail although the answer is in the text:** Keep each label on its own line exactly as in the template, for example 'Tampered file: <file name>', with the file name spelled as the tool prints it.
- **The encryption table check fails:** Keep five columns, use one of full-disk, partition, volume, file, database or record, write AES in the algorithm column and a key length of 128, 192 or 256.

## Challenge

Design how the nightly transfer should work in future: who holds the signing key and where, how stores obtain and trust the public key, how the key would be revoked and replaced if LEGACY01 were compromised, and whether you would keep the HMAC as well as the signature.

## Reflection

The forged manifest passed every hash comparison. What does that tell you about relying on a hash published through the same channel as the file it protects?

---

[← Lab 2](lab-02-write-a-cab-ready-change-request-to-segment-guest-wi-fi.md) · [Lab 4 →](lab-04-build-northstar-s-threat-profile-from-intelligence-and-advisories.md)
