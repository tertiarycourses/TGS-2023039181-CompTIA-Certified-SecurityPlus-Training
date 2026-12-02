# Lab 3 - Cryptography evidence

> Fictional scenario. Replace every TODO. Keep every heading exactly as written - the checker reads them.
> Never paste real keys, passwords or personal data into this file.

## 1. Price-file integrity

Tampered file: TODO

TODO - the expected SHA-256 (from the genuine manifest) and the actual SHA-256 of the received file, and why
MD5 or SHA-1 would be the wrong choice here.

## 2. HMAC and digital signature

Genuine manifest: TODO

TODO - what the HMAC proves, what the signature proves, and why only one gives non-repudiation.

## 3. Salting

Shared-password users: TODO

TODO - what the unsalted and salted hashes show, and what salting defeats.

## 4. Certificates

Self-signed: TODO
Wildcard: TODO

TODO - key lengths, signature algorithms, validity, chain to a trusted root, revocation method, and your
recommendation (including the CSR step).

## 5. Encryption levels

| data_set | level | algorithm | key_length | key_holder |
|---|---|---|---|---|
| TODO | TODO | TODO | TODO | TODO |

## 6. Transport encryption

TODO - which protocol protects which Northstar flow, and how the session keys are agreed.

## 7. Key management and obfuscation

TODO - which tool holds which keys, where key escrow fits, and where tokenisation or masking applies.
