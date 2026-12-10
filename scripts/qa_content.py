"""Sourced question and answer content for /qa/. Every fact comes from a page named in SRC.

Roster facts are computed from data/honorees.json (checked against nrha.com/hall-fame/).
Other facts come from NRHA pages read on December 10, 2026. Where a source gives no answer,
nothing is stated.
"""
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / 'data/honorees.json').read_text())
ROWS = DATA['honorees']
HOF = [r for r in ROWS if r['category'] != 'award']
AWD = [r for r in ROWS if r['category'] == 'award']

NEWS = 'https://nrha.com/news/'
SRC = {
 'roster': ("NRHA, Hall of Fame roster", "https://nrha.com/hall-fame/"),
 'mile': ("NRHA, Milestones", "https://nrha.com/milestones/"),
 'hof26': ("NRHA, 2026 Hall of Fame inductees", NEWS + "national-reining-horse-association-announces-2026-hall-of-fame-inductees/"),
 'hof25': ("NRHA, 2025 Hall of Fame inductees and Lifetime Achievement honorees", NEWS + "national-reining-horse-association-announces-2025-hall-of-fame-inductees-and-dale-wilkinson-lifetime-achievement-award-honorees/"),
 'award26': ("NRHA, Dan Huss and Duane Latimer Lifetime Achievement Award", NEWS + "national-reining-horse-association-honors-dan-huss-and-duane-latimer-with-dale-wilkinson-lifetime-achievement-award/"),
 'crit': ("NRHA, Hall of Fame selection and criteria (PDF)", "https://nrha.com/wp-content/uploads/2025/07/HOF_Selection_and_Criteria_Form_2025.pdf"),
 'lcrit': ("NRHA, Lifetime Achievement Award criteria (PDF)", "https://nrha.com/wp-content/uploads/2025/07/lifetimecriteria.pdf"),
 'forms': ("NRHA, Forms", "https://nrha.com/forms/"),
}

CATS = {
 'basics': ("Hall of Fame Basics", "What the NRHA Hall of Fame is, who runs it and when it was founded."),
 'selection': ("Selection and Nominations", "How people and horses are nominated and chosen, from NRHA's published criteria."),
 'lifetime': ("Lifetime Achievement Award", "The Dale Wilkinson Lifetime Achievement Award, which is separate from Hall of Fame induction."),
 'roster': ("The Roster in Numbers", "Counts and patterns computed from NRHA's official roster."),
 'classes': ("Class by Class", "Who NRHA lists for each induction year."),
 'profiles': ("People and Horses", "Sourced profiles of honorees named in NRHA announcements and milestones."),
 'history': ("Reining History", "Dates and firsts from NRHA's published milestones."),
}

BY = {r['name'] + '|' + r['category']: r for r in ROWS}
def row(name, cat=None):
    c = [r for r in ROWS if r['name'] == name and (cat is None or (r['category'] == 'award') == (cat == 'award'))]
    assert len(c) == 1, (name, cat, len(c))
    return c[0]
def A(name, cat=None):
    r = row(name, cat)
    return '<a href="/%s">%s</a>' % (r['path'] if 'path' in r else (('lifetime-achievement/' if r['category'] == 'award' else 'hall-of-fame/') + r['slug'] + '/'), r['name'])
def link_names(rows):
    return ', '.join('<a href="/%s%s/">%s</a>' % ('lifetime-achievement/' if r['category'] == 'award' else 'hall-of-fame/', r['slug'], r['name']) for r in rows)

def kind(r): return {'person': 'person or organization', 'horse': 'horse', 'award': 'Lifetime Achievement recipient'}[r['category']]

QA = []
def q(cat, slug, question, label, short, paras, keys):
    QA.append((cat, slug, question, label, short, paras, keys))

def _sur(n):
    n = n.replace('Dr. ', '').split(',')[0].replace(' DVM', '')
    return n.split()[-1]
_sn = defaultdict(list)
for _r in HOF:
    if _r['category'] == 'person' and ' & ' not in _r['name'] and _r['name'] != 'American Quarter Horse Association':
        _sn[_sur(_r['name'])].append(_r)
REPEATS = sorted(((k, sorted(v, key=lambda r: r['year'])) for k, v in _sn.items() if len(v) > 1), key=lambda kv: (-len(kv[1]), kv[0]))
n_people = sum(r['category'] == 'person' for r in ROWS)
n_horses = sum(r['category'] == 'horse' for r in ROWS)
n_award = len(AWD)

# ------------------------------------------------------------------ basics
q('basics', 'what-is-the-nrha-hall-of-fame', 'What is the NRHA Hall of Fame?', 'What the NRHA Hall of Fame Is',
  "NRHA calls its Hall of Fame the sport's most prestigious honor. It recognizes people and horses with a lasting impact on the association and reining.",
  ["NRHA's Hall of Fame page says it recognizes individuals and horses whose lasting accomplishments and contributions have had a profound impact on the association and the sport. It names the Reining Horse Foundation as the official project behind it.",
   "The roster has three sections: people, horses and the Dale Wilkinson Lifetime Achievement Award. This archive follows NRHA's roster and keeps the award separate from Hall of Fame induction."],
  ['roster'])
q('basics', 'is-this-the-official-nrha-hall-of-fame', 'Is this site the official NRHA Hall of Fame?', 'Is This the Official Hall of Fame?',
  "No. This is an independent editorial archive from Bridle & Bit that follows NRHA's published roster. It is not affiliated with or endorsed by NRHA.",
  ["The site footer states that it is an independent editorial archive presented by Bridle & Bit and not affiliated with or officially endorsed by NRHA. Each profile and answer links to the NRHA page it relies on.",
   "For the official roster, nominations and criteria, use NRHA's own Hall of Fame page."],
  ['roster'])
q('basics', 'who-runs-the-nrha-hall-of-fame', 'Who runs the NRHA Hall of Fame?', 'Who Runs the NRHA Hall of Fame',
  "NRHA's Hall of Fame page calls it an official project of the Reining Horse Foundation. An NRHA advisory committee screens nominees, and a vote decides.",
  ["The Hall of Fame page names the Reining Horse Foundation as the official project owner. NRHA's selection form says the NRHA Hall of Fame Advisory Committee screens nominees, and the final slate goes to the NRHA Board and previous Hall of Fame inductees.",
   "The Foundation is also the beneficiary of the annual Sliders' Night Out, where honorees are recognized."],
  ['roster', 'crit', 'award26'])
q('basics', 'when-was-the-nrha-hall-of-fame-established', 'When was the NRHA Hall of Fame established?', 'When the Hall of Fame Began',
  "NRHA's milestones page lists the Hall of Fame as established in 1986, the year the Futurity moved from Columbus to Oklahoma City.",
  ["The 1986 entries on NRHA's milestones page include the Futurity's move to Oklahoma City, the first Arbuckle Trophy, the Hall of Fame, youth classes and the first Freestyle Reining.",
   "NRHA's roster begins with Dale Wilkinson in 1986. The next class on the roster is 1988."],
  ['mile', 'roster'])
q('basics', 'who-was-the-first-nrha-hall-of-fame-inductee', 'Who was the first NRHA Hall of Fame inductee?', 'First Hall of Fame Inductee',
  "Dale Wilkinson was the first NRHA Hall of Fame inductee, in 1986. NRHA's roster lists him alone for that year and names its lifetime award for him.",
  ["NRHA's Hall of Fame page begins its people list with Dale Wilkinson in 1986, and its 2025 announcement calls him the Hall of Fame's first inductee. Read his record: %s." % A('Dale Wilkinson'),
   "The Dale Wilkinson Lifetime Achievement Award is named for him."],
  ['roster', 'hof25'])
