"""Inventory every input file, hash it, and register what is declared but absent."""
import argparse
import hashlib
import json
import os
import sys

ROLES = {
    '.pdf': 'paper', '.tex': 'paper', '.md': 'paper', '.txt': 'text',
    '.py': 'code', '.ipynb': 'code', '.r': 'code', '.jl': 'code', '.sh': 'code',
    '.csv': 'data', '.tsv': 'data', '.json': 'data', '.npy': 'data',
    '.npz': 'data', '.h5': 'data', '.hdf5': 'data', '.xlsx': 'data',
    '.yaml': 'config', '.yml': 'config', '.toml': 'config', '.cfg': 'config',
    '.ini': 'config', '.log': 'log', '.out': 'log',
}


def sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(chunk), b''):
            h.update(b)
    return h.hexdigest()


def role_of(name):
    return ROLES.get(os.path.splitext(name)[1].lower(), 'unknown')


def walk(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if not d.startswith('.')]
        for name in sorted(filenames):
            yield os.path.join(dirpath, name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--input', default='/input')
    ap.add_argument('--work', default='/app/work')
    ap.add_argument('--case', default=None, help='case.json (default: search input)')
    ap.add_argument('--out', default=None)
    ap.add_argument('--skip-hash-over', type=int, default=200 * 1024 * 1024)
    a = ap.parse_args()

    out = a.out or os.path.join(a.work, 'inventory.json')
    os.makedirs(a.work, exist_ok=True)
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)

    case = a.case
    case_id = None
    if case and os.path.exists(case):
        try:
            cj = json.load(open(case, encoding='utf-8'))
            case_id = cj.get('case_id') or cj.get('id')
        except Exception:
            pass
    if case_id is None:
        for p in walk(a.input):
            if os.path.basename(p) == 'case.json':
                try:
                    cj = json.load(open(p, encoding='utf-8'))
                    case_id = cj.get('case_id') or cj.get('id')
                except Exception:
                    pass
                break
    case_id = case_id or os.path.basename(os.path.abspath(a.input))

    files, skipped = [], []
    for root in [a.input]:
        for p in walk(root):
            size = os.path.getsize(p)
            entry = {'path': os.path.relpath(p, a.input), 'bytes': size,
                     'role': role_of(p)}
            if size <= a.skip_hash_over:
                entry['sha256'] = sha256(p)
            else:
                skipped.append(entry['path'])
            files.append(entry)

    declared = []
    if a.case and os.path.exists(a.case):
        try:
            cj = json.load(open(a.case, encoding='utf-8'))
            for key in ('resources', 'materials', 'inputs', 'datasets'):
                for item in (cj.get(key) or []):
                    name = item if isinstance(item, str) else (item.get('name') or item.get('path'))
                    if name:
                        declared.append(name)
        except Exception:
            pass
    names = {os.path.basename(f['path']) for f in files}
    missing = [{'item': d, 'declared_in': 'case.json', 'status': 'absent'}
               for d in declared if os.path.basename(str(d)) not in names]

    doc = {'case_id': case_id, 'root': [a.input],
           'files': files, 'missing': missing,
           'unhashed_due_to_size': skipped,
           'counts': {'files': len(files), 'missing': len(missing)}}
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    print('inventory: %d files, %d missing -> %s' % (len(files), len(missing), out))
    return 0


if __name__ == '__main__':
    sys.exit(main())
