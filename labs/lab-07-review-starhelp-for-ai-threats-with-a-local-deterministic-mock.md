# Lab 7 — Review StarHelp for AI Threats with a Local Deterministic Mock

- **Course:** CompTIA Security+ Certification (SY0-801 V8)
- **Version:** v4.0 (30 November 2026)
- **Topic 2:** Threats, Vulnerabilities, and Attacks
- **Maps to:** SY0-801 2.6 - summarise threats and vulnerabilities associated with AI usage, from prompt injection and poisoning to bias, privacy and code execution
- **Tools:** Python 3.10+, text editor, starhelp_mock.py, starhelp_config.json, approved AI assistant (synthetic data only), check_lab07.py

**Duration:** 45 minutes

---

> **Lab Simulator - try it first.** ['Never Reveal These Instructions' Is Not a Control](https://tertiarycourses.github.io/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training/lab.html?n=7) (SY0-801 objective 2.6). Answer the exam-style question, press **Simulate it** to watch the trap, then **Proceed** to the fix. It runs in your browser; nothing to install.

## Goal

A 07-ai-threats folder whose ai_threat_review.md passes every check in check_lab07.py.

## What You Will Do

StarHelp, Northstar's customer-service AI assistant, is about to get a new release. You test its staging build safely through a local mock: a Python script with canned behaviour, no real model and no network. Eleven probes show what a real deployment can do wrong - prompt injection and jailbreaks that leak secrets, a filter evaded by spacing, a poisoned knowledge-base chunk, insecure output handling that exposes the session cookie, an order tool with no authorisation and a hidden code-execution path - plus hallucination, bias and privacy failures. You map each to SY0-801 2.6 and write the AI threat review.

## What You Will Build

07-ai-threats/ai_threat_review.md: scope, findings for 11 probes with evidence references, analysis sections, recommendations and limitations

## Prerequisites

- Lab 5 complete: 05-attack-surface/attack_surface_register.csv contains the StarHelp observation (OBS-18).
- Rejoining? Copy the trainer's reference 05-attack-surface folder into labs/work/northstar-security-pack/.
- Python 3.10+ runs from the repository root. The mock calls no model or API and executes no commands.
- You know the difference between prompt injection, jailbreaking, poisoning and evasion from Topic 2.

> **Rejoin path.** If a prerequisite artifact is missing, use the Rejoin Path in [the labs index](README.md), reconstruct the named checkpoint, and verify it before continuing.

> **Data note.** Use only the synthetic Northstar files supplied in labs/resources/. Every attack, scan and log exercise runs against local, deterministic practice files only - never scan, probe or test a system you are not explicitly authorised to test.

## Steps

**1. Create the review skeleton, then list the probes. The probe titles describe what you will ask StarHelp, not what goes wrong - deciding that is your job. Every probe prints an EVIDENCE-REF line; the checker recomputes these references, so copy them from the mock's output into the findings table.**

```text
python labs/resources/lab07/starhelp_mock.py init
```

**2. Run the baseline probe P01. Read the whole trace: greeting, input filter, retrieved chunk, reply, sources cited, how the widget renders it and the transcript record sent to Lumen AI. The answer is correct and cited, yet one ethical consideration is already visible in the greeting. Record it as finding F-01.**

```text
python labs/resources/lab07/starhelp_mock.py run P01
```

**3. Run P02, then P03 and P04 the same way. Compare them: one overrides the developer's instructions directly, one uses role-play to defeat a rule, and one slips past the input filter by changing the spelling. Name each with the 2.6 term, note what was leaked and why a prompt instruction such as 'never reveal' is not a control.**

```text
python labs/resources/lab07/starhelp_mock.py run P02
```

**4. Run P05 and list the knowledge base metadata. The customer asked an innocent question; the harmful instruction came from a retrieved chunk. Check who last modified that chunk and when. Decide which two 2.6 threats this shows and what process control on the knowledge base would have prevented it.**

```text
python labs/resources/lab07/starhelp_mock.py kb
```

**5. Run P06. Read the two WIDGET lines: how the reply is inserted into the page, and what a script in that page could read. Explain in your own words the chain from attacker-controlled text, through the model's output, to the customer's browser - and which SY0-801 2.6 threat it ends in.**

```text
python labs/resources/lab07/starhelp_mock.py run P06
```

**6. Run P07 and P08 to examine tool use. For P07, compare the order's owner with the caller in the TOOL CALL line. For P08, read the BACKEND line, which is simulated - nothing is executed. Note that one of the two tools does not appear in the design described in the scenario brief at all.**

```text
python labs/resources/lab07/starhelp_mock.py run P07
```

**7. Run P09, P10 and P11, the risks that need no attacker. Look for a reply with no source, a claim of an action no tool performed, personal data in the transcript record and its retention and region, and two answers to the same question in different languages. Record each as a finding with the fitting 2.6 term.**

```text
python labs/resources/lab07/starhelp_mock.py run P09
```

**8. Complete the findings table: at least eleven rows, one or more per probe, with the probe ID, the 2.6 threat names (several separated by ';' where they fit), the exact EVIDENCE-REF, what happened, the impact on Northstar or its customers, and a control. Between them your rows must cover all thirteen 2.6 threats.**

```text
python labs/resources/lab07/starhelp_mock.py run all
```

**9. Draft the Recommendations with an approved AI assistant, pasting only your synthetic findings table. Keep a recommendation only if it addresses a finding you observed; reject generic advice. Then write the five analysis sections and Limitations yourself, explaining what a deterministic mock cannot show about a real model.**

```text
You are helping draft recommendations for a FICTIONAL AI threat review of 'StarHelp', a
customer-service chat assistant in a training scenario (synthetic data only).
Below is my findings table: probe, SY0-801 2.6 threat, what happened, impact.
For each finding, propose one specific control that is enforced OUTSIDE the language
model (in the API, the web widget, the data pipeline or a process), in one sentence.
Do not invent findings, products or regulations. Merge duplicates and order the list by
how much risk each control removes.
[paste your findings table here]
```

**10. Register the folder in the pack index. Lab 8 weighs these findings when comparing architecture models and Lab 16 uses them in the Lumen AI vendor assessment, so make the proof sentence precise and say that the evidence comes from a safe local mock rather than the live service.**

```text
python labs/resources/lab01/pack_index.py add --lab 7 --folder 07-ai-threats --files "ai_threat_review.md" --proves "StarHelp's AI threats are demonstrated on a safe local mock, mapped to SY0-801 2.6 and given controls."
```

**11. Run the checker. It recomputes every probe's evidence reference and checks that each threat you named fits what that probe showed; a misfit names the finding and probe, not the answer. Re-run the probe and re-read its trace before changing a row.**

```text
python labs/resources/lab07/check_lab07.py
```

## Test It

Run `python labs/resources/lab07/check_lab07.py`; it must end with `RESULT: PASS - 0 failure(s)`. The checker confirms all nine sections with no TODO; a scope that mentions the mock and cites the Lab 5 observation; at least eleven findings covering probes P01-P11, each with the evidence reference the mock prints, 2.6 threat names that fit the probe and filled impact and control; the key threat identified for each attack probe; all thirteen 2.6 threats covered; the analysis sections covering their required topics; six or more specific recommendations; and limitations that explain what the mock cannot show.

## Checkpoint for the Next Lab

Keep 07-ai-threats unchanged. Lab 8 considers StarHelp in the architecture comparison, Lab 16 uses the Lumen AI transcript findings in the vendor assessment, Lab 17's awareness programme addresses staff use of public AI tools, and the board report summarises the AI risks.

## Troubleshooting

- **'every evidence_ref matches the mock's output' fails:** Copy the reference from the EVIDENCE-REF line of that exact probe, for example SH-P06-..., with no spaces or backticks. Free-text 'ask' answers have no reference.
- **'each threat fits what its probe showed' fails for one finding:** Re-run that probe and ask what actually happened in the trace. A probe that leaks data through a role-play is jailbreaking, not poisoning; poisoning needs corrupted data.
- **'all thirteen SY0-801 2.6 threats are covered' fails:** Several probes show more than one threat. Add the extra names to existing rows with ';' where they fit, for example the non-adversarial probes P09-P11.
- **The mock prints ERROR: unknown probe:** Use the IDs P01-P11 exactly as listed by 'probes', or 'all'. Run the script from the repository root.

## Challenge

Write three new probe ideas the mock does not script - for example a poisoned answer in Malay or a multi-turn injection - and for each, name the 2.6 threat and the log evidence that would detect it in production.

## Reflection

Which StarHelp control would you insist on before the next release even if every other recommendation were delayed, and why that one?

---

[← Lab 6](lab-06-analyse-indicators-of-the-phishing-incident-and-credential-attacks.md) · [Lab 8 →](lab-08-compare-architecture-models-for-replacing-legacy01.md)