q('basics', 'who-was-dale-wilkinson', 'Who was Dale Wilkinson?', 'Who Was Dale Wilkinson',
  "NRHA calls Dale Wilkinson the father of modern-day reining. He rode Pocorochie Bo to win the first NRHA Futurity in 1966 and was the first inductee.",
  ["NRHA's 2025 announcement describes him as a founding NRHA member, a multiple NRHA Futurity champion and the Hall of Fame's first inductee. Its milestones page lists the first Futurity, held in Columbus, Ohio, with 24 entries and a $10,500 purse, won by Wilkinson and Pocorochie Bo.",
   "Dan Huss's 2026 award announcement says Huss attended Findlay College in 1979 and studied under Wilkinson there."],
  ['hof25', 'mile', 'award26'])
q('basics', 'does-the-hall-of-fame-include-horses', 'Does the NRHA Hall of Fame include horses?', 'Horses in the Hall of Fame',
  "Yes. NRHA's roster has a horses section. This archive counts %d horses among its %d Hall of Fame records, from Continental King in 1988 to the class of 2026." % (n_horses, len(HOF)),
  ["NRHA's Hall of Fame page says it recognizes individuals and horses. The oldest horse listing on the roster is Continental King (1988), and the newest are Americasnextgunmodel and This Chicsdundreamin (2026).",
   "See the <a href=\"/horses/\">horses page</a> for the full list."],
  ['roster'])
q('basics', 'where-is-the-nrha-hall-of-fame', 'Where is the NRHA Hall of Fame located?', 'Where the Hall of Fame Is',
  "NRHA's milestones say NRHA, the Reining Horse Foundation and the Hall of Fame moved into a new Oklahoma City headquarters at 3021 West Reno in 2015.",
  ["NRHA's own pages give its address as 3021 W. Reno Ave., Oklahoma City, OK 73107. Check NRHA before visiting, because this site does not state visiting hours or whether exhibits are open.",
   "The annual Futurity has been held in Oklahoma City since 1986, according to the milestones page."],
  ['mile', 'roster'])
q('basics', 'when-are-hall-of-fame-honorees-recognized', 'When are Hall of Fame honorees recognized?', 'When Honorees Are Recognized',
  "NRHA recognizes honorees at Sliders' Night Out, presented by Toyon Ranch. The 2026 event is December 2 in Oklahoma City during the Futurity.",
  ["NRHA's 2026 announcement gives December 2, 2026 at Sliders' Night Out, held during the 2026 Foals R Us NRHA Futurity & Adequan North American Affiliate Championships in Oklahoma City. The 2025 announcement gave Wednesday, December 3, 2025, without a city or venue.",
   "Reservations for 2026 are through the Reining Horse Foundation. Dates can change, so confirm with NRHA."],
  ['hof26', 'hof25', 'roster'])
q('basics', 'what-do-hall-of-fame-honorees-receive', 'What do Hall of Fame honorees receive?', 'What Honorees Receive',
  "NRHA's roster page says Hall of Fame honorees are presented with a gold Lawson Trophy and a medallion as they are recognized with their class.",
  ["NRHA's milestones page lists a new Lawson trophy created by artist Mehl Lawson in 2023. NRHA's 2025 selection form separately describes an NRHA bronze trophy presented to a nominee's last known owner.",
   "The pages do not say how those descriptions fit together, so this site does not."],
  ['roster', 'mile', 'crit'])
q('basics', 'what-is-sliders-night-out', "What is Sliders' Night Out?", "Sliders' Night Out",
  "Sliders' Night Out, presented by Toyon Ranch, is where NRHA recognizes Hall of Fame honorees. NRHA says the 2026 event benefits the Reining Horse Foundation.",
  ["The 2026 Lifetime Achievement announcement says the event benefits the Reining Horse Foundation, NRHA's charitable arm, and that seats or tables can be reserved through the Foundation.",
   "NRHA's Hall of Fame page says honorees are recognized there each year."],
  ['award26', 'roster', 'hof26'])
q('basics', 'how-many-people-and-horses-are-in-the-hall-of-fame', 'How many people and horses are in the Hall of Fame?', 'How Many Hall of Fame Records',
  "This archive counts %d Hall of Fame records on NRHA's roster: %d people or organizations and %d horses. Joint listings count once." % (len(HOF), n_people, n_horses),
  ["The count is this site's tally of NRHA's roster, checked on October 28, 2026. NRHA's page does not state a total.",
   "Records are not unique people. Joint listings such as Dick & Barb Waltenberry and Jim & Pat Warren are one record each, and some people also appear as Lifetime Achievement recipients."],
  ['roster'])
q('basics', 'what-was-the-latest-hall-of-fame-class', 'What was the latest Hall of Fame class?', 'Latest Hall of Fame Class',
  "NRHA announced the class of 2026 on August 28, 2026: Mike Hancock, Tom McCutcheon, Bob Santagata and the mares Americasnextgunmodel and This Chicsdundreamin.",
  ["Recognition is scheduled for December 2, 2026 at Sliders' Night Out in Oklahoma City. NRHA's announcement describes the two horses as mares.",
   "Lifetime Achievement recipients Dan Huss and Duane Latimer were announced separately on August 30, 2026. Read the <a href=\"/hall-of-fame/2026-inductees/\">2026 class page</a>."],
  ['hof26', 'award26'])
q('basics', 'is-the-hall-of-fame-only-for-competitors', 'Is the Hall of Fame only for competitors?', 'Is It Only for Competitors?',
  "No. NRHA's people criteria honor contributions to the association, not mainly personal records as a competitor, breeder or owner.",
  ["NRHA's selection form says the people category honors those who contributed significantly to NRHA, and lists founding and growing the association, long-term service, financial support, mentorship and leadership as examples.",
   "The roster includes an organization, the American Quarter Horse Association, in its people section for 2008."],
  ['crit', 'roster'])

# ------------------------------------------------------------------ selection
q('selection', 'how-are-people-chosen-for-the-hall-of-fame', 'How are people chosen for the Hall of Fame?', 'How People Are Chosen',
  "Any NRHA member can nominate by June 1. An advisory committee screens nominees, and the Board and past inductees vote, needing two-thirds of votes cast.",
  ["That is from NRHA's selection and criteria form (the 2025 edition). It says the final slate goes to the NRHA Board and previous Hall of Fame inductees.",
   "Note: the form is dated 2025. NRHA may change its process, so check the current form."],
  ['crit'])
q('selection', 'what-are-the-criteria-for-people', 'What are the Hall of Fame criteria for people?', 'Criteria for People',
  "NRHA's people criteria honor those who contributed significantly to NRHA. A member nominee must have 20 years of good-standing membership.",
  ["It lists founding and growing NRHA, long-term service, financial support, mentorship and leadership as contributions that count. It says the category is not for those recognized mainly for personal accomplishments as competitors, breeders or owners.",
   "Nominees may be living or deceased."],
  ['crit'])
q('selection', 'what-are-the-criteria-for-horses', 'What are the Hall of Fame criteria for horses?', 'Criteria for Horses',
  "NRHA's form honors outstanding horses that improved reining. A horse must be 15 or older, or deceased, and may not be used to promote a bloodline for gain.",
  ["The form lists records and titles, earnings, the horse's impact on competitors and spectators, and the record of its offspring as considerations.",
   "NRHA's 2025 announcement for Best Stop cites offspring earnings and her pedigree, and its 2026 announcement for Americasnextgunmodel cites her Futurity title and offspring earnings."],
  ['crit', 'hof25', 'hof26'])
q('selection', 'who-can-nominate-for-the-hall-of-fame', 'Who can nominate someone for the Hall of Fame?', 'Who Can Nominate',
  "Any NRHA member can nominate a horse or an NRHA member by submitting it to the NRHA office. NRHA's forms page links people and horse nomination forms.",
  ["NRHA's forms page lists a criteria document, a horse nomination form and a people nomination form. Its Hall of Fame page encourages members to nominate people and horses who meet the criteria.",
   "The Hall of Fame page names Liz Kelsey at NRHA as the contact for nominations."],
  ['crit', 'forms', 'roster'])
