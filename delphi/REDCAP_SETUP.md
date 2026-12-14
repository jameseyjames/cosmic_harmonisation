# Setting up Round 1 in REDCap

## 1. Create the project and import the instruments

1. Create a new UNSW REDCap project (purpose: Research) and enable “Use surveys in this project”.
2. Project Setup → Data Dictionary: upload `COSMIC_DomainMapping_Round1_DataDictionary_v1.2.csv` and commit. Do not open and re-save the CSV in Excel first. This creates five instruments, in order: `consent_background`, `instructions`, `cards_eas`, `cards_spah`, `cards_kloscad`.
3. In the Online Designer, enable every instrument as a survey.

## 2. Survey settings

| Instrument | Settings |
|---|---|
| `consent_background` | All questions on one page. Attach the PISCF (PDF) to the descriptive field `pis_intro`. Add a survey stop action on `consent` for the choice “No”, with a short thank-you message. |
| `instructions` | All questions on one page. |
| `cards_eas`, `cards_spah`, `cards_kloscad` | Question display: **one section per page**, so each card is its own page. Turn on “Display page numbers” (shows “Page x of y”). Turn on Save & Return Later and allow respondents to return without a return code. Show the Previous page button. Turn off question auto-numbering. Optionally attach the domain definitions as a one-page PDF to each block’s intro field so panellists can keep it open in another tab. |

## 2a. Timestamps (time per card)

Each card page has a hidden field (`…_ts`) with `@NOW-SERVER @HIDDEN-SURVEY @READONLY`. It records the server time when the page is first opened and is never overwritten, so going back does not change it. Time on a card is the gap to the next page’s timestamp; the last card in a block uses `…_end_ts`. In the analysis, treat gaps over 15 minutes as breaks (Save & Return Later) and exclude them. If the UNSW REDCap version does not support `@NOW-SERVER`, replace it with `@NOW` (browser time) in the Data Dictionary before upload. Check in the test run that these fields fill.

## 3. Card order and the survey queue

Panellists see the study blocks in one of two orders: group 1 sees EAS, SPAH, KLOSCAD and group 2 sees KLOSCAD, SPAH, EAS. The hidden calculated field `order_group` puts odd record numbers in group 1 and even ones in group 2.

Enable the Survey Queue, tick **Automatically start** for the four later surveys, and enter these conditions:

| Survey | Condition |
|---|---|
| `instructions` | `[consent] = '1'` |
| `cards_eas` | `[instructions_complete] = '2' and ([order_group] = '1' or [cards_spah_complete] = '2')` |
| `cards_spah` | `[instructions_complete] = '2' and (([order_group] = '1' and [cards_eas_complete] = '2') or ([order_group] = '2' and [cards_kloscad_complete] = '2'))` |
| `cards_kloscad` | `[instructions_complete] = '2' and ([order_group] = '2' or [cards_spah_complete] = '2')` |

Records are numbered when a panellist opens the survey, so someone who opens it and declines still uses a number. Check the balance of the two groups before Round 1 closes; if needed, change `order_group` for later records by hand.

## 4. Invitations and reminders

- Add panellists’ email addresses to the Participant List of `consent_background`. Emails stay in the participant list and are not part of the exported data.
- Send the approved invitation through Compose Survey Invitations with `[survey-link]`.
- Reminders after one week and a final one five days later, using the approved text. For panellists who have started, send from a card survey with `[survey-queue-link]` so they return to where they left off. Track progress on the Record Status Dashboard.

## 5. Test before going live

1. Create two test records: one odd-numbered and one even-numbered.
2. Check that answering “No” to consent ends the survey, and “Yes” shows the background questions.
3. Check the block order for each group, and that each card is its own page.
4. On a few cards, check the conditional questions: the secondary domain appears only after one of the five domains; confidence appears after any choice except “insufficient information”; the missing-information box appears after “insufficient information” or low confidence.
5. Check Save & Return Later, and time a full run through one block. Export the test record and check that every `…_ts` field has a timestamp.
6. Delete the test records, move to production, and download the PDF of all instruments for the ethics submission.

## 6. Fields per card

| Field | Question | Shown when; required |
|---|---|---|
| `…_card` | Card description (the page) | Always |
| `…_main` | Main domain (seven options) | Always; required |
| `…_sec` | Secondary domain or none | After one of the five domains; required |
| `…_conf` | Confidence: low, moderate, high | After any choice except “insufficient information”; required |
| `…_ts` | Page-opened timestamp (hidden) | Always; set automatically |
| `…_why` | Brief reason (one line) | Always; optional |
| `…_miss` | Missing information that could change the decision | After “insufficient information” or low confidence; required (“none” accepted) |

The secondary-domain question does not stop a panellist choosing the same domain as the main one; such answers are treated as “None” in the analysis.

## 7. Round 2

Built after Round 1 closes, as a new instrument containing only the cards without consensus. Each card shows the panellist’s own Round 1 answer (piped, e.g. `[eas01_main:label]`), the anonymised group counts and a selection of anonymised reasons, typed into the card description. The questions are repeated with field names ending in `_r2`.
