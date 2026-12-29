#!/usr/bin/env python3
"""Take a Lattice packet and its selected incoming judgments together with all retained history.

Read-only with respect to the source. A second snapshot may be compared in
the same selection. No status policy is inferred from the input document.
"""
import argparse, sys, os
from html import escape
from pathlib import Path
from scenario import q, digest, encoded, validate
from core.document import loads, Fault, MAX_BYTES
from core.workspace import RevisionView
from core.review import assessment
from core.handoff import check_packet, MAX_PACKET

def read_source(path):
    with Path(path).open('rb') as f:
        return validate(loads(f.read(MAX_BYTES+1)))

def projection(doc,key,version=None,lock=None):
    opts=dict(budget=MAX_PACKET)
    if version is not None:
        opts['version']=version
    if lock is not None:
        opts['lock']=lock
    packet=q(doc,'packet',key,**opts)
    context=q(doc,'review-context',key,**opts)
    check_packet(packet,against=doc)
    if context['packetSha256']!=packet['sha256']:
        raise ValueError('Review refers to a different packet')
    if digest({k:v for k,v in context.items() if k!='sha256'})!=context['sha256']:
        raise ValueError('Review context digest mismatch')
    return dict(packet=packet,context=context)


def cited_history(view, output):
    """Follow exact pins from every stored output fork."""
    pending = [ref for ref in view.index if ref[0] == output]
    seen = set(pending)
    while pending:
        record = view.index[pending.pop()]
        for link in record['links']:
            target = link['to'], link['version']
            if target not in seen:
                seen.add(target)
                pending.append(target)
    return seen


def history(doc, current):
    """Join all retained, valid assessment revisions to the citation union."""
    packet = current['packet']
    view = RevisionView(doc, packet['lock'])
    subjects = cited_history(view, packet['output']['id'])
    selected = {(j['id'], j['version']) for j in current['context']['judgments']}
    rows = []
    for ref, record in view.index.items():
        item = assessment(view, record)
        if not item or (item['subject'], item['version']) not in subjects:
            continue
        rows.append(dict(id=ref[0], version=ref[1], author=item['author'],
                         subject=item['subject'], subjectVersion=item['version'],
                         outcome=item['outcome'], reason=record['body'],
                         inContext=ref in selected,
                         unsettled=ref[0] in view.unsettled or item['subject'] in view.unsettled))
    return rows


def archive_html(data):
    rows = data['history']
    objections = sum(j['outcome'] != 'Reviewed' for j in rows)
    parts = [f'<section><h2>Review history · {objections} Disagree or Revisit revisions</h2>',
             '<p>All retained output branches, including revisions outside the selected baseline. '
             'Counts are revisions, not votes. Unbound notes are excluded. An empty history cannot establish agreement.</p>']
    for j in rows:
        status = 'In selected context' if j['inContext'] else 'Outside selected context'
        if j['unsettled']:
            status += ' · unsettled'
        parts.append(f"""<article class="{'warn' if j['outcome'] != 'Reviewed' else ''}">
<strong>{escape(j['outcome'])}</strong> on {escape(j['subject'])}@{j['subjectVersion']} · {status}
<p><bdi>{escape(j['reason'])}</bdi></p><bdi>{escape(j['author'])}</bdi> · {escape(j['id'])}@{j['version']}</article>""")
    return ''.join(parts) + '</section>'


def pair(doc,key,earlier=None,lock=None):
    validate(doc)
    current=projection(doc,key,lock=lock)
    root=current['packet']['output']
    if earlier is None:
        earlier=root['parent']
    previous=None
    if earlier is not None:
        if earlier==root['version']:
            raise ValueError('Comparison version equals the selected version')
        previous=projection(doc,key,earlier,lock)
    return dict(format='finch/packet/v2', workspaceSha256=digest(doc),
                current=current, comparison=previous, history=history(doc, current), workspace=loads(encoded(doc)))

def verify(expected, path):
    # Reproject the trusted local source with caller-specified intent. The paired
    # file cannot supply its own acceptance criteria, root ID, lock or cutoff.
    wire=encoded(expected)
    with Path(path).open('rb') as f:
        if f.read(len(wire)+1)!=wire:
            raise ValueError('Pair differs from canonical source projection, review context, or workspace identity')
    return True

def readout(data):
    """Read-only, script-free HTML. Never treat record data as markup or URLs."""
    def h(s): return escape(str(s),quote=True)
    pieces=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>Finch · Lattice handoff</title><style>