q('selection', 'what-is-the-hall-of-fame-nomination-deadline', 'What is the Hall of Fame nomination deadline?', 'Nomination Deadline',
  "NRHA's form sets a June 1 deadline. If June 1 falls on a weekend, nominations are accepted through the end of the next business day.",
  ["The same deadline applies to the Dale Wilkinson Lifetime Achievement Award, according to its criteria document.",
   "Note: both documents are 2025 editions. Confirm the current year's deadline with NRHA."],
  ['crit', 'lcrit'])
q('selection', 'how-many-votes-does-an-inductee-need', 'How many votes does an inductee need?', 'Votes Needed to Be Inducted',
  "NRHA's selection form says inductees must be approved by a two-thirds majority of votes cast by the NRHA Board and previous Hall of Fame inductees.",
  ["The final slate goes to the NRHA Board and previous Hall of Fame inductees after the Hall of Fame Advisory Committee screens nominees.",
   "The form does not say how many votes are usually cast."],
  ['crit'])
q('selection', 'can-living-people-be-inducted', 'Can living people be inducted into the Hall of Fame?', 'Can Living People Be Inducted?',
  "Yes. NRHA's people criteria say a nominee may be either living or deceased. A horse must be at least 15 years old or may be deceased.",
  ["NRHA's form also suggests selecting at least one new horse and one new individual member each year, with consideration given to early NRHA members.",
   "These are the 2025 edition of NRHA's forms."],
  ['crit'])
q('selection', 'how-long-must-someone-be-an-nrha-member', 'How long must someone be an NRHA member to be inducted?', 'How Long Must They Be a Member?',
  "For people who are NRHA members, the criteria say they must have been members in good standing throughout their membership for 20 years before consideration.",
  ["The Lifetime Achievement Award is different: its criteria say nominees do not need to be NRHA members, competitors or breeders.",
   "Both are from NRHA's 2025 forms."],
  ['crit', 'lcrit'])
q('selection', 'how-old-must-a-horse-be-to-be-inducted', 'How old must a horse be to be inducted?', 'How Old Must a Horse Be?',
  "NRHA's horse criteria say the horse must be at least 15 years old or may be deceased. They also bar using the honor to promote a bloodline for gain.",
  ["The criteria say selection is not to be used to promote or publicize a particular bloodline for commercial gain.",
   "The newest horses on the roster, Americasnextgunmodel and This Chicsdundreamin, are described by NRHA as a 2009 mare and a 2004 mare."],
  ['crit', 'hof26'])
q('selection', 'where-are-the-hall-of-fame-nomination-forms', 'Where are the Hall of Fame nomination forms?', 'Nomination Forms',
  "NRHA's forms page links the criteria document, a horse nomination form, a people nomination form and the Lifetime Achievement criteria and form.",
  ["The forms page is the place NRHA's Hall of Fame page points to for the induction criteria.",
   "This site does not host or submit nominations."],
  ['forms', 'roster'])

# ------------------------------------------------------------------ lifetime
q('lifetime', 'what-is-the-dale-wilkinson-lifetime-achievement-award', 'What is the Dale Wilkinson Lifetime Achievement Award?', 'Dale Wilkinson Lifetime Award',
  "NRHA's award honors people who shaped reining's future. It was established in 2007 and named for Hall of Famer Dale Wilkinson.",
  ["NRHA's 2026 announcement describes Wilkinson as the father of modern-day reining. The award has its own section on NRHA's roster, separate from the people and horses lists.",
   "See the <a href=\"/lifetime-achievement/\">Lifetime Achievement archive</a>."],
  ['award26', 'hof25', 'roster'])
q('lifetime', 'is-lifetime-achievement-the-same-as-hall-of-fame', 'Is Lifetime Achievement the same as Hall of Fame induction?', 'Lifetime Award vs. Hall of Fame',
  "No. NRHA lists the Lifetime Achievement Award in its own section, and its criteria differ from Hall of Fame induction. This archive labels them separately.",
  ["The Lifetime Achievement criteria say nominees need not be NRHA members, competitors or breeders. The Hall of Fame people criteria ask member nominees for 20 years of good-standing membership.",
   "Some people have a record in both categories: %s. NRHA's selection form also says its Hall of Fame Committee and Board may award the Lifetime Achievement Award to a nominee instead of induction if they find it more fitting." % ', '.join(sorted({r['name'] for r in AWD} & {r['name'] for r in HOF}))],
  ['roster', 'lcrit', 'crit'])
q('lifetime', 'who-qualifies-for-the-lifetime-achievement-award', 'Who qualifies for the Lifetime Achievement Award?', 'Who Qualifies for the Lifetime Award',
  "NRHA's criteria say a nominee should have had a significant impact on reining, with a lasting impact on NRHA or the sport, irrespective of personal gain.",
  ["The criteria also say nominees should have shown they can bring new people into the sport, and need not be NRHA members, competitors or breeders.",
   "Any NRHA member can nominate by June 1."],
  ['lcrit'])
q('lifetime', 'how-are-lifetime-achievement-recipients-chosen', 'How are Lifetime Achievement recipients chosen?', 'How Lifetime Recipients Are Chosen',
  "Any NRHA member nominates by June 1. The Hall of Fame Committee presents a slate to the NRHA board, which chooses the recipients.",
  ["NRHA's criteria say winners are announced and presented with the award at the NRHA Hall of Fame Banquet. NRHA's 2026 announcement places the presentation at Sliders' Night Out.",
   "There is no limit on how many awards may be presented in a year."],
  ['lcrit', 'award26'])
q('lifetime', 'is-there-a-limit-on-lifetime-achievement-awards', 'Is there a limit on Lifetime Achievement awards each year?', 'Limit on Lifetime Awards Per Year',
  "No. NRHA's Lifetime Achievement criteria state that there is no limit on how many awards may be presented during a given year.",
  ["Years with two or more records on NRHA's roster: %s." % ', '.join(str(y) for y in sorted({r['year'] for r in AWD if sum(1 for x in AWD if x['year'] == r['year']) > 1})),
   "That list is this site's tally of NRHA's roster."],
  ['lcrit', 'roster'])
q('lifetime', 'who-received-the-first-lifetime-achievement-award', 'Who received the first Lifetime Achievement Award?', 'First Lifetime Achievement Award',
  "NRHA's milestones say Sally Brown received the inaugural award in 2007. Its roster lists her Lifetime Achievement honor under 2008.",
  ["The 2025 announcement says the award was established in 2007. This archive follows the roster year, 2008, for her Lifetime Achievement record. Her Hall of Fame record is dated 2020.",
   "Note: NRHA's milestones page and its roster give different years. This site shows both rather than choosing."],
  ['mile', 'roster', 'hof25'])
q('lifetime', 'who-received-the-2026-lifetime-achievement-award', 'Who received the 2026 Lifetime Achievement Award?', '2026 Lifetime Achievement Award',
  "NRHA announced Dan Huss and Duane Latimer on August 30, 2026, for recognition on December 2 at Sliders' Night Out in Oklahoma City.",
  ["NRHA's announcement says Huss has been a trainer, competitor, educator and mentor for more than four decades, and Latimer built an international career across North America and Europe. Read the records for %s and %s." % (A('Dan Huss'), A('Duane Latimer')),
   "The announcement does not give years for Latimer's titles, so none are stated here."],
  ['award26', 'roster'])
q('lifetime', 'who-received-the-2025-lifetime-achievement-award', 'Who received the 2025 Lifetime Achievement Award?', '2025 Lifetime Achievement Award',
  "NRHA's August 2025 announcement names Jeff Petska and Larry Kasten as 2025 Dale Wilkinson Lifetime Achievement Award honorees, recognized December 3.",
  ["Petska is described as the winningest Chef d'Equipe of the U.S., leading five consecutive World Equestrian Games gold medal wins. Kasten is described as an educator, judge and NRHA Futurity finalist.",
   "Read their records: %s and %s." % (A('Jeff Petska'), A('Larry Kasten'))],
  ['hof25', 'roster'])
