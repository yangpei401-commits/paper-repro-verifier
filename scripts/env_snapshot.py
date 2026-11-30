"""Capture the environment that the run depends on, and what deviates from the paper."""
import argparse
import json
import os
import platform
import re
import subprocess
import sys

STD = ['numpy', 'scipy', 'pandas', 'sklearn', 'matplotlib', 'torch', 'cantera',
       'pyscf', 'rdkit', 'ase', 'statsmodels']


def versions():
    out = {'python': sys.version.split()[0], 'platform': platform.platform(),
           'machine': platform.machine(), 'processor': platform.processor() or None}
    try:
        import importlib.metadata as md
        for name in STD:
            try:
                out[name] = md.version(name)
            except Exception:
                pass
    except Exception:
        pass
    return out


def cpu_mem():
    info = {'cpu_count': os.cpu_count()}
    try:
        if os.path.exists('/proc/meminfo'):
            for line in open('/proc/meminfo'):
                if line.startswith('MemTotal'):
                    info['mem_total_kb'] = int(line.split()[1])
    except Exception:
        pass
    return info


def gpu():
    try:
        p = subprocess.run(['nvidia-smi', '--query-gpu=name', '--format=csv,noheader'],
                           capture_output=True, text=True, timeout=10)
        if p.returncode == 0:
            return [l.strip() for l in p.stdout.splitlines() if l.strip()]
    except Exception:
        pass
    return []


def stated_in_paper(text, key):
    """Find a version-ish token the paper states, e.g. 'NumPy 1.24'."""
    m = re.search(r'%s[^0-9]{0,12}(\d+\.\d+(?:\.\d+)?)' % re.escape(key), text or '',
                  re.IGNORECASE)
    return m.group(1) if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--work', default='/app/work')
    ap.add_argument('--paper-text', default=None, help='optional extracted paper text')
    ap.add_argument('--seed', type=int, default=None)
    ap.add_argument('--out', default=None)
    a = ap.parse_args()

    out = a.out or os.path.join(a.work, 'env.json')
    os.makedirs(a.work, exist_ok=True)
    ver = versions()
    text = open(a.paper_text, encoding='utf-8', errors='replace').read() if (
        a.paper_text and os.path.exists(a.paper_text)) else ''

    deviations = []
    for key in STD:
        st = stated_in_paper(text, key)
        if st and key in ver and not str(ver[key]).startswith(st):
            deviations.append({'item': key, 'paper': st, 'actual': ver[key]})

    doc = {'case_id': None, 'python': ver, 'cpu': cpu_mem(), 'gpu': gpu(),
           'seed': a.seed,
           'env_vars': {k: os.environ[k] for k in
                        ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'PYTHONHASHSEED',
                         'CUDA_VISIBLE_DEVICES') if k in os.environ},
           'deviations': deviations,
           'notes': [] if deviations else ['no stated version disagreed with the actual one']}
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    print('env: python %s, %d deviations -> %s' % (ver['python'], len(deviations), out))
    return 0


if __name__ == '__main__':
    sys.exit(main())