*{box-sizing:border-box}body{max-width:870px;margin:auto;padding:32px 5%;background:#f7f6ef;color:#183c30;font:16px/1.55 system-ui;overflow-wrap:anywhere}
h1,h2{font:normal 34px/1.1 Georgia,serif}h2{font-size:26px}h3{margin-top:1.4em}section{background:#fffef9;border:1px solid #cfdbcd;border-radius:12px;padding:12px 24px;margin:26px 0}
small{font:600 12px monospace;text-transform:uppercase;letter-spacing:1px}code{font-size:13px}article{padding:12px 15px;background:#e7eee1;border-left:3px solid #2d7659;margin:12px 0}
p{white-space:pre-wrap}details{border-top:1px solid #d4dccc;padding:10px 0}summary{cursor:pointer}
.warn{background:#fbede1;border-color:#ae5631}bdi{unicode-bidi:isolate}pre{white-space:pre-wrap;font:14px/1.4 monospace}
</style><body><small>Finch / Lattice · Local review</small><h1>Handoff and incoming reviews</h1>
<p>Read the cited material with the judgments on those exact revisions. A clean packet or an empty review list supplies no approval. Record text and reviewer names are unverified. This receipt makes no decision about evidential sufficiency.</p>''']
    pieces.append('<strong>Canonical workspace SHA-256</strong><br><code>'+h(data['workspaceSha256'])+'</code>')
    pieces.append(archive_html(data))
    for name,part in [('Selected output',data['current']),('Comparison in the same selection',data['comparison'])]:
        if part is None: continue
        p,c=part['packet'],part['context']
        r=p['output']
        def ref(row):
            return h(row['id'])+'@'+h(row['version'])
        pieces.append(f"<section><h2>{name}</h2><small>{ref(r)} · generation {p['generation']} · {h(p['lock'] or 'live')}</small>")
        pieces.append(f"<h3><bdi>{h(r['title'])}</bdi></h3><p><bdi>{h(r['body'])}</bdi></p>")
        pieces.append(f"<h3>Packet warnings ({len(p['warnings'])})</h3>")
        for warning in p['warnings']:
            state=' · canon unsettled' if warning['noCanon'] else ''
            head=warning['head'] if warning['head'] is not None else 'outside baseline'
            pieces.append(f"<article class=warn>{ref(warning)} · selected {h(head)}{state}</article>")
        if not p['warnings']:pieces.append('<p>No warning in this outgoing closure.</p>')
        pieces.append(f"<h3>Incoming assessments ({len(c['judgments'])})</h3>")
        for j in c['judgments']:
            extra=' · unsettled' if j['noCanon'] or j['subjectNoCanon'] else ''
            pieces.append(f"""<article><strong>{h(j['outcome'])}</strong> on {h(j['subject'])}@{j['subjectVersion']} · selected {j['subjectHead']}{extra}
<p><bdi>{h(j['reason'])}</bdi></p><bdi>{h(j['author'])}</bdi> · {ref(j)}</article>""")
        if not c['judgments']:pieces.append('<p>No selected, bound assessment was returned for these revisions.</p>')
        pieces.append(f"<h3>Exact records ({1+len(p['inputs'])})</h3>")
        for record in [r,*p['inputs']]:
            pieces.append(f"<details><summary>{ref(record)} · <bdi>{h(record['title'])}</bdi></summary><pre>{h(encoded(record).decode())}</pre></details>")
        pieces.append(f"<p>Packet<br><code>{p['sha256']}</code><br>Context<br><code>{c['sha256']}</code></p></section>")
    pieces.append('<p>The selected panels are narrower than the archive above. A comparison uses the same present workspace, including present heads unless a baseline was chosen. Other historical reviews can exist. Verify the JSON pair against your own source before relying on it.</p></body></html>')
    return ''.join(pieces).encode()

def main(args=None):
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('operation',choices=['packet','pair','verify','reader'])
    ap.add_argument('workspace',type=Path,help='complete Lattice JSON export')
    ap.add_argument('record',help='selected output ID')
    ap.add_argument('file',type=Path,help='new JSON or HTML file, or existing JSON pair for verify')
    ap.add_argument('--earlier',type=int,help='comparison version (default is selected output’s parent, if present)')
    ap.add_argument('--lock',help='exact baseline name (default live)')
    ap.add_argument('--include-workspace',action='store_true',
                    help='allow export of ALL records including unrelated and post-baseline data')
    a=ap.parse_args(args)
    if a.operation in ('pair','packet') and not a.include_workspace:
        ap.error('Finch v2 includes the entire workspace, even with --lock. Confirm with --include-workspace.')
    try:
        data=pair(read_source(a.workspace),a.record,a.earlier,a.lock)
        if a.operation=='verify':
            verify(data,a.file)
            print('MATCH · canonical pair and complete workspace identity')
        else:
            wire=encoded(data) if a.operation in ('packet','pair') else readout(data)
            with a.file.open('xb') as f:
                f.write(wire)
            print('Created',a.file.name,'·',len(wire),'bytes')
        print(len(data['history']), 'retained review revisions across all output branches')
        for key in ('current','comparison'):
            if data[key]:
                p=data[key]['packet']
                print(key,'v'+str(p['output']['version']),len(p['warnings']),'packet warnings,',
                      len(data[key]['context']['judgments']),'bound judgments')
        return 0
    except (OSError,ValueError,RuntimeError) as e:
        print('Finch stopped ·',str(e),file=sys.stderr)
        return 2

if __name__=='__main__':
    sys.exit(main())
