import sys
sys.path.insert(0, r'd:\laik-multi-bot-system\pip_temp')

from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

doc = Document()

section = doc.sections[0]
section.top_margin    = Inches(1)
section.bottom_margin = Inches(1)
section.left_margin   = Inches(1.2)
section.right_margin  = Inches(1.2)

def heading1(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(16)
    run.font.color.rgb = RGBColor(0x1A, 0x1A, 0x2E)
    p.paragraph_format.space_before = Pt(18)
    p.paragraph_format.space_after  = Pt(6)
    return p

def heading2(text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(13)
    run.font.color.rgb = RGBColor(0x16, 0x21, 0x3E)
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after  = Pt(4)
    return p

def body(text):
    p = doc.add_paragraph(text)
    p.paragraph_format.space_after = Pt(6)
    for run in p.runs:
        run.font.size = Pt(11)
    return p

def bullet(text):
    p = doc.add_paragraph(text, style='List Bullet')
    p.paragraph_format.space_after = Pt(3)
    for run in p.runs:
        run.font.size = Pt(11)
    return p

def add_table(headers, rows, highlight_last=False):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = 'Table Grid'
    hdr = table.rows[0]
    for i, h in enumerate(headers):
        cell = hdr.cells[i]
        cell.text = h
        run = cell.paragraphs[0].runs[0]
        run.bold = True
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        tc = cell._tc
        tcPr = tc.get_or_add_tcPr()
        shd = OxmlElement('w:shd')
        shd.set(qn('w:fill'), '1A1A2E')
        shd.set(qn('w:color'), 'auto')
        shd.set(qn('w:val'), 'clear')
        tcPr.append(shd)
    for ri, row_data in enumerate(rows):
        row = table.rows[ri + 1]
        is_last = (ri == len(rows) - 1)
        for ci, val in enumerate(row_data):
            row.cells[ci].text = val
            run = row.cells[ci].paragraphs[0].runs[0]
            run.font.size = Pt(10)
            if highlight_last and is_last:
                run.bold = True
                run.font.color.rgb = RGBColor(0x1A, 0x1A, 0x2E)
                tc = row.cells[ci]._tc
                tcPr = tc.get_or_add_tcPr()
                shd = OxmlElement('w:shd')
                shd.set(qn('w:fill'), 'E8F0FE')
                shd.set(qn('w:color'), 'auto')
                shd.set(qn('w:val'), 'clear')
                tcPr.append(shd)
    doc.add_paragraph()

# ═══════════════════════════════════════════════════════════════
# TITLE BLOCK
# ═══════════════════════════════════════════════════════════════
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
t = title.add_run('PROPOSAL')
t.bold = True
t.font.size = Pt(26)
t.font.color.rgb = RGBColor(0x1A, 0x1A, 0x2E)

sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
s = sub.add_run('AI Lead Qualification Bot for Real Estate')
s.font.size = Pt(14)
s.font.color.rgb = RGBColor(0x44, 0x44, 0x44)
s.italic = True

doc.add_paragraph()
meta = doc.add_paragraph()
meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
meta.add_run('Prepared by: [Your Name]     |     Date: April 2026     |     For: [Client Company Name]')
meta.runs[0].font.size = Pt(10)
meta.runs[0].font.color.rgb = RGBColor(0x88, 0x88, 0x88)

doc.add_paragraph()
doc.add_paragraph('─' * 80)

# ═══════════════════════════════════════════════════════════════
# SECTION 1 — THE PROBLEM
# ═══════════════════════════════════════════════════════════════
heading1('1.  The Problem You Are Facing Right Now')
body(
    'Your sales agents spend a large portion of their day following up on leads who are not serious buyers. '
    'By the time an agent gets on a call, they often do not know:'
)
bullet('What the buyer actually wants')
bullet('What their budget is')
bullet('How serious they are')
bullet('Whether they have already decided somewhere else')
body('This wastes time, reduces conversions, and burns out your best agents on cold leads.')

# ═══════════════════════════════════════════════════════════════
# SECTION 2 — THE SOLUTION
# ═══════════════════════════════════════════════════════════════
heading1('2.  What I Am Proposing')
body(
    'An AI-powered Lead Qualification Bot that works on WhatsApp 24/7. It has a natural conversation '
    'with every incoming lead, collects all the key information your agents need, qualifies the lead '
    'automatically, and delivers a ready brief to your agent before the follow-up call.'
)
body('Your agents only spend time on leads that are already warm and informed.')

# ═══════════════════════════════════════════════════════════════
# SECTION 3 — HOW IT WORKS
# ═══════════════════════════════════════════════════════════════
heading1('3.  How It Works — Simple Flow')
steps = [
    ('Step 1', 'Lead sends a WhatsApp message'),
    ('Step 2', 'Bot starts a friendly conversation'),
    ('Step 3', 'Bot asks a structured set of questions (property type, location, budget, timeline, etc.)'),
    ('Step 4', 'All answers are stored in your database automatically'),
    ('Step 5', 'Lead is tagged as Hot / Warm / Cold based on responses'),
    ('Step 6', 'Summarizer Agent generates a pre-call brief for your agent'),
    ('Step 7', 'Agent calls the lead already knowing exactly what they need'),
]
add_table(['Step', 'What Happens'], steps)

# ═══════════════════════════════════════════════════════════════
# SECTION 4 — CONVERSATION FLOW
# ═══════════════════════════════════════════════════════════════
heading1('4.  What the Bot Conversation Looks Like')
body(
    'The bot does not bombard the user with a form. It has a natural back-and-forth conversation. '
    'It understands free-form replies — the user does not need to click buttons or type in a specific format. '
    'The conversation covers approximately 8 to 10 questions spread across three stages.'
)

heading2('Stage 1 — Understanding Intent')
body('The bot gently opens the conversation and identifies whether the user is buying, renting, or investing.')

heading2('Stage 2 — Capturing Requirements')
body(
    'The bot collects property preferences such as location, configuration, and budget. It does this '
    'conversationally — if the user says something like "somewhere around 50 to 60 lakhs," the bot '
    'understands and records it correctly.'
)

heading2('Stage 3 — Gauging Seriousness')
body(
    'The bot identifies the user\'s timeline and decision stage. This is what separates a hot lead from '
    'someone just browsing. At any point if the user asks to speak to a person, the bot hands off '
    'immediately and alerts your team.'
)

# ═══════════════════════════════════════════════════════════════
# SECTION 5 — WHAT YOUR TEAM GETS
# ═══════════════════════════════════════════════════════════════
heading1('5.  What Your Team Gets')

heading2('5.1  Lead Database')
body('Every conversation is stored with full details:')
bullet('User name and contact')
bullet('Property requirements')
bullet('Budget range')
bullet('Location preference')
bullet('Lead score — Hot / Warm / Cold')
bullet('Timestamp of conversation')

heading2('5.2  Pre-Call Agent Brief (Summarizer Agent)')
body('Before every follow-up call, your agent receives a clean summary. Example:')
q = doc.add_paragraph()
q.paragraph_format.left_indent = Inches(0.4)
qr = q.add_run(
    '"Rajesh Kumar is looking for a 3BHK in Baner or Wakad. Budget is ₹75–85 lakhs. '
    'Prefers ready-to-move. Wants to decide within 2 months. Has not visited any property yet. '
    'High intent lead."'
)
qr.italic = True
qr.font.size = Pt(11)
qr.font.color.rgb = RGBColor(0x33, 0x33, 0x99)
body('Your agent walks into every call fully prepared. No more cold introductions.')

heading2('5.3  24/7 Availability')
body(
    'The bot works at 2 AM on a Sunday. Every lead that messages you gets an immediate response — '
    'not a missed opportunity.'
)

# ═══════════════════════════════════════════════════════════════
# SECTION 6 — SUMMARIZER AGENT DEEP DIVE (NEW)
# ═══════════════════════════════════════════════════════════════
heading1('6.  Why the Summarizer Agent Changes Everything')
body(
    'The Summarizer Agent is the feature that directly impacts your sales team\'s performance. '
    'Here is what it does and why it matters:'
)

heading2('Before the Summarizer Agent — How It Works Today')
bullet('Lead sends a message on WhatsApp')
bullet('Agent calls them cold with zero context')
bullet('Agent spends 5-10 minutes asking basic questions the lead already answered online')
bullet('Lead feels frustrated — "I already told someone this"')
bullet('Agent cannot quickly assess if this is a serious buyer')
bullet('Conversion rate suffers')

heading2('After the Summarizer Agent — How It Will Work')
bullet('Lead completes the bot conversation on WhatsApp')
bullet('Summarizer Agent instantly creates a structured brief')
bullet('Agent receives the brief before picking up the phone')
bullet('Agent opens the call already knowing the buyer\'s name, budget, preferred location, and timeline')
bullet('Conversation feels personal and prepared — not scripted and cold')
bullet('Lead feels heard and valued from the very first second')
bullet('Agent closes faster because trust is already established')

heading2('What the Brief Looks Like for Your Agent')
perks = [
    ('Buyer Name',       'Rajesh Kumar'),
    ('Contact',          '+91 98XXXXXXXX'),
    ('Looking For',      '3BHK, Ready to Move'),
    ('Preferred Area',   'Baner, Wakad'),
    ('Budget',           '₹75 – 85 Lakhs'),
    ('Timeline',         'Decision within 2 months'),
    ('First Visit?',     'No site visit yet'),
    ('Lead Score',       'HOT — High Intent'),
    ('Agent Action',     'Call immediately. Offer a site visit this weekend.'),
]
add_table(['Field', 'Detail'], perks)

body(
    'Your agents stop wasting time on cold calls and start having meaningful conversations. '
    'That directly translates to more closings per agent per month.'
)

# ═══════════════════════════════════════════════════════════════
# SECTION 7 — SCOPE
# ═══════════════════════════════════════════════════════════════
heading1('7.  Scope of Work')

heading2('What Is Included')
bullet('AI bot with full conversational question flow (customized for your business)')
bullet('WhatsApp Business API integration')
bullet('Lead database — all data stored and accessible')
bullet('Automatic lead scoring (Hot / Warm / Cold)')
bullet('Summarizer Agent with pre-call brief for each lead')
bullet('Deployment and setup on your infrastructure')
bullet('2 weeks of post-launch support')
bullet('Monthly maintenance and monitoring')

heading2('What Is NOT Included')
bullet('WhatsApp Business API account fees (payable directly by you to Meta / provider)')
bullet('OpenAI API usage charges (payable directly by you)')
bullet('Cloud hosting charges (payable directly by you)')
bullet('Any feature outside the scope listed above')
body('Note: All third-party costs go directly from you to the provider. There is no markup from my side.')

# ═══════════════════════════════════════════════════════════════
# SECTION 8 — COMPARISON
# ═══════════════════════════════════════════════════════════════
heading1('8.  Why This Is Better Than a Basic Chatbot or Form')
add_table(
    ['Feature', 'Basic Contact Form', 'Button Chatbot', 'This AI Bot'],
    [
        ['User experience',         'Cold, impersonal',    'Rigid, frustrating',   'Natural conversation'],
        ['Data quality',            'Only what they fill', 'Limited options',       'Full context captured'],
        ['Lead scoring',            'Manual',              'Not possible',          'Automatic'],
        ['Agent pre-call brief',    'None',                'None',                  'Yes, auto-generated'],
        ['Available 24/7',          'Yes',                 'Yes',                   'Yes'],
        ['Handles free-text reply', 'No',                  'No',                    'Yes'],
        ['Saves agent time per call','No',                 'No',                    '10-15 minutes per lead'],
    ]
)

# ═══════════════════════════════════════════════════════════════
# SECTION 9 — INVESTMENT (UPDATED WITH BREAKDOWN)
# ═══════════════════════════════════════════════════════════════
heading1('9.  Investment')

body('The complete package is broken down transparently below:')

add_table(
    ['Component', 'What It Covers', 'Price'],
    [
        ['AI Bot + Question Flow + WhatsApp Integration',
         'Conversational bot, 8-10 question flow, natural language understanding, WhatsApp setup',
         '₹30,000'],
        ['Lead Database + Automatic Lead Scoring',
         'Persistent database, full conversation history, Hot/Warm/Cold tagging',
         '₹7,000'],
        ['Summarizer Agent + Pre-Call Brief',
         'AI-generated agent brief after every lead conversation, structured report per lead',
         '₹6,000'],
        ['Total', '', '₹43,000'],
    ],
    highlight_last=True
)

p = doc.add_paragraph()
p.add_run('Each component above can be discussed individually based on your requirements.').italic = True
p.runs[0].font.size = Pt(10)
p.runs[0].font.color.rgb = RGBColor(0x55, 0x55, 0x55)
doc.add_paragraph()

add_table(
    ['Item', 'Amount'],
    [
        ['Monthly Maintenance and Support', '₹2,000 / month'],
    ]
)

body('Payment Terms: 50% on agreement, 50% on delivery before go-live.')
body('Timeline: 2 to 3 weeks from the date of kickoff.')

# ═══════════════════════════════════════════════════════════════
# SECTION 10 — NEXT STEPS (UPDATED WITH OPEN NEGOTIATION LINE)
# ═══════════════════════════════════════════════════════════════
heading1('10.  Next Steps')
body(
    'This proposal is open for discussion. If you have questions on the scope, the conversation flow, '
    'or the technical setup — I am happy to walk you through it on a call.'
)
body(
    'If you would like to move ahead, we can finalize the scope document, sign a simple agreement, '
    'and begin within the week.'
)

# Highlighted negotiation note
p = doc.add_paragraph()
run = p.add_run(
    'The negotiation and discussion channel is always open. '
    'If any part of this proposal needs to be adjusted, modified, or discussed further — '
    'please feel free to reach out directly. I am here to make this work for both sides.'
)
run.bold = True
run.font.size = Pt(11)
run.font.color.rgb = RGBColor(0x1A, 0x1A, 0x2E)
p.paragraph_format.space_before = Pt(8)
p.paragraph_format.space_after  = Pt(8)

body('Looking forward to hearing your thoughts.')

doc.add_paragraph()
body('[Your Name]')
body('[Your Contact / Email / WhatsApp]')

doc.add_paragraph()
doc.add_paragraph('─' * 80)
note = doc.add_paragraph(
    'This proposal is valid for 7 days from the date of sending. '
    'Pricing and timeline are subject to change based on any modifications to scope discussed during negotiation.'
)
note.runs[0].font.size = Pt(9)
note.runs[0].italic = True
note.runs[0].font.color.rgb = RGBColor(0x99, 0x99, 0x99)

out = r'd:\laik-multi-bot-system\AI_Lead_Qualification_Bot_Proposal.docx'
doc.save(out)
print(f'Saved: {out}')
