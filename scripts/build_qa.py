#!/usr/bin/env python3
"""Build the /qa/ section (hub, category pages, question pages) and tools/qa_records.json."""
import html
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_archive as B
from qa_content import QA, CATS, SRC

ROOT = B.ROOT
BASE = B.BASE
CHECKED = 'December 10, 2026'
VIDEOS = json.loads((ROOT / 'data/qa_videos.json').read_text(encoding='utf-8'))
VIDEO_JS = '<script>document.querySelectorAll(".qa-video").forEach(b=>b.addEventListener("click",()=>{const f=document.createElement("iframe");f.src="https://www.youtube-nocookie.com/embed/"+b.dataset.id+"?autoplay=1&rel=0";f.title=b.dataset.title;f.allow="autoplay; encrypted-media; picture-in-picture; fullscreen";f.allowFullscreen=true;f.loading="lazy";b.replaceWith(f)}));</script>'


def videos_html(slug):
    vids = [v for v in VIDEOS.get(slug, []) if v['status'] == 'approved']
    if not vids:
        return ''
    cards = ''.join(
        f'<div class="qa-video-card"><button type="button" class="qa-video" data-id="{v["id"]}" data-title="{B.esc(v["title"])}" aria-label="Play video: {B.esc(v["title"])}">'
        f'<img src="https://i.ytimg.com/vi/{v["id"]}/hqdefault.jpg" alt="" loading="lazy" width="480" height="360"><span class="qa-play" aria-hidden="true">&#9654;</span></button>'
        f'<p class="qa-video-title">{B.esc(v["title"])}<br><span>{B.esc(v["channel"])}</span></p></div>' for v in vids)
    return ('<section class="detail-section" style="margin-top:24px"><h2 class="detail-section-title">Videos</h2>'
            f'<div class="qa-videos">{cards}</div><p class="verified-note">Videos play from YouTube and belong to the channels named. This archive does not host or vouch for their content.</p></section>')
SUFFIX = ' | Reining Hall of Fame'


