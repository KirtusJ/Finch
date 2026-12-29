"""Differential test of the offline workspace reader on valid Lattice documents.

Run python3 -B test_reader.py [Finch.html] with Playwright and a built
LATTICE_ROOT. Set CHROME to use an existing Chromium executable. The test
passes parsed objects to finchPreview, bypassing the file picker and raw
decoder. It covers closure membership, warnings and judgments. It omits
presentation order, general import validity and the meaning of prose.
"""
import argparse
from collections import Counter
from copy import deepcopy
from dataclasses import dataclass
import os
from pathlib import Path

from playwright.sync_api import Error as BrowserError, sync_playwright

from scenario import (LATTICE, LOCK, ROOT, batch, encoded, make_base, q, repin,
                      state, validate)
from core.document import Fault, loads
from core.first_light import sample as first_light
from core.handoff import MAX_PACKET


@dataclass(frozen=True)
class Probe:
    label: str
    doc: dict
    output: str = 'handoff'
    version: int | None = None
    lock: str | None = None


def finch():
    base = make_base()
    for mask in range(128):
        yield Probe(f'withdrawal {mask:03d}', state(mask, base))
    fixed = repin(state(34, base))
    yield Probe('re-pinned', fixed)
    yield Probe('historical handoff', fixed, version=1)
    yield Probe('frozen selection', fixed, lock=LOCK)
    yield Probe('current revision against frozen heads', fixed, version=2, lock=LOCK)
    yield Probe('returned assessment', loads((ROOT / 'lab/assessment.json').read_bytes()))


def generated():
    base = make_base()
    # An unbound middle revision cannot be repaired by copying a component.
    # A sibling with the original parent has a different assessment history.
    binding = q(base, 'show', 'dissent')['components']
    detached = batch(base, [dict(op='revise', id='dissent', components=[])], '21:00')
    yield Probe('review link without binding', detached)
    for name, change in [
        ('ambiguous bindings', dict(components=binding * 2)),
        ('wrong relation', dict(links=[dict(to='claim', type='uses')])),
        ('blank reason', dict(body=' \t\n\u0085')),
    ]:
        yield Probe(name, batch(base, [dict(op='revise', id='dissent', **change)], '21:00'))
    # A valid import can contain forward references. A review still needs its
    # original subject to predate it in the revision list, even at equal times.
    premature = deepcopy(base)
    revisions = premature['revisions']
    note = next(r for r in revisions if r['id'] == 'dissent')
    revisions.remove(note)
    revisions.insert(0, note)
    yield Probe('review before subject', premature)
    copied = batch(detached, [dict(op='revise', id='dissent', components=binding)], '21:01')
    yield Probe('copied binding on detached branch', copied)
    fork = batch(copied, [dict(op='revise', id='dissent', base=1,
                               title='Same objection', author='Copy editor')], '21:02')
    yield Probe('fork preserves original author', fork)
    edited = batch(fork, [
        dict(op='revise', id='dissent', body='Time needs review again.', author='Rin'),
        dict(op='revise', id='dissent', title='Timing', author='Copy editor')
    ], '21:03')
    yield Probe('last substantive author', edited, 'claim')
    for key in ('claim', 'dissent'):
        yield Probe(f'only {key} unsettled', batch(
            edited, [dict(op='canon', id=key, chosen=False)], '21:04'))
    pending = batch(edited, [
        dict(op='canon', id='claim', chosen=False),
        dict(op='canon', id='dissent', chosen=False),
        dict(op='lock', name='Pending')
    ], '21:04')
    yield Probe('unsettled subject and reviewer', pending)
    yield Probe('settled baseline under pending live heads', pending, lock=LOCK)
    settled = batch(pending, [dict(op='canon', id=k, chosen=True)
                              for k in ('claim', 'dissent')], '21:05')
    yield Probe('pending lock under settled live heads', settled, lock='Pending')

    # Reach two exact versions of a single ID and revisit the root via a loop.
    both = batch(repin(state(34, base)), [
        dict(op='create', id='second', title='New decision', kind='Assessment',
             body='Reopen the claim.', author='Kai',
             links=[dict(to='claim', version=2, type='reviews')],
             components=[dict(type='lattice/review/v1', subject='claim',
                              version=2, outcome='Revisit')]),
        dict(op='create', id='both', title='Compare both records', links=[
            dict(to='handoff', version=1, type='earlier'),
            dict(to='handoff', version=2, type='later'),
            dict(to='both', type='self')])
    ], '21:06')
    yield Probe('two claim revisions and a self-link', both, 'both')
    rollback = batch(both, [dict(op='select', id='claim', version=1)], '21:07')
    yield Probe('newer citation than selected head', rollback)
    moved = batch(both, [dict(
        op='revise', id='dissent', links=[dict(to='claim', version=2, type='reviews')],
        components=[dict(binding[0], version=2)])], '21:07')
    yield Probe('old review retargeted to a different subject version', moved)
    # A specifically requested revision may cite a source absent from the lock.
    late = batch(base, [
        dict(op='create', id='late', title='Added after the lock'),
        dict(op='revise', id='handoff', links=[dict(to='late')])
    ], '21:08')
    yield Probe('input outside baseline', late, version=2, lock=LOCK)


