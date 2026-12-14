"""Builds the REDCap data dictionary for Round 1 of the COSMIC domain-mapping Delphi from cards.py.
Usage: python delphi/build_redcap.py [output.csv]

v1.2 (14 Dec 2026): card pages laid out as a reference panel above the questions; short definitions
in the answer options; confidence shown on one line; per-page timestamps for the time-per-card estimate.
"""
import csv, html, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cards import CARDS, COHORTS

VERSION = '1.2'
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, f'COSMIC_DomainMapping_Round1_DataDictionary_v{VERSION}.csv')
COLS = ["Variable / Field Name", "Form Name", "Section Header", "Field Type", "Field Label",
        "Choices, Calculations, OR Slider Labels", "Field Note", "Text Validation Type OR Show Slider Number",
        "Text Validation Min", "Text Validation Max", "Identifier?", "Branching Logic (Show field only if...)",
        "Required Field?", "Custom Alignment", "Question Number (surveys only)", "Matrix Group Name",
        "Matrix Ranking?", "Field Annotation"]
rows = []


def f(name, form, ftype, label, choices='', note='', section='', branch='', req='', valid='', annot='', align=''):
    rows.append({"Variable / Field Name": name, "Form Name": form, "Section Header": section, "Field Type": ftype,
                 "Field Label": label, "Choices, Calculations, OR Slider Labels": choices, "Field Note": note,
                 "Text Validation Type OR Show Slider Number": valid, "Text Validation Min": '', "Text Validation Max": '',
                 "Identifier?": '', "Branching Logic (Show field only if...)": branch, "Required Field?": req,
                 "Custom Alignment": align, "Question Number (surveys only)": '', "Matrix Group Name": '',
                 "Matrix Ranking?": '', "Field Annotation": annot})


def stamp(name, form):
    """Hidden timestamp set when the page first opens (never overwritten). Used to estimate time per card."""
    f(name, form, 'text', 'Page opened (recorded automatically; not shown)', valid='datetime_seconds_ymd',
      annot='@NOW-SERVER @HIDDEN-SURVEY @READONLY')


e = html.escape
MIN_PER_CARD = 1.5  # planning figure for the block intros (protocol section 5.4: 1.5–2 min)

# Domains: (name, short hint shown in the answer options, full definition for the instructions page)
DOMAINS = [
    ('Orientation', 'current time, place or situation',
     'Awareness of current time, place or immediate situation. A general-knowledge question is not automatically orientation; consider what the score asks the participant to establish.'),
    ('Memory', 'learning or recall of recently presented material',
     'Learning, retaining or retrieving recently presented material or events. Classify the scored learning or recall process, whether the material is verbal or visual.'),
    ('Executive function and attention', 'attention, speed, manipulation, inhibition, switching, planning',
     'Maintaining or directing attention, mental manipulation, inhibition, planning, switching or controlled sequencing. Includes attention and processing-speed measures.'),
    ('Language and fluency', 'naming, comprehension, word knowledge, verbal generation',
     'Understanding or producing language, lexical access, naming, semantic knowledge or verbal generation.'),
    ('Visuospatial function', 'spatial perception, copying or constructing forms',
     'Perceiving spatial relationships or copying and constructing visual forms. Visual presentation alone does not establish this domain.'),
]
OTHER = [
    ('Multidomain composite', 'combined score with no defensible primary domain',
     'A combined score spanning distinct domains with no defensible primary domain, such as a screening total. Not used only because a single task draws on several processes.'),
    ('Insufficient information', 'a missing fact prevents a decision',
     'The card cannot support a decision because a necessary fact about the task or score is missing or unclear. Name the missing fact.'),
]
MAIN = ' | '.join(f'{i}, {n}: {h}' for i, (n, h, _) in enumerate(DOMAINS + OTHER, 1))
SEC = ' | '.join(['0, None'] + [f'{i}, {n}' for i, (n, _, _) in enumerate(DOMAINS, 1)])
CONF = '1, Low | 2, Moderate | 3, High'

# ---------------- consent_background ----------------
F = 'consent_background'
f('record_id', F, 'text', 'Record ID')
f('pis_intro', F, 'descriptive',
  '<p><b>Cognitive domain mapping across international ageing cohorts: a modified Delphi study and evaluation of AI-assisted mapping</b></p>'
  '<p>Thank you for considering this study. Please read the Participant Information Statement (attached below) before you begin. '
  'It explains what the study involves, how your responses are stored and used, and how to withdraw.</p>'
  '<p>In brief: you will rate short descriptions of cognitive tests from three studies (EAS, SPAH and KLOSCAD), choosing the cognitive domain each score mainly reflects. '
  'Round 1 takes about 100–140 minutes and can be completed over more than one session; your progress is saved. '
  'Your answers are never entered into any AI tool, and no rating is ever linked to your name.</p>',
  section='Participant information and consent')
f('consent', F, 'radio',
  'I have read the Participant Information Statement. I understand what participation involves, and I agree to take part. I understand that submitting the survey indicates my consent and that I can stop at any time.',
  choices='1, Yes, I agree to take part | 0, No, I do not wish to take part', req='y')