def plain(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip()


def check_meta(title, desc, where):
    full = title + len(SUFFIX) * ' '
    assert len(title) + len(SUFFIX) <= 60, (where, 'title', len(title) + len(SUFFIX), title)
    assert 120 <= len(desc) <= 160, (where, 'description', len(desc), desc)


def qa_url(cat, slug):
    return f'qa/{cat}/{slug}/'


def sources_html(keys):
    items = ''.join(f'<li><a href="{B.esc(SRC[k][1])}" rel="noopener">{B.esc(SRC[k][0])}</a></li>' for k in keys)
    return f'<section class="detail-section" style="margin-top:24px"><h2 class="detail-section-title">Sources</h2><ul class="qa-sources">{items}</ul><p class="verified-note">NRHA pages read {CHECKED}. This archive is independent and not affiliated with NRHA.</p></section>'


def question_page(item, group):
    cat, slug, question, label, short, paras, keys = item
    path = qa_url(cat, slug)
    check_meta(label, short, path)
    others = [x for x in group if x[1] != slug]
    idx = [x[1] for x in group].index(slug)
    near = (group[idx + 1:] + group[:idx])[:6]
    related = ''.join(f'<li><a href="/{qa_url(x[0], x[1])}">{B.esc(x[2])}</a></li>' for x in near)
    body = (
        f'<div class="detail-hero"><div class="detail-photo-container" style="height:210px"><div class="detail-photo-overlay"><h1 class="detail-name">{B.esc(question)}</h1></div></div></div>'
        f'<div class="detail-content"><p class="qa-crumb"><a href="/qa/">Questions &amp; Answers</a> &rsaquo; <a href="/qa/{cat}/">{B.esc(CATS[cat][0])}</a></p>'
        f'<div class="detail-narrative"><p class="qa-short"><strong>{B.esc(short)}</strong></p>'
        + ''.join(f'<p>{p}</p>' for p in paras) + '</div>'
        + videos_html(slug) + sources_html(keys)
        + f'<section class="detail-section" style="margin-top:24px"><h2 class="detail-section-title">More questions</h2><ul class="qa-related">{related}</ul></section>'
        + B.NAV + '</div>')
    if VIDEOS.get(slug):
        body = body + VIDEO_JS
    schema = {
        '@context': 'https://schema.org', '@type': 'FAQPage',
        'mainEntity': [{'@type': 'Question', 'name': question,
                        'acceptedAnswer': {'@type': 'Answer', 'text': plain(short + ' ' + ' '.join(paras))}}]}
    B.write(path + 'index.html', B.document(label, short, path, body, schema))


def category_page(cat, group):
    title = CATS[cat][0] + ' Q&A'
    cands = [f'{CATS[cat][1]} {len(group)} sourced answers from NRHA pages, in an independent Bridle & Bit archive.',
             f'{CATS[cat][1]} {len(group)} sourced answers from NRHA pages.',
             f'{CATS[cat][1]} {len(group)} sourced answers from NRHA pages, in an independent archive from Bridle & Bit.']
    desc = next((c for c in cands if 120 <= len(c) <= 160), cands[0])
    path = f'qa/{cat}/'
    check_meta(title, desc, path)
    rows = ''.join(f'<li><a href="/{qa_url(x[0], x[1])}">{B.esc(x[2])}</a></li>' for x in group)
    body = (f'<div class="detail-hero"><div class="detail-photo-container" style="height:210px"><div class="detail-photo-overlay"><h1 class="detail-name">{B.esc(CATS[cat][0])}</h1></div></div></div>'
            f'<div class="detail-content"><p class="qa-crumb"><a href="/qa/">Questions &amp; Answers</a></p><div class="detail-narrative"><p>{B.esc(CATS[cat][1])}</p></div>{B.NAV}'
            f'<ul class="qa-related">{rows}</ul><p class="verified-note">NRHA pages read {CHECKED}. This archive is independent and not affiliated with NRHA.</p></div>')
    B.write(path + 'index.html', B.document(title, desc, path, body))


def hub_page(groups):
    title = 'Hall of Fame Questions and Answers'
    desc = f'{sum(len(g) for g in groups.values())} sourced answers about the NRHA Hall of Fame: criteria, nominations, every class, honorees and reining history. Independent Bridle & Bit archive.'
    check_meta(title, desc, 'qa/')
    sections = ''
    for cat, group in groups.items():
        rows = ''.join(f'<a class="archive-row" data-search="{B.esc(x[2].lower())}" href="/{qa_url(x[0], x[1])}"><strong>{B.esc(x[2])}</strong></a>' for x in group)
        sections += (f'<section class="detail-section qa-cat" style="margin-top:24px"><h2 class="detail-section-title"><a href="/qa/{cat}/">{B.esc(CATS[cat][0])}</a> '
                     f'<span class="qa-count">{len(group)}</span></h2><p class="verified-note" style="margin-top:0">{B.esc(CATS[cat][1])}</p>{rows}</section>')
    total = sum(len(g) for g in groups.values())
    body = (f'<div class="detail-hero"><div class="detail-photo-container" style="height:210px"><div class="detail-photo-overlay"><h1 class="detail-name">Hall of Fame Questions and Answers</h1></div></div></div>'
            f'<div class="detail-content"><div class="detail-narrative"><p>Short, sourced answers about the NRHA Hall of Fame, its Dale Wilkinson Lifetime Achievement Award and the history around them. Each answer names the NRHA page it relies on, and anything NRHA does not state is left out.</p></div>{B.NAV}'
            f'<label for="qa-search">Find a question</label><input id="qa-search" class="archive-search" type="search" placeholder="Search questions" aria-controls="qa-results"><p id="qa-count" class="verified-note" aria-live="polite">{total} questions</p><div id="qa-results">{sections}</div>'
            f'<p class="verified-note">NRHA pages read {CHECKED}. This archive is independent and not affiliated with NRHA.</p></div>'
            '<script>const qi=document.getElementById("qa-search");qi.addEventListener("input",()=>{const q=qi.value.toLowerCase().trim();let n=0;document.querySelectorAll("#qa-results .archive-row").forEach(r=>{r.hidden=!r.dataset.search.includes(q);if(!r.hidden)n++});document.querySelectorAll(".qa-cat").forEach(s=>{s.hidden=!s.querySelector(".archive-row:not([hidden])")});document.getElementById("qa-count").textContent=n+" questions"});</script>')
    B.write('qa/index.html', B.document(title, desc, 'qa/', body))


def records(groups):
    out = []
    for cat, group in groups.items():
        for (c, slug, question, label, short, paras, keys) in group:
            out.append({
                'id': f'{c}/{slug}', 'category': CATS[c][0], 'slug': slug, 'url': f'{BASE}/{qa_url(c, slug)}',
                'question': question, 'answer_short': short, 'answer_full': ' '.join(plain(p) for p in paras),
                'sources': [{'title': SRC[k][0], 'url': SRC[k][1], 'type': 'nrha'} for k in keys],
                'videos': VIDEOS.get(slug, [])})
    return out


def build_qa():
    qa_dir = ROOT / 'qa'
    if qa_dir.exists():
        shutil.rmtree(qa_dir)
    slugs = [x[1] for x in QA]
    assert len(slugs) == len(set(slugs)), 'duplicate slug'
    groups = {c: [x for x in QA if x[0] == c] for c in CATS}
    assert all(groups.values())
    hub_page(groups)
    for cat, group in groups.items():
        category_page(cat, group)
        for item in group:
            question_page(item, group)
    recs = records(groups)
    (ROOT / 'tools').mkdir(exist_ok=True)
    (ROOT / 'tools/qa_records.json').write_text(json.dumps({'site': 'reininghalloffame.com', 'count': len(recs), 'records': recs}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    B.write_sitemap()
    print(f'Built {len(QA)} Q&A pages, {len(groups)} category pages and the /qa/ hub.')


if __name__ == '__main__':
    build_qa()