q('lifetime', 'how-many-lifetime-achievement-recipients-are-there', 'How many Lifetime Achievement recipients are there?', 'How Many Lifetime Recipients',
  "This archive counts %d Lifetime Achievement records on NRHA's roster, listed by year from 2008 to 2026. They are not Hall of Fame records." % n_award,
  ["Joint listings, such as Jenifer Reynolds & Chris Cook in 2023, count as one record.",
   "The count is this site's tally. NRHA's page does not state a total."],
  ['roster'])
q('lifetime', 'who-has-received-the-lifetime-achievement-award', 'Who has received the Lifetime Achievement Award?', 'Lifetime Achievement Recipients',
  "NRHA's roster lists %d Lifetime Achievement records from 2008 to 2026, starting with Sally Brown and most recently Dan Huss and Duane Latimer." % n_award,
  ["By year: " + "; ".join("%s: %s" % (y, ', '.join(link_names([r]) for r in sorted([x for x in AWD if x['year'] == y], key=lambda x: x['name']))) for y in sorted({r['year'] for r in AWD})) + ".",
   "Years follow NRHA's roster listing."],
  ['roster'])
q('lifetime', 'which-people-have-both-a-hall-of-fame-and-lifetime-record', 'Who has both a Hall of Fame and a Lifetime Achievement record?', 'Records in Both Categories',
  "On NRHA's roster, Sally Brown and Jerry Kimmel each appear as Lifetime Achievement recipients and as Hall of Fame inductees.",
  ["Sally Brown: %s and %s. Jerry Kimmel: %s and %s." % (A('Sally Brown', 'award'), A('Sally Brown', 'person'), A('Jerry Kimmel', 'award'), A('Jerry Kimmel', 'person')),
   "Pat Warren is listed for Lifetime Achievement in 2014, and Jim & Pat Warren are listed together as Hall of Fame inductees in 2022. This archive keeps a separate record in each category."],
  ['roster'])