f('order_group', F, 'calc', 'Order group (assigned automatically; not shown)', choices='if(mod([record_id],2)=1,1,2)',
  annot='@HIDDEN-SURVEY', note='1 = EAS, SPAH, KLOSCAD; 2 = KLOSCAD, SPAH, EAS')
stamp('consent_ts', F)
B = "[consent] = '1'"
f('bg_role', F, 'radio', 'What is your main professional role?', choices='1, Researcher | 2, Clinician | 3, Both researcher and clinician',
  section='About you', branch=B, req='y')
f('bg_disc', F, 'checkbox', 'Which disciplines best describe your expertise? (Select all that apply.)',
  choices='1, Clinical neuropsychology | 2, Clinical or health psychology | 3, Psychiatry | 4, Neurology or geriatric medicine | 5, Psychometrics or quantitative methods | 6, Epidemiology | 7, Other',
  branch=B, req='y')
f('bg_disc_oth', F, 'text', 'Other discipline (please describe)', branch="[bg_disc(7)] = '1'", req='y')
f('bg_years', F, 'radio', 'How many years of experience do you have in the cognitive assessment of older adults (in research or clinical practice)?',
  choices='1, Less than 5 years | 2, 5 to 9 years | 3, 10 to 19 years | 4, 20 years or more', branch=B, req='y')
f('bg_country', F, 'text', 'In which country do you mainly work?', branch=B, req='y')
f('bg_regions', F, 'checkbox', 'In which regions have you administered, supervised or analysed cognitive tests? (Select all that apply.)',
  choices='1, North America | 2, Latin America and the Caribbean | 3, Europe | 4, East Asia | 5, South Asia | 6, Southeast Asia | 7, Sub-Saharan Africa | 8, Middle East and North Africa | 9, Oceania',
  branch=B, req='y')
f('bg_langs', F, 'text', 'In which languages have you administered or supervised cognitive testing? (optional)', branch=B)
f('bg_harm', F, 'yesno', 'Do you have experience harmonising cognitive data across studies?', branch=B, req='y')
INV = '0, No involvement | 1, Familiar with the study (for example, read its publications or used its data) | 2, Investigator or staff member of this study'
for v, lab, sec in [('bg_inv_eas', 'Einstein Aging Study (EAS)', 'Your involvement with the three studies'),
                    ('bg_inv_spah', 'São Paulo Ageing & Health Study (SPAH)', ''),
                    ('bg_inv_klo', 'Korean Longitudinal Study on Cognitive Aging and Dementia (KLOSCAD)', '')]:
    f(v, F, 'radio', f'What is your involvement with the {lab}?', choices=INV, section=sec, branch=B, req='y')

# ---------------- instructions ----------------
F = 'instructions'
n_by = {c: sum(1 for x in CARDS if x['cohort'] == c) for c in COHORTS}
f('ins_task', F, 'descriptive',
  '<p><b>How Round 1 works</b></p>'
  f'<p>You will see {len(CARDS)} <b>rating cards</b> in three study blocks '
  f'(EAS {n_by["EAS"]}, SPAH {n_by["SPAH"]}, KLOSCAD {n_by["KLOSCAD"]}). Each card is one page and describes one scored cognitive task as it was given in that study. '
  'Please judge which cognitive domain the <b>score</b> mainly reflects, based on what the card describes.</p>'
  '<p>Under each card you will answer up to five short questions:</p><ol>'
  '<li><b>Main domain</b>, or “multidomain composite”, or “insufficient information”. A one-line reminder of each definition is shown with the options.</li>'
  '<li><b>Secondary domain</b>, if another demand is substantial (otherwise “None”).</li>'
  '<li><b>Confidence</b>: low, moderate or high.</li>'
  '<li><b>Brief reason</b> (optional; a few words or one sentence is enough).</li>'
  '<li><b>Missing information</b> that could change your decision. This appears only if you choose “insufficient information” or low confidence.</li></ol>'
  '<p><b>Time.</b> Most cards take about 1–2 minutes. You can stop after any card with “Save &amp; Return Later” and continue later from the same place. '
  'Round 1 takes about 100–140 minutes in total.</p>'
  '<p><b>Please rate independently.</b> Do not use AI tools, search for other sources, or discuss your answers with other panellists. '
  'Judge each card on its description; each card lists anything the study team has not yet confirmed.</p>',
  section='Instructions')
table = ('<table border="1" cellpadding="6" style="border-collapse:collapse;width:100%">'
         '<tr><th style="text-align:left">Category</th><th style="text-align:left">Definition</th></tr>' +
         ''.join(f'<tr><td><b>{e(a)}</b></td><td>{e(d)}</td></tr>' for a, _, d in DOMAINS + OTHER) + '</table>')
f('ins_manual', F, 'descriptive',
  '<p><b>Domain definitions</b></p><p>Definitions describe the main demand of the <b>scored outcome</b>, not every ability needed to do the task. '
  'The combined “executive function and attention” category is a practical choice aligned with the HCAP framework and does not assert a single underlying factor.</p>' + table +
  '<p><b>Boundary rules</b></p><ul>'
  '<li>Classify the score, not the instrument name.</li>'
  '<li>Distinguish a single task from a sum across different tasks.</li>'
  '<li>Use the secondary domain where another substantial demand is present.</li>'
  '<li>Literacy, language and motor requirements may influence performance without defining the main domain.</li>'
  '<li>Where a card says something is not yet confirmed, judge whether that missing fact prevents a decision. If it does, choose “insufficient information”.</li></ul>')
