"""Builds the REDCap data dictionary for Round 1 of the COSMIC domain-mapping Delphi from cards.py.
Usage: python delphi/build_redcap.py [output.csv]"""
import csv, html, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cards import CARDS, COHORTS

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'COSMIC_DomainMapping_Round1_DataDictionary_v1.1.csv')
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


e = html.escape
DOMAINS = ['Orientation', 'Memory', 'Executive function and attention', 'Language and fluency', 'Visuospatial function']
MAIN = ' | '.join([f'{i+1}, {d}' for i, d in enumerate(DOMAINS)] +
                  ['6, Multidomain composite: no defensible primary domain', '7, Insufficient information to decide'])
SEC = ' | '.join(['0, None'] + [f'{i+1}, {d}' for i, d in enumerate(DOMAINS)])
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
f('bg_langs', F, 'text', 'In which languages have you administered or supervised cognitive testing?', branch=B)
f('bg_harm', F, 'yesno', 'Do you have experience harmonising cognitive data across studies?', branch=B, req='y')
INV = '0, No involvement | 1, Familiar with the study (for example, read its publications or used its data) | 2, Investigator or staff member of this study'
for v, lab, sec in [('bg_inv_eas', 'Einstein Aging Study (EAS)', 'Your involvement with the three studies'),
                    ('bg_inv_spah', 'São Paulo Ageing & Health Study (SPAH)', ''),
                    ('bg_inv_klo', 'Korean Longitudinal Study on Cognitive Aging and Dementia (KLOSCAD)', '')]:
    f(v, F, 'radio', f'What is your involvement with the {lab}?', choices=INV, section=sec, branch=B, req='y')

# ---------------- instructions ----------------
F = 'instructions'
f('ins_task', F, 'descriptive',
  '<p><b>What you will do</b></p>'
  '<p>Each page shows one <b>rating card</b>: a description of one scored cognitive task as it was given in one study. Cards are grouped by study. '
  'For each card, please judge which cognitive domain the <b>score</b> mainly reflects, based on what is described.</p>'
  '<p>For every card you will:</p><ol>'
  '<li>choose the <b>main domain</b>, or “multidomain composite”, or “insufficient information”;</li>'
  '<li>choose a <b>secondary domain</b> if another demand is substantial (or “None”);</li>'
  '<li>rate your <b>confidence</b> (low, moderate or high);</li>'
  '<li>optionally, give a <b>brief reason</b> (one sentence is enough); and</li>'
  '<li>if you choose “insufficient information” or have low confidence, say what <b>missing information</b> could change your decision.</li></ol>'
  '<p><b>Please rate independently.</b> Do not use AI tools, search for other sources, or discuss your answers with other panellists. '
  'Judge each card on its description; cards state what has not yet been confirmed by the study team.</p>'
  '<p>You can leave and return at any time using the “Save &amp; Return Later” button. Round 1 should take about 100–140 minutes in total.</p>',
  section='Instructions')
manual = [
    ('Orientation', 'Awareness of current time, place or immediate situation. A general-knowledge question is not automatically orientation; consider what the score asks the participant to establish.'),
    ('Memory', 'Learning, retaining or retrieving recently presented material or events. Classify the scored learning or recall process, whether the material is verbal or visual.'),
    ('Executive function and attention', 'Maintaining or directing attention, mental manipulation, inhibition, planning, switching or controlled sequencing. Includes attention and processing-speed measures.'),
    ('Language and fluency', 'Understanding or producing language, lexical access, naming, semantic knowledge or verbal generation.'),
    ('Visuospatial function', 'Perceiving spatial relationships or copying and constructing visual forms. Visual presentation alone does not establish this domain.'),
    ('Multidomain composite', 'A combined score spanning distinct domains with no defensible primary domain, such as a screening total. Not used only because a single task draws on several processes.'),
    ('Insufficient information', 'The card cannot support a decision because a necessary fact about the task or score is missing or unclear. Name the missing fact.'),
]
table = ('<table border="1" cellpadding="6" style="border-collapse:collapse;width:100%">'
         '<tr><th style="text-align:left">Category</th><th style="text-align:left">Definition</th></tr>' +
         ''.join(f'<tr><td><b>{e(a)}</b></td><td>{e(b)}</td></tr>' for a, b in manual) + '</table>')