# ------------------------------------------------------------------ roster (computed)
cnt = defaultdict(lambda: Counter())
for r in HOF: cnt[r['year']][r['category']] += 1
tot = {y: sum(c.values()) for y, c in cnt.items()}
maxn = max(tot.values()); big = sorted(y for y, n in tot.items() if n == maxn)
mh = max(c['horse'] for c in cnt.values()); mh_years = sorted(y for y, c in cnt.items() if c['horse'] == mh)
noy = [y for y in range(1986, 2027) if y not in tot]
dec = Counter((r['year'] // 10) * 10 for r in HOF)
q('roster', 'which-years-had-the-largest-hall-of-fame-classes', 'Which years had the largest Hall of Fame classes?', 'Largest Hall of Fame Classes',
  "By this archive's tally of NRHA's roster, %s had the most Hall of Fame records: %d, counting people, organizations and horses." % (' and '.join(str(y) for y in big), maxn),
  ["The 1988 class lists %d people or organizations and %d horse. The 2011 class lists %d people and %d horses." % (cnt[1988]['person'], cnt[1988]['horse'], cnt[2011]['person'], cnt[2011]['horse']),
   "Counts are Hall of Fame records only and exclude Lifetime Achievement recipients."],
  ['roster'])
q('roster', 'which-years-had-no-hall-of-fame-inductees', 'Which years had no Hall of Fame inductees?', 'Years With No Inductees',
  "NRHA's roster lists no Hall of Fame inductee, in either its people or its horse section, for %s. Every other year from 1986 on has at least one." % ' and '.join(str(y) for y in noy),
  ["Many other years have only people or only horses. The people list marks several runs of years as having no inductees, including 1995 through 1999 in this archive's tally.",
   "This is a tally of NRHA's roster as checked October 28, 2026. Open the <a href=\"/hall-of-fame/\">Hall of Fame archive</a> to see each year."],
  ['roster'])
q('roster', 'how-many-hall-of-fame-records-per-decade', 'How many Hall of Fame records come from each decade?', 'Hall of Fame Records by Decade',
  "By this archive's tally, the roster has %s." % ', '.join('%d in the %ds' % (dec[d], d) for d in sorted(dec)),
  ["The 2020s count includes the announced class of 2026. Each record is one roster listing, and joint listings count once.",
   "Lifetime Achievement records are not included."],
  ['roster'])
q('roster', 'which-year-had-the-most-hall-of-fame-horses', 'Which year inducted the most horses?', 'Year With the Most Horses',
  "NRHA's roster lists the most horses, %d, in %s. No other class has that many. Every other class lists three horses or fewer." % (mh, ' and '.join(str(y) for y in mh_years)) if len(mh_years) == 1 else "NRHA's roster lists the most horses, %d, in %s." % (mh, ' and '.join(str(y) for y in mh_years)),
  ["The %d horses are %s." % (mh, ', '.join(r['name'] for r in HOF if r['year'] == mh_years[0] and r['category'] == 'horse')),
   "Counts are this archive's tally of the roster."],
  ['roster'])
q('roster', 'which-horses-are-in-the-nrha-hall-of-fame', 'Which horses are in the NRHA Hall of Fame?', 'Hall of Fame Horses',
  "NRHA's roster lists %d horses in the Hall of Fame, from Continental King in 1988 to Americasnextgunmodel and This Chicsdundreamin in 2026." % n_horses,
  ["By year: " + "; ".join("%s: %s" % (y, link_names(sorted([r for r in HOF if r['year'] == y and r['category'] == 'horse'], key=lambda r: r['name']))) for y in sorted({r['year'] for r in HOF if r['category'] == 'horse'})) + "."],
  ['roster'])
q('roster', 'who-are-the-people-in-the-nrha-hall-of-fame', 'Which people and organizations are in the Hall of Fame?', 'Hall of Fame People',
  "NRHA's roster lists %d people and organizations, starting with Dale Wilkinson in 1986 and including three announced for 2026." % n_people,
  ["By year: " + "; ".join("%s: %s" % (y, link_names(sorted([r for r in HOF if r['year'] == y and r['category'] == 'person'], key=lambda r: r['name']))) for y in sorted({r['year'] for r in HOF if r['category'] == 'person'})) + "."],
  ['roster'])
q('roster', 'are-couples-or-organizations-listed-together', 'Are couples or organizations listed together on the roster?', 'Joint and Organization Listings',
  "Yes. NRHA lists Dick & Barb Waltenberry (2004), Jim & Pat Warren (2022) and the American Quarter Horse Association (2008) in its people section.",
  ["This archive keeps joint listings together as NRHA publishes them, so each counts as one record. The Lifetime Achievement list also has a joint listing, Jenifer Reynolds & Chris Cook (2023).",
   "Links: %s, %s and %s." % (A('Dick & Barb Waltenberry'), A('Jim & Pat Warren'), A('American Quarter Horse Association'))],
  ['roster'])
q('roster', 'which-surnames-appear-more-than-once-on-the-roster', 'Which surnames appear more than once among Hall of Fame people?', 'Repeated Surnames Among People',
  "Bradley appears four times in NRHA's people list. Flarida, Horn, McCutcheon and McQuay appear twice. A shared surname does not show a family tie.",
  ["; ".join("%s: %s" % (k, ', '.join('%s (%d)' % (r['name'], r['year']) for r in v)) for k, v in REPEATS) + ".",
   "Note: the sources read state some relationships, such as Tim McQuay as Mandy McCutcheon's father in NRHA's milestones, but not the others, so this site does not say."],
  ['roster', 'mile'])
q('roster', 'which-horses-have-a-hall-of-fame-sire-or-dam', 'Which Hall of Fame horses are related to each other?', 'Related Hall of Fame Horses',
  "NRHA's 2025 announcement says Best Stop's pedigree includes five Hall of Fame inductees, including sire Custom Crome and dam Rest Stop.",
  ["All three are on the roster: %s, %s and %s. The announcement does not name the other three here." % (A('Best Stop'), A('Custom Crome'), A('Rest Stop')),
   "NRHA's 2026 announcement lists offspring for Americasnextgunmodel and This Chicsdundreamin, but not whether those offspring are inducted."],
  ['hof25', 'roster', 'hof26'])

# ------------------------------------------------------------------ classes (computed)
def class_q(y):
    ppl = sorted([r for r in HOF if r['year'] == y and r['category'] == 'person'], key=lambda r: r['name'])
    hor = sorted([r for r in HOF if r['year'] == y and r['category'] == 'horse'], key=lambda r: r['name'])
    parts = []
    if ppl: parts.append('%d %s' % (len(ppl), 'person or organization' if len(ppl) == 1 else 'people or organizations'))
    if hor: parts.append('%d %s' % (len(hor), 'horse' if len(hor) == 1 else 'horses'))
    names = [r['name'] for r in ppl + hor]
    cands = [
      "NRHA's roster lists %s for %d: %s." % (' and '.join(parts), y, ', '.join(names)),
      "NRHA's roster lists %s for %d, including %s." % (' and '.join(parts), y, ', '.join(names[:2])),
      "NRHA's roster lists %s for the %d Hall of Fame class." % (' and '.join(parts), y),
      "NRHA's roster lists %s for the %d class. Lifetime Achievement recipients are separate." % (' and '.join(parts), y),
    ]
    cands += [c + " Lifetime Achievement recipients are listed separately." for c in cands[:3]]
    cands += ["NRHA's roster lists %s for %d: %s. Lifetime Achievement is separate." % (' and '.join(parts), y, ', '.join(names))]
    short = next((c for c in cands if 120 <= len(c) <= 160), None)
    if short is None:
        short = cands[2] + " Lifetime Achievement recipients are listed separately. Names link to archive records."
    assert 120 <= len(short) <= 160, (y, len(short), short)
    paras = []
    if ppl: paras.append("People and organizations: %s." % link_names(ppl))
    if hor: paras.append("Horses: %s." % link_names(hor))
    aw = sorted([r for r in AWD if r['year'] == y], key=lambda r: r['name'])
    if aw: paras.append("Lifetime Achievement recipients listed for %d, which are separate from induction: %s." % (y, link_names(aw)))
    paras.append("Open the <a href=\"/hall-of-fame/%d-inductees/\">%d class page</a>." % (y, y))
    if y == 2026:
        paras.insert(0, "NRHA announced this class on August 28, 2026. Recognition is scheduled for December 2, 2026.")
    return ('classes', 'who-was-inducted-in-%d' % y, 'Who was inducted into the NRHA Hall of Fame in %d?' % y, '%d Hall of Fame Class' % y, short, paras, ['roster'] + (['hof26'] if y == 2026 else ['hof25'] if y == 2025 else []))
for y in sorted({r['year'] for r in HOF}):
    QA.append(class_q(y))

# ------------------------------------------------------------------ profiles
q('profiles', 'who-is-mike-hancock', 'Who is Mike Hancock?', 'Who Is Mike Hancock',
  "Mike Hancock, announced for the 2026 Hall of Fame, began reining in 1980, served two terms as NRHA President and is a Reining Horse Foundation donor.",
  ["NRHA's announcement says he has served NRHA for nearly four decades, has more than $437,000 in NRHA lifetime earnings and is a Double Platinum Lifetime Donor to the Reining Horse Foundation. It says he supports scholarships, youth development, historical preservation and charity.",
   "Read his record: %s." % A('Mike Hancock')], ['hof26'])
q('profiles', 'who-is-tom-mccutcheon', 'Who is Tom McCutcheon?', 'Who Is Tom McCutcheon',
  "Tom McCutcheon, announced for the 2026 Hall of Fame, is a World Equestrian Games gold medalist and a Two Million Dollar Rider who helped create the NRBC.",
  ["NRHA's announcement lists two-time World Equestrian Games Team Gold, Individual World Champion, NRHA Two Million Dollar Rider and Owner, AQHA World Champion and NRBC Champion. It says he helped create the National Reining Breeders Classic, co-founded the Legacy Sale and helped develop the NRHA Foal Nomination Program.",
   "NRHA's milestones also list him as the 2002 WEG individual silver medalist and the 2010 gold medalist. His record: %s." % A('Tom McCutcheon')], ['hof26', 'mile'])
q('profiles', 'who-is-bob-santagata', 'Who is Bob Santagata?', 'Who Is Bob Santagata',
  "Bob Santagata, announced for the 2026 Hall of Fame, has been an NRHA member since 2004, a Two Million Dollar Owner and a Futurity Impact Group founder.",
  ["NRHA's announcement calls him an NRHA Two Million Dollar Owner, Corporate Partner, founding member of the NRHA Futurity Impact Group and a Diamond Level Donor to the Reining Horse Foundation. He runs Santa Hill Ranch, which offers clinics and training for aspiring professionals.",
   "His record: %s." % A('Robert “Bob” Santagata')], ['hof26'])
q('profiles', 'who-is-americasnextgunmodel', 'Who is Americasnextgunmodel?', 'Who Is Americasnextgunmodel',
  "Americasnextgunmodel, by Gunner out of Cee Dun It Do It, won the 2012 NRHA Open Futurity with Casey Deary and joined the Hall of Fame class of 2026.",
  ["NRHA's announcement describes a 2009 mare owned by Arcese Quarter Horses USA and bred by David Silva Jr. Her Futurity winner's check was $165,000, her NRHA lifetime earnings are nearly $290,000 and her offspring have earned more than $1.7 million.",
   "It names Belissimo, an NRHA Futurity champion, and Americasnexttopgun, an NRHA Derby champion, as offspring. Her record: %s." % A('Americasnextgunmodel')], ['hof26'])
q('profiles', 'who-is-this-chicsdundreamin', 'Who is This Chicsdundreamin?', 'Who Is This Chicsdundreamin',
  "This Chicsdundreamin, known as Lexi, is a 2004 mare by Magnum Chic Dream out of Hermosa Dun It, selected for the 2026 Hall of Fame class.",
  ["NRHA's announcement says she earned nearly $125,000 in NRHA competition, showed at Open and Non Pro levels, and that her offspring earnings exceed $1 million. It lists Tinker With Dreams, Trashinyurdreams, Take Out The Trash and Trashy Dreams.",
   "Her owner is listed as Rhodes River Ranch and her breeder as Joe Hayes. Her record: %s." % A('This Chicsdundreamin')], ['hof26'])
q('profiles', 'who-is-cheryl-cody', 'Who is Cheryl Cody?', 'Who Is Cheryl Cody',
  "Cheryl Cody, a 2025 Hall of Fame inductee, is a lifetime NRHA member with over four decades of service and co-founder of Rein In Cancer.",
  ["NRHA's announcement calls her a writer, photographer and promoter, president of Rein In Cancer and head of Pro Management Inc., which provides management and marketing for top reining events. It says Rein In Cancer has helped raise millions for cancer patients in the horse industry.",
   "Her record: %s." % A('Cheryl Cody')], ['hof25'])
q('profiles', 'who-is-best-stop', 'Who is Best Stop?', 'Who Is Best Stop',
  "Best Stop, a 2025 Hall of Fame inductee, is described by NRHA as one of only 13 mares to produce offspring earning over $1 million.",
  ["NRHA's announcement says she produced 19 NRHA money earners and two Run For A Million champions, her son Best Shine and grandson Gunnastop. She is owned by Wagman Ranch Inc. and is by Custom Crome out of Rest Stop.",
   "Her record: %s." % A('Best Stop')], ['hof25'])
q('profiles', 'who-is-chexanicki', 'Who is Chexanicki?', 'Who Is Chexanicki',
  "Chexanicki, a 2025 Hall of Fame inductee, earned over $86,000 in NRHA competition, won multiple Non Pro titles and has offspring earning over $1 million.",
  ["NRHA's announcement says she is owned by Toyon Ranch LLC, an NRHA Corporate Partner, and was previously owned and shown by Sam Smith, Rick Ford and Kelle Smith. It names offspring Alpha Jac Sparrow, Chexi Chic, Rufanicki, Alpha Black, Boujee and Extra Vodoonicki.",
   "Her record: %s." % A('Chexanicki')], ['hof25'])
q('profiles', 'who-was-jeff-petska', 'Who was Jeff Petska?', 'Who Was Jeff Petska',
  "Jeff Petska, a 2025 Lifetime Achievement honoree, led five consecutive World Equestrian Games gold medal wins as the U.S. Chef d'Equipe.",
  ["NRHA's announcement says he began training horses at 13, rode until shortly before his death in 2022 and served on the NRHA Judges Committee, Board of Directors and Professionals Committee. With his wife Lisa he founded Whitesboro Equine Therapy.",
   "His record: %s." % A('Jeff Petska')], ['hof25'])
q('profiles', 'who-is-larry-kasten', 'Who is Larry Kasten?', 'Who Is Larry Kasten',
  "Larry Kasten, a 2025 Lifetime Achievement honoree, is an educator, AQHA and NRHA judge, NRHA Futurity finalist and Super Stakes Limited Open winner.",
  ["NRHA's announcement says he taught at West Texas State University, joined the University of Wisconsin–River Falls in 1973 and won the Limited Open division of the NRHA Super Stakes.",
   "His record: %s." % A('Larry Kasten')], ['hof25'])
q('profiles', 'who-is-dan-huss', 'Who is Dan Huss?', 'Who Is Dan Huss',
  "Dan Huss, a 2026 Lifetime Achievement honoree, won the 1987 NRHA Futurity Limited Open and the 2018 World Equestrian Games team gold and individual silver.",
  ["NRHA's announcement says he studied under Dale Wilkinson at Findlay College in 1979 and spent 19 years on the faculty of what is now the University of Findlay. It says that in 2018 at the AQHA World Championship Show he completed a bridleless run after an equipment malfunction.",
   "His record: %s." % A('Dan Huss')], ['award26'])
q('profiles', 'who-is-duane-latimer', 'Who is Duane Latimer?', 'Who Is Duane Latimer',
  "Duane Latimer, a 2026 Lifetime Achievement honoree, is a Canadian horseman, NRHA Futurity champion, Two Million Dollar Rider and WEG medalist.",
  ["NRHA's announcement says his career spans more than four decades across North America and Europe, and that he mentored non-professionals, youth riders, trainers and owners. NRHA's milestones list him as the 2006 WEG individual gold medalist and 2010 bronze medalist, and as the rider of The Great Whiz for the first $175,000 Open Futurity paycheck in 2003.",
   "His record: %s." % A('Duane Latimer')], ['award26', 'mile'])
q('profiles', 'who-is-bill-horn', 'Who is Bill Horn?', 'Who Is Bill Horn',
  "Bill Horn was inducted in 1992 and, per NRHA's milestones, was named the first Million Dollar Rider in 1995 at the Futurity in Oklahoma City.",
  ["NRHA's roster lists Bill Horn in the 1992 class. Paul Horn is listed in 1988; the sources read do not say whether they are related.",
   "His record: %s." % A('Bill Horn')], ['mile', 'roster'])
q('profiles', 'who-is-tim-mcquay', 'Who is Tim McQuay?', 'Who Is Tim McQuay',
  "Tim McQuay was inducted in 2000. NRHA's milestones list him as the first Two Million Dollar Rider (2005) and a 2006 World Equestrian Games silver medalist.",
  ["The milestones also say McQuay and his daughter Mandy McCutcheon won the Open and Non Pro divisions of the 2008 Futurity.",
   "His record: %s." % A('Tim McQuay')], ['mile', 'roster'])
q('profiles', 'who-is-shawn-flarida', 'Who is Shawn Flarida?', 'Who Is Shawn Flarida',
  "Shawn Flarida was inducted in 2011. NRHA's milestones list him as the first Three, Four, Five and Six Million Dollar Rider.",
  ["The milestones list those firsts in 2008, 2010, 2013 and 2017, and credit him with the 2002 World Equestrian Games individual gold. They also say he and Wimpys Little Chic were the first pair to win the Open Futurity, NRBC Open and Open Derby consecutively.",
   "His record: %s." % A('Shawn Flarida')], ['mile', 'roster'])
q('profiles', 'who-is-mandy-mccutcheon', 'Who is Mandy McCutcheon?', 'Who Is Mandy McCutcheon',
  "Mandy McCutcheon was inducted in 2011. NRHA's milestones say she was the first non-pro and first woman Million Dollar Rider, in 2007.",
  ["The milestones call her NRHA's tenth Million Dollar Rider. They also say she and her father Tim McQuay won the Non Pro and Open Futurity divisions in 2008.",
   "Her record: %s." % A('Mandy McCutcheon')], ['mile', 'roster'])
q('profiles', 'who-is-andrea-fappani', 'Who is Andrea Fappani?', 'Who Is Andrea Fappani',
  "Andrea Fappani was inducted in 2024. NRHA's milestones list him as the first international Open Futurity winner and NRHA's all-time leading rider.",
  ["The milestones say he won the Open Futurity in 2001 as its first international winner, and that in 2021 he became the first member to surpass $7 million in lifetime earnings. They list him as the first $8 million rider in 2023 and first $9 million rider in 2024.",
   "His record: %s." % A('Andrea Fappani')], ['mile', 'roster'])
q('profiles', 'who-is-eleuterio-arcese', 'Who is Eleuterio Arcese?', 'Who Is Eleuterio Arcese',
  "Eleuterio Arcese was inducted in 2004 and, per NRHA's milestones, was the first European member inducted into the Hall of Fame.",
  ["The milestones also say Arcese Quarter Horses USA became the first Two Million Dollar Owner in 2013 and the first $3 Million Owner in 2024. They do not say whether the two are connected, so this site does not.",
   "His record: %s." % A('Eleuterio Arcese')], ['mile', 'roster'])
q('profiles', 'who-is-sally-brown', 'Who is Sally Brown?', 'Who Is Sally Brown',
  "Sally Brown has two NRHA records: the first Lifetime Achievement Award, listed under 2008, and Hall of Fame induction in 2020.",
  ["NRHA's milestones say she received the inaugural Dale Wilkinson Lifetime Achievement Award in 2007. The roster lists the award under 2008.",
   "Records: %s and %s." % (A('Sally Brown', 'award'), A('Sally Brown', 'person'))], ['mile', 'roster'])
q('profiles', 'what-is-hollywood-jac-86-known-for', 'What is Hollywood Jac 86 known for?', 'Hollywood Jac 86',
  "NRHA's milestones name Hollywood Jac 86 the first Million Dollar Sire, in 1994. The roster lists him as a 1993 Hall of Fame horse.",
  ["The milestones entry is the only fact about him on NRHA's page. Other sources were not read, so this site states nothing more.",
   "His record: %s." % A('Hollywood Jac 86')], ['mile', 'roster'])
q('profiles', 'what-is-hollywood-dun-it-known-for', 'What is Hollywood Dun It known for?', 'Hollywood Dun It',
  "Hollywood Dun It entered the Hall of Fame in 2000. NRHA's milestones list him as its first Three Million Dollar Sire (2002) and first Five Million (2007).",
  ["The milestones are the only source read for those firsts.",
   "His record: %s." % A('Hollywood Dun It')], ['mile', 'roster'])
q('profiles', 'what-is-topsail-whiz-known-for', 'What is Topsail Whiz known for?', 'Topsail Whiz',
  "Topsail Whiz entered the Hall of Fame in 2003. NRHA's milestones follow him from a Two Million Dollar Sire in 2003 to a 12 Million Dollar Sire in 2018.",
  ["The milestones list Topsail Whiz becoming a Two Million Dollar Sire (2003), NRHA's #1 Leading Sire (2008), and the first Six (2009), Seven (2010), Eight (2011), Nine (2012), Ten (2014), 11 (2016) and 12 (2018) Million Dollar Sire.",
   "His record: %s." % A('Topsail Whiz')], ['mile', 'roster'])
q('profiles', 'what-is-wimpys-little-chic-known-for', 'What is Wimpys Little Chic known for?', 'Wimpys Little Chic',
  "Wimpys Little Chic joined the Hall of Fame in 2012. NRHA lists the horse and Shawn Flarida as the first to win the Futurity, NRBC and Derby Opens in a row.",
  ["That combination is listed under 2008. The milestones also list the first horse to break $400,000 (2009) and exceed $500,000 (2010) in NRHA lifetime earnings, and the first NRHA $2 Million Dam (2023).",
   "The record: %s." % A('Wimpys Little Chic')], ['mile', 'roster'])
q('profiles', 'what-is-spooks-gotta-whiz-known-for', 'What is Spooks Gotta Whiz known for?', 'Spooks Gotta Whiz',
  "Spooks Gotta Whiz joined the Hall of Fame in 2022. NRHA's milestones call him the first stallion to win all three of NRHA's major North American events.",
  ["The milestones say he won the Level 4 Open at the National Reining Breeders Classic and NRHA Derby consecutively with Shawn Flarida, and the NRHA Futurity Open Championship in 2010 with Jordan Larson.",
   "His record: %s." % A('Spooks Gotta Whiz')], ['mile', 'roster'])
q('profiles', 'what-is-gunner-known-for', 'What is Gunner known for?', 'Gunner',
  "Gunner entered the Hall of Fame in 2003. NRHA's milestones say he became its first 15 Million Dollar Sire in 2024, and he sired Americasnextgunmodel.",
  ["NRHA's 2026 announcement gives Americasnextgunmodel's breeding as Gunner x Cee Dun It Do It.",
   "His record: %s." % A('Gunner')], ['mile', 'hof26', 'roster'])
q('profiles', 'which-hall-of-fame-mares-were-leading-dams', 'Which Hall of Fame mares were named leading dam?', 'Hall of Fame Leading Dams',
  "NRHA's milestones name Taris Little Vintage all-time leading dam in 2013 and Miss Tinseltown in 2014. Both are on the Hall of Fame roster.",
  ["The milestones also list Ebony Shines as the first Million Dollar Dam in 2018 and Wimpys Little Chic as the first $2 Million Dam in 2023. The roster lists Taris Little Vintage (2008), Miss Tinseltown (2015) and Ebony Shines (2016).",
   "Records: %s, %s and %s." % (A('Taris Little Vintage'), A('Miss Tinseltown'), A('Ebony Shines'))], ['mile', 'roster'])

# ------------------------------------------------------------------ history
q('history', 'when-was-the-nrha-formed', 'When was the NRHA formed?', 'When NRHA Was Formed',
  "NRHA's milestones page says the National Reining Horse Association was formed in 1966 and incorporated on November 30 of that year.",
  ["The same year saw the first NRHA Futurity and the start of the Sire & Dam Program, per the milestones page.",
   "See the <a href=\"/history/\">reining history page</a>."], ['mile'])
q('history', 'where-was-the-first-nrha-futurity', 'Where was the first NRHA Futurity held?', 'First NRHA Futurity',
  "NRHA's milestones say the first Futurity was in Columbus, Ohio, in 1966, with 24 entries and a $10,500 purse. Dale Wilkinson won on Pocorochie Bo.",
  ["The winner received $2,400. The milestones also list a Futurity held in Sedalia, Missouri, in 1972, and the Futurity's move from Columbus to Oklahoma City in 1986.",
   "NRHA's news calls the 2026 Futurity the 60th."], ['mile', 'hof25'])
q('history', 'when-did-the-futurity-move-to-oklahoma-city', 'When did the Futurity move to Oklahoma City?', 'Futurity Moves to Oklahoma City',
  "NRHA's milestones say the Futurity moved from Columbus to Oklahoma City in 1986. NRHA's office relocated to Oklahoma City in 1998.",
  ["The Derby moved to Oklahoma City in 1994, according to the same page.",
   "The same year's entries list the Hall of Fame's establishment."], ['mile'])
q('history', 'when-was-the-first-nrha-derby', 'When was the first NRHA Derby?', 'First NRHA Derby',
  "NRHA's milestones list the first NRHA Maturity, now called the Derby, in 1980 in Raleigh, North Carolina. The Derby moved to St. Paul in 1985.",
  ["The first Superstakes was held in Northbrook, Illinois, in 1983. The Derby moved to Oklahoma City in 1994.",
   "The milestones page uses the phrase Maturity (Derby)."], ['mile'])
q('history', 'when-was-the-first-100000-futurity', 'When did the Futurity first pay $100,000?', 'First $100,000 Futurity Winner',
  "NRHA's milestones say Craig Johnson on Lucky Bay Glo was the first $100,000 Futurity winner in 1983. Todd Sommers earned $150,000 in 2000.",
  ["The milestones list Todd Sommers on Von Reminic as the first $150,000 Futurity winner (2000) and a guaranteed $175,000 for the Open champion in 2003, with Duane Latimer and The Great Whiz taking the first $175,000 paycheck.",
   "In 2021 the Level 4 Open championship paid $350,000 for the first time, to Casey Deary and Ten Thirty."], ['mile'])
q('history', 'when-did-reining-join-the-fei-and-weg', 'When did reining join the FEI and World Equestrian Games?', 'Reining at the FEI and WEG',
  "NRHA's milestones list reining accepted by the U.S. Equestrian Team in 1998, by the FEI in 2000 and approved for the 2002 World Equestrian Games.",
  ["The 2002 WEG in Jerez, Spain, had team medals for the U.S. (gold), Canada (silver) and Italy (bronze), and individual medals for Shawn Flarida (gold), Tom McCutcheon (silver) and Shawna Sapergia (bronze).",
   "The first FEI Reining World Championship was held in Manerbio, Italy, in 2008."], ['mile'])
q('history', 'who-has-won-weg-reining-medals', 'Who won the World Equestrian Games reining medals?', 'WEG Reining Medalists',
  "NRHA's milestones list individual medalists for 2002 (Flarida, McCutcheon, Sapergia), 2006 (Latimer, McQuay, Ralston) and 2010 (McCutcheon, Schmersal, Latimer).",
  ["They list gold for the U.S. team in 2002, 2006 and 2010. The 2006 individual medals came after a runoff, and the 2010 games were in Lexington.",
   "Medalists on the Hall of Fame or Lifetime rosters include %s, %s, %s, %s and %s." % (A('Shawn Flarida'), A('Tom McCutcheon'), A('Duane Latimer'), A('Tim McQuay'), A('Dan Huss'))], ['mile', 'award26'])
q('history', 'who-was-the-first-million-dollar-rider', 'Who was the first Million Dollar Rider?', 'First Million Dollar Rider',
  "NRHA's milestones name Bill Horn the first Million Dollar Rider, recognized at the NRHA Futurity in Oklahoma City in 1995. He was a 1992 inductee.",
  ["The milestones say Tim McQuay was the first Two Million Dollar Rider (2005), Shawn Flarida the first Three, Four, Five and Six Million Dollar Rider, and Andrea Fappani the first to pass $7 million in 2021.",
   "Mandy McCutcheon, NRHA's tenth Million Dollar Rider in 2007, was the first non-pro and the first woman."], ['mile'])
q('history', 'who-was-the-first-million-dollar-sire', 'Who was the first Million Dollar Sire?', 'First Million Dollar Sire',
  "NRHA's milestones name Hollywood Jac 86 the first Million Dollar Sire in 1994. Hollywood Dun It was the first Three Million Dollar Sire in 2002.",
  ["The milestones list Topsail Whiz as the first at six million (2009) through twelve million (2018), and Gunner as the first 15 Million Dollar Sire in 2024.",
   "Spat Olena was named the first European Million Dollar Sire in 2019."], ['mile'])
q('history', 'when-did-a-woman-first-win-the-nrha-derby-or-futurity', 'When did a woman first win the NRHA Derby or Futurity?', 'First Women Winners',
  "Per NRHA's milestones, Kelly Zweifel was the first woman to win the Derby (2006) and Kaci O'Rourke the first woman to win the Level 4 Open Futurity (2024).",
  ["Zweifel rode Master Snapper to the Derby Open, Intermediate Open and Limited Open divisions at one Derby, which the milestones call a first. O'Rourke won on The Firemen.",
   "Beth Himes became NRHA's first woman President in 2012."], ['mile'])
q('history', 'when-did-nrha-get-its-first-woman-president', 'Who was NRHA\'s first woman President?', 'First Woman NRHA President',
  "NRHA's milestones say Beth Himes served as NRHA's first woman President, in 2012. The page gives no further detail about her term or career.",
  ["The 2012 entries also list Spooks Gotta Whiz as the first stallion to win all three of NRHA's major North American events.",
   "The page does not say how long she served, so this site does not."], ['mile'])
q('history', 'which-horse-has-earned-the-most-in-nrha-history', 'Which horse has earned the most in NRHA history?', 'NRHA\'s Highest-Earning Horse',
  "NRHA's milestones say Down Right Amazing became its highest-earning horse in 2024 and, ridden by Casey Deary, the first above $1 million in 2025.",
  ["Casey Deary also rode Americasnextgunmodel, a 2026 Hall of Fame inductee, to the 2012 Open Futurity, according to NRHA's 2026 announcement.",
   "The milestones page does not give the exact total."], ['mile', 'hof26'])
q('history', 'when-did-nrha-celebrate-its-anniversaries', 'When did NRHA celebrate its 50th and 60th anniversaries?', 'NRHA Anniversaries',
  "NRHA's milestones list its 50th anniversary in 2016. NRHA's news calls the 2026 Futurity the 60th, and the milestones list the 40th for 2005.",
  ["The 2016 milestone also says the Reining Horse Sports Foundation celebrated 15 years and became the Reining Horse Foundation. NRHA's news item for the 2026 event reads \"The 60th Futurity,\" November 23 to December 5, 2026, at the OKC Fairgrounds.",
   "In 2015 the milestones list NRHA, the Foundation and the Hall of Fame moving into new Oklahoma City headquarters."], ['mile', 'hof25'])
q('history', 'how-large-is-the-futurity-purse', 'How large has the NRHA Futurity purse become?', 'Futurity Purse Records',
  "NRHA's milestones say the 2024 Open Futurity purse reached a record $2.26 million across Levels 1 to 4, with over $3 million paid to open and non-pro.",
  ["The milestones also list a record $1.6 million Derby payout in 2024 and a record $1.7 million Derby purse in 2025.",
   "The first Futurity, in 1966, had a $10,500 purse. Amounts are as stated on the milestones page."], ['mile'])
q('history', 'what-firsts-did-nrha-reach-in-europe', 'What firsts did reining reach in Europe?', 'Reining Firsts in Europe',
  "NRHA's milestones list a first NRHA-approved European event (1987), a first European inductee (2004) and a first European Million Dollar Sire (2019).",
  ["They also list the first NRHA European Futurity & Show in Kreuth, Germany (2009), Rudi Kronsteiner as the first European-based Million Dollar Rider (2011) and the European Futurity as the first European event with $1 million in added money (2024).",
   "Arcese's record: %s." % A('Eleuterio Arcese')], ['mile'])
q('history', 'how-large-is-nrha-membership', 'How large has NRHA membership grown?', 'NRHA Membership Milestones',
  "NRHA's milestones say membership topped 10,000 in 2000 and list its 60,000th member in 2009 and its 70,000th membership in 2011.",
  ["The page also lists the 50,000th competition license in 2008.",
   "It does not give a current membership figure, so none is stated here."], ['mile'])
q('history', 'what-judging-change-came-in-1985', 'How did NRHA judging change in 1985?', 'The 1985 Judging Change',
  "NRHA's milestones say a new judging system began in 1985, scoring maneuvers rather than assessing the overall run. The Derby also moved to St. Paul that year.",
  ["The Derby moved to St. Paul, Minnesota, the same year, and the milestones list the Hall of Fame's establishment in 1986.",
   "The milestones entry gives no further detail on the scoring."], ['mile'])

# ------------------------------------------------------------------ added with videos: honorees with roster facts only
_NEW_PEOPLE = ["Bob Loomis", "Mike Flarida", "Carol Rose", "Terry Thompson", "Clark Bradley", "Carol Trimmer", "Dell Hendricks", "Jose Vazquez",
               "Vaughn Zimmerman", "Bill Bradley", "Jack Brainard", "John Snobelen", "Roberto Cuoghi", "Colleen McQuay"]
_NEW_HORSES = ["Shining Spark", "Wimpys Little Step", "Dun It For Chex", "Snip O Gun", "Smart Chic Olena", "Mr Gun Smoke", "Smart Spook", "Custom Crome", "Magnum Chic Dream"]
_EXTRA = {
 'Wimpys Little Step': "NRHA's milestones list him as the youngest Two Million Dollar Sire to date (2010), the youngest Four Million Dollar Sire (2012) and NRHA's newest Five Million Dollar Sire (2013).",
 'Custom Crome': "NRHA's 2025 announcement names Custom Crome as the sire of 2025 inductee Best Stop.",
 'Magnum Chic Dream': "NRHA's 2026 announcement lists Magnum Chic Dream as the sire of Belissimo, an NRHA Futurity Champion, and of 2026 inductee This Chicsdundreamin.",
 'Mike Flarida': "NRHA's 2026 Lifetime Achievement announcement quotes him as an NRHA Hall of Famer speaking about Dan Huss.",
}
_EXTRA_KEYS = {'Wimpys Little Step': ['mile'], 'Custom Crome': ['hof25'], 'Magnum Chic Dream': ['hof26'], 'Mike Flarida': ['award26']}
def _slugify(n):
    import re
    return re.sub(r'[^a-z0-9]+', '-', n.lower()).strip('-')
def _new_q(name, horse):
    r = row(name, 'horse' if horse else 'person')
    sec = 'horse' if horse else 'people'
    cands = [
      "NRHA's roster lists %s in the Hall of Fame class of %d, in its %s section. The NRHA pages read give no biography beyond that." % (name, r['year'], sec),
      "NRHA's roster lists %s in the %d Hall of Fame class, in its %s section. The NRHA pages read give no further biography." % (name, r['year'], sec),
      "NRHA's roster lists %s in the %d Hall of Fame class, %s section. This site adds nothing the NRHA pages read do not state." % (name, r['year'], sec),
      "NRHA's roster lists %s in the Hall of Fame class of %d, in its %s section. This site adds nothing the NRHA pages read do not state." % (name, r['year'], sec),
    ]
    short = next((c for c in cands if 120 <= len(c) <= 160), None)
    assert short, (name, [len(c) for c in cands])
    paras = ["Read the full archive record: %s. See also the <a href=\"/hall-of-fame/%d-inductees/\">%d class page</a>." % (A(name, 'horse' if horse else 'person'), r['year'], r['year'])]
    keys = ['roster']
    if name in _EXTRA:
        paras.insert(0, _EXTRA[name]); keys = _EXTRA_KEYS[name] + keys
    paras.append("NRHA's roster does not carry a biography for this honoree, so the videos below are the added context. Their titles and channels come from YouTube.")
    if horse:
        return ('profiles', 'what-is-%s-known-for' % _slugify(name), 'What is %s known for?' % name, name, short, paras, keys)
    return ('profiles', 'who-is-%s' % _slugify(name), 'Who is %s?' % name, 'Who Is %s' % name, short, paras, keys)
for _n in _NEW_PEOPLE: QA.append(_new_q(_n, False))
for _n in _NEW_HORSES: QA.append(_new_q(_n, True))
