# Delphi questionnaire: Round 1 (v1.0, 10 Dec 2026)

Round 1 of the expert panel that classifies each scored cognitive task in the three pilot cohorts (EAS, SPAH, KLOSCAD) into the five HCAP domains. The same cards are given to an AI model for the comparison in Aim 2. The study design is in [`../documentation/delphi_protocol.md`](../documentation/delphi_protocol.md) (protocol v0.3).

| File | What it is |
|---|---|
| `cards.py` | The 58 rating cards and three study descriptions. **Edit the questionnaire here.** It also holds, for the team only, each card's source variables and HCAP lookup value. |
| `build_redcap.py` | Turns `cards.py` into the REDCap import file |
| `COSMIC_DomainMapping_Round1_DataDictionary_v1.0.csv` | REDCap import file (375 fields, five instruments) |
| `REDCAP_SETUP.md` | How to set the project up in REDCap, including survey settings, card order and testing |
| `archive/v2_2026-11-15/` | The earlier questionnaire (18 tests, six domains, linking questions), superseded on 24 Nov 2026 |

```bash
python delphi/build_redcap.py      # rebuilds the CSV from cards.py
```

## What panellists see

1. **Consent and background.** A summary of the information statement (the full PISCF is attached), a consent question, and questions on role, discipline, experience, regions, languages and involvement with each study.
2. **Instructions.** How to rate, the domain definitions and boundary rules, and a request to rate independently without AI tools, other sources or discussion.
3. **Three study blocks** (EAS 23 cards, SPAH 20, KLOSCAD 15), in one of two orders. Each card is its own page and asks:
   - the main domain (five domains, “multidomain composite” or “insufficient information”);
   - a secondary domain, or none;
   - confidence (low, moderate, high);
   - a brief reason (optional);
   - what missing information could change the decision (after “insufficient information” or low confidence).

## Rules for the cards

- Card titles and descriptions never name or imply a domain, apart from the names of the tests themselves.
- Where a card describes a test’s standard procedure, it says so, and the cohort’s version is to be confirmed by the study team.
- Anything not yet confirmed is listed on the card. Some cards are expected to attract “insufficient information”.
- No copyrighted test content (word lists, story text or stimuli), no source variable names and no HCAP codes are shown.
- Sources: the EAS data dictionary (COSMIC SharePoint, proj_1062/EAS) and the item-mapping workbook (SPAH, KLOSCAD; EAS added in v0.4). HCAP lookup values come from the v0.4 workbook: 27 of the 58 cards (EAS 6, SPAH 13, KLOSCAD 8).

## Before Round 1

- A second person checks every card against its source.
- Cohort contacts confirm the descriptions. Open questions: EAS (what the Benson “immediate” score is, which waves used the MINT, FCSRT picture or word version), SPAH (wording of CSI-D item 27; story recall timing and range) and KLOSCAD (constructional recognition procedure; word-list presentation; Trail Making units).
- Usability pilot on HELIAD development cards, then the cards, manual and AI prompt are frozen.
- Round 2 is built after Round 1 closes (see `REDCAP_SETUP.md`).