f('ins_manual', F, 'descriptive',
  '<p><b>Domain definitions</b></p><p>Definitions describe the main demand of the <b>scored outcome</b>, not every ability needed to do the task. '
  'The combined “executive function and attention” category is a practical choice aligned with the HCAP framework and does not assert a single underlying factor.</p>' + table +
  '<p><b>Boundary rules</b></p><ul>'
  '<li>Classify the score, not the instrument name.</li>'
  '<li>Distinguish a single task from a sum across different tasks.</li>'
  '<li>Use the secondary domain where another substantial demand is present.</li>'
  '<li>Literacy, language and motor requirements may influence performance without defining the main domain.</li>'
  '<li>Where a card says something is not yet confirmed, judge whether that missing fact prevents a decision. If it does, choose “insufficient information”.</li></ul>')
f('ins_ok', F, 'radio', 'Please confirm that you have read the instructions and domain definitions.', choices='1, I have read the instructions',
  req='y')

# ---------------- card instruments ----------------
FORMS = {'EAS': ('cards_eas', 'eas'), 'SPAH': ('cards_spah', 'spah'), 'KLOSCAD': ('cards_kloscad', 'klo')}
END = ('<p>Thank you. Your responses will be stored securely at UNSW and kept confidential. They will be de-identified for analysis and reported only in summary form. '
       'By submitting this survey, you agree to the use of your de-identified responses in scientific publications and presentations.</p>')
for coh, (form, pre) in FORMS.items():
    cs = [c for c in CARDS if c['cohort'] == coh]
    meta = COHORTS[coh]
    f(f'{pre}_intro', form, 'descriptive',
      f'<p><b>{e(meta["name"])}</b></p><p>{e(meta["context"])}</p><p>This section has {len(cs)} cards. '
      'Each card appears on its own page. Definitions are on the instructions page, and a short reminder appears under each question.</p>',
      section=f'Study: {meta["name"]}')
    for i, c in enumerate(cs, 1):
        n = c['id'].lower().replace('kloscad', 'klo')
        body = [f'<p><b>Study:</b> {e(meta["name"])}</p>', f'<p><b>When given:</b> {e(c["era"])}</p>',
                f'<p><b>What the participant does:</b> {e(c["task"])}</p>', f'<p><b>What is scored:</b> {e(c["score"])}</p>']
        if c['notes']:
            body.append('<p><b>Notes:</b></p><ul>' + ''.join(f'<li>{e(x)}</li>' for x in c['notes']) + '</ul>')
        body.append('<p><b>Not yet confirmed:</b></p><ul>' + (''.join(f'<li>{e(x)}</li>' for x in c['unknowns']) if c['unknowns'] else '<li>Nothing specific noted.</li>') + '</ul>')
        f(f'{n}_card', form, 'descriptive', ''.join(body), section=f'Card {i} of {len(cs)}: {c["title"]}')
        f(f'{n}_main', form, 'radio', 'Which domain does this score mainly reflect?', choices=MAIN, req='y',
          note='Choose the composite option only for a combined score with no dominant domain. Choose “insufficient information” if a missing fact prevents a decision.')
        dom_b = ' or '.join(f"[{n}_main] = '{k}'" for k in range(1, 6))
        f(f'{n}_sec', form, 'radio', 'Does the score also reflect another domain to a substantial degree?', choices=SEC, branch=dom_b, req='y')
        f(f'{n}_conf', form, 'radio', 'How confident are you in your main choice?', choices=CONF,
          branch=' or '.join(f"[{n}_main] = '{k}'" for k in range(1, 7)), req='y')
        f(f'{n}_why', form, 'notes', 'Brief reason (optional)', note='One sentence is enough. Please do not include your name or other identifying details.')
        f(f'{n}_miss', form, 'notes', 'What missing information could change your decision?',
          branch=f"[{n}_main] = '7' or [{n}_conf] = '1'", req='y', note='If nothing specific, write “none”.')
    f(f'{pre}_comm', form, 'notes', 'Any comments on the cards in this section? (optional)', section='End of section')
    f(f'{pre}_end', form, 'descriptive', END)

with open(OUT, 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=COLS)
    w.writeheader()
    w.writerows(rows)
print(len(rows), 'fields written')
