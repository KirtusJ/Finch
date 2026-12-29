"""Check a Finch packet in isolation. Never infers external source authenticity."""
import argparse
from pathlib import Path
from finch import pair, encoded, loads, MAX_BYTES, readout

from core.document import json_value

def inspect_packet(path, expected_workspace=None):
    limit = 20 * MAX_BYTES
    with path.open('rb') as stream:
        raw = stream.read(limit + 1)
    # Nested projections add container levels. pair() still enforces
    # the unchanged native depth and byte limits on the workspace itself.
    value = loads(raw, limit=limit, validate_value=lambda v: json_value(v, -6))
    p = value['current']['packet']
    other = value['comparison']
    earlier = other['packet']['output']['version'] if other is not None else None
    result = pair(value['workspace'], p['output']['id'], earlier, p['lock'])
    if encoded(result) != raw:
        raise ValueError('Noncanonical packet or mismatch with the embedded workspace')
    if expected_workspace is not None and result['workspaceSha256'] != expected_workspace:
        raise ValueError('Different workspace from the independently supplied digest')
    return result

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('packet', type=Path)
    ap.add_argument('--html', type=Path, help='create a script-free receipt')
    ap.add_argument('--expect-workspace', help='SHA-256 from a separate trusted channel')
    args = ap.parse_args()
    try:
        result = inspect_packet(args.packet, args.expect_workspace)
        print('Internally consistent. Source identity and completeness unverified.')
        print('Workspace SHA-256', result['workspaceSha256'])
        print('All retained review revisions across output branches, including outside baseline')
        for row in result['history']:
            print(ascii(row))
        if args.html:
            with args.html.open('xb') as out:
                out.write(readout(result))
    except (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError, RuntimeError) as exc:
        raise SystemExit('Cannot inspect packet ' + ascii(str(exc)))