def upstream():
    # Use complete workspaces, including all history, never a saved packet.
    sources = [
        ('First Light', first_light(), 'send'),
        ('audit/delivery/guest.json', None, 'proof'),
        ('audit/delivery/combined.json', None, 'send'),
        ('examples/Coast.json', None, 'summary'),
        ('audit/atlas/ledger/gallery.json', None, 'guide'),
        ('audit/virgo/ledger/gallery.json', None, 'guide'),
        ('samples/nine-knocks.json', None, 'vote'),
        ('samples/observatory.json', None, 'paper'),
        ('samples/glass-bay.json', None, 'handoff'),
        ('samples/review/browser.json', None, 'action'),
        ('audit/workbench/Gallery.json', None, 'publish'),
    ]
    for name, doc, output in sources:
        if doc is None:
            doc = loads((LATTICE / name).read_bytes())
        yield Probe(name, doc, output)
        for lock in doc['locks']:
            if output in lock['heads']:
                yield Probe(name, doc, output, lock=lock['name'])
        for r in doc['revisions']:
            if r['id'] == output and r['version'] != doc['heads'][output]:
                yield Probe(name, doc, output, version=r['version'])


def native(probe):
    doc = validate(probe.doc)
    options = dict(budget=MAX_PACKET)
    if probe.version is not None:
        options['version'] = probe.version
    if probe.lock is not None:
        options['lock'] = probe.lock
    packet = q(doc, 'packet', probe.output, **options)
    context = q(doc, 'review-context', probe.output, **options)
    if context['packetSha256'] != packet['sha256']:
        raise AssertionError('Lattice returned a context for a different packet')
    return dict(records=[packet['output'], *packet['inputs']],
                warnings=packet['warnings'], judgments=context['judgments'])


def rows(field, values):
    if not isinstance(values, list):
        raise AssertionError(f'{field} must be an array')
    if field == 'records':
        values = [dict(id=r['id'], version=r['version']) for r in values]
    # Preserve duplicate counts and JSON type differences such as true versus 1.
    return Counter(encoded(v) for v in values)


def preview(page, probe):
    return page.evaluate(
        '''([text, id, version, lock]) =>
            window.finchPreview(JSON.parse(text), id, version, lock)''',
        [encoded(probe.doc).decode('utf-8'), probe.output, probe.version, probe.lock])


def check(page, probe):
    expected = native(probe)
    actual = preview(page, probe)
    for field, values in expected.items():
        want, got = rows(field, values), rows(field, actual[field])
        if want != got:
            missing = next(iter(want - got), b'')
            extra = next(iter(got - want), b'')
            raise AssertionError(f'{field} differ, expected {len(values)}, got {len(actual[field])}. '
                                 f'First missing {missing[:350]!r}, first extra {extra[:350]!r}')
    return Counter({k: len(v) for k, v in expected.items()})


def missing_selection(page):
    # The timing assessment exists in the file but did not exist at this lock.
    doc = first_light()
    for probe in (Probe('outside lock', doc, 'timing', 1, 'Print proof'),
                  Probe('missing revision', doc, 'send', version=42),
                  Probe('missing lock', doc, 'send', lock='No such lock')):
        try:
            native(probe)
        except Fault as err:
            if err.code != 'missing':
                raise
        else:
            raise AssertionError(f'Lattice unexpectedly resolved {probe.label}')
        try:
            preview(page, probe)
        except BrowserError as err:
            if 'Error: ' not in str(err) or 'TypeError:' in str(err) or 'ReferenceError:' in str(err):
                raise
        else:
            raise AssertionError(f'Browser unexpectedly resolved {probe.label}')
    print('PASS · both readers refused an absent output at a lock, a missing revision and a missing lock')


def run(html):
    options = {'executable_path': os.environ['CHROME']} if os.getenv('CHROME') else {}
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(**options)
        try:
            page = browser.new_page(offline=True)
            errors = []
            page.on('pageerror', lambda err: errors.append(str(err)))
            page.goto(html.resolve().as_uri())
            if not page.evaluate("typeof window.finchPreview === 'function'"):
                raise RuntimeError(f'No finchPreview in {html}. Browser errors {errors}')
            print('Chromium', browser.version)
            total = 0
            for suite in (finch, generated, upstream):
                stats = Counter()
                for probe in suite():
                    try:
                        stats.update(check(page, probe))
                    except Exception as exc:
                        raise AssertionError(
                            f'{probe.label}, output={probe.output}, '
                            f'version={probe.version}, lock={probe.lock!r}: {exc}') from exc
                    stats['queries'] += 1
                total += stats['queries']
                print(f"PASS · {suite.__name__} · {stats['queries']} queries, "
                      f"{stats['records']} records, {stats['warnings']} warnings, "
                      f"{stats['judgments']} judgments")
            missing_selection(page)
            if errors:
                raise AssertionError(f'Browser errors {errors}')
            print(f'PASS · {total} browser previews matched Lattice on all compared fields')
        finally:
            browser.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('html', type=Path, nargs='?', default=ROOT / 'Finch.html')
    run(parser.parse_args().html)