stamp('ins_ts', F)
f('ins_ok', F, 'radio', 'Please confirm that you have read the instructions and domain definitions.', choices='1, I have read the instructions',
  req='y')

# ---------------- card instruments ----------------
FORMS = {'EAS': ('cards_eas', 'eas'), 'SPAH': ('cards_spah', 'spah'), 'KLOSCAD': ('cards_kloscad', 'klo')}
END = ('<p>Thank you. Your responses will be stored securely at UNSW and kept confidential. They will be de-identified for analysis and reported only in summary form. '
       'By submitting this survey, you agree to the use of your de-identified responses in scientific publications and presentations.</p>')
PANEL = 'border:1px solid #b9c8d2;background:#f1f5f8;border-radius:6px;padding:12px 16px;margin-bottom:4px;'
UNCONF = 'border-left:4px solid #c9962b;background:#fbf4e2;padding:6px 12px;margin-top:8px;'
SHORT = {'EAS': 'EAS', 'SPAH': 'SPAH', 'KLOSCAD': 'KLOSCAD'}


def card_html(c, meta):
    out = [f'<div style="{PANEL}">',
           f'<div style="font-size:1.2em;font-weight:bold;margin-bottom:2px;">{e(c["title"])}</div>',
           f'<div style="color:#4a5b66;font-size:0.92em;margin-bottom:10px;">{e(meta["name"])} · {e(c["era"])}</div>',
           f'<p style="margin:0 0 8px 0;"><b>What the participant does</b><br>{e(c["task"])}</p>',
           f'<p style="margin:0 0 8px 0;"><b>What is scored</b><br>{e(c["score"])}</p>']
    if c['notes']:
        out.append('<p style="margin:0;"><b>Notes</b></p><ul style="margin:2px 0 6px 0;">' + ''.join(f'<li>{e(x)}</li>' for x in c['notes']) + '</ul>')
    if c['unknowns']:
        out.append(f'<div style="{UNCONF}"><b>Not yet confirmed by the study team</b><ul style="margin:2px 0;">' +
                   ''.join(f'<li>{e(x)}</li>' for x in c['unknowns']) + '</ul></div>')
    out.append('</div>')
    return ''.join(out)


for coh, (form, pre) in FORMS.items():
    cs = [c for c in CARDS if c['cohort'] == coh]
    meta = COHORTS[coh]
    lo, hi = round(len(cs) * 1.25 / 5) * 5, round(len(cs) * 2 / 5) * 5
    f(f'{pre}_intro', form, 'descriptive',
      f'<p><b>{e(meta["name"])}</b></p><p>{e(meta["context"])}</p>'
      f'<p>This block has <b>{len(cs)} cards</b> and takes about {lo}–{hi} minutes. Each card is on its own page. '
      'You can stop after any card with “Save &amp; Return Later”.</p>'
      '<p>The full domain definitions are on the instructions page; a one-line reminder is shown with each answer option.</p>',
      section=f'Study block: {meta["name"]}')
    for i, c in enumerate(cs, 1):
        n = c['id'].lower().replace('kloscad', 'klo')
        f(f'{n}_card', form, 'descriptive', card_html(c, meta), section=f'{SHORT[coh]} · Card {i} of {len(cs)}')
        stamp(f'{n}_ts', form)
        f(f'{n}_main', form, 'radio', '<b>Main domain.</b> Which domain does this score mainly reflect?', choices=MAIN, req='y')
        dom_b = ' or '.join(f"[{n}_main] = '{k}'" for k in range(1, 6))
        f(f'{n}_sec', form, 'radio', '<b>Secondary domain.</b> Does the score also reflect another domain to a substantial degree?',
          choices=SEC, branch=dom_b, req='y', note='Choose a domain other than your main one, or “None”.')
        f(f'{n}_conf', form, 'radio', '<b>Confidence</b> in your main choice', choices=CONF, align='LH',
          branch=' or '.join(f"[{n}_main] = '{k}'" for k in range(1, 7)), req='y')
        f(f'{n}_why', form, 'text', '<b>Brief reason</b> (optional)',
          note='A few words or one sentence. Please do not include your name or other identifying details.')
        f(f'{n}_miss', form, 'notes', '<b>Missing information.</b> What fact, if known, could change your decision?',
          branch=f"[{n}_main] = '7' or [{n}_conf] = '1'", req='y', note='If nothing specific, write “none”.')
    f(f'{pre}_comm', form, 'notes', 'Any comments on the cards in this block? (optional)', section='End of block')
    stamp(f'{pre}_end_ts', form)
    f(f'{pre}_end', form, 'descriptive', END)

with open(OUT, 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=COLS)
    w.writeheader()
    w.writerows(rows)
print(len(rows), 'fields written to', os.path.basename(OUT))
