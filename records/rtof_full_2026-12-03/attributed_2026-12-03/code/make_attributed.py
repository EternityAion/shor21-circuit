"""Build credited copies of the RTOF / Dec 1 circuit files.
Only comment/header lines are changed. Delivered originals are not written.
Circuit and block: Eternity Aion Quantum Lab (Sterling Delano, founder), Dec 3, 2026.
"""
from __future__ import annotations
import os, shutil, hashlib, json, re

PARENT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DEST = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
QASM_SRC = os.path.join(PARENT, 'qasm')
QASM_DST = os.path.join(DEST, 'qasm')

ATTRIBUTION = 'Circuit and block: Eternity Aion Quantum Lab (Sterling Delano, founder), Dec 3, 2026.'
# Sterling's status label, word for word:
STATUS_LABEL = 'verified in simulation (Eternity Lab, independent simulators); not externally checked'

# source file in parent -> dest basename
# true Dec 1 block comes from a1_dec1_block_true_ccx.qasm, NOT the mislabeled a1_dec1_block.qasm
QASM_MAP = {
    'a1_dec1_block_true_ccx.qasm': 'a1_dec1_block_true_ccx.qasm',
    'rtof_x4_block.qasm': 'rtof_x4_block.qasm',
    'rtof_x4_block_decomposed.qasm': 'rtof_x4_block_decomposed.qasm',
    'rtof_x16_block.qasm': 'rtof_x16_block.qasm',
    'rtof_x16_block_decomposed.qasm': 'rtof_x16_block_decomposed.qasm',
    'shor21_rtof_full_decomposed.qasm': 'shor21_rtof_full_decomposed.qasm',
    'shor21_rtof_full_ccx.qasm': 'shor21_rtof_full_ccx.qasm',
}

def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()

def is_comment_line(line):
    s = line.strip()
    return s.startswith('//')

def non_comment_lines(text):
    """Gate/decl lines only: every non-comment, non-empty-stripped-comment line.
    Empty lines are ignored in the identity check; comment lines are ignored.
    """
    out = []
    for ln in text.splitlines(keepends=True):
        if is_comment_line(ln):
            continue
        out.append(ln)
    return out

def rewrite_qasm(src_text, extra_comments=None):
    lines = src_text.splitlines(keepends=True)
    out = []
    inserted = False
    for ln in lines:
        s = ln.strip()
        if s.startswith('// Label: MODELED'):
            # drop outdated pre-check label; official status is inserted below
            continue
        out.append(ln)
        if (not inserted) and s.startswith('include '):
            out.append('// ' + ATTRIBUTION + '\n')
            out.append('// ' + STATUS_LABEL + '\n')
            if extra_comments:
                for c in extra_comments:
                    out.append('// ' + c + '\n')
            inserted = True
    if not inserted:
        raise SystemExit('no include line; cannot insert header')
    return ''.join(out)

def main():
    os.makedirs(QASM_DST, exist_ok=True)
    os.makedirs(os.path.join(DEST, 'data'), exist_ok=True)
    diffs = []
    for src_name, dst_name in QASM_MAP.items():
        src = os.path.join(QASM_SRC, src_name)
        dst = os.path.join(QASM_DST, dst_name)
        extra = None
        if src_name == 'a1_dec1_block_true_ccx.qasm':
            extra = [
                'This is the true Dec 1 A1 block (41 ccx + 19 cx + 8 x). The earlier file qasm/a1_dec1_block.qasm was mislabeled (a build bug applied the RTOF substitution in nct mode) and is kept unchanged.',
            ]
        text = open(src, 'rb').read()
        # sources are UTF-8 text with \n
        src_text = text.decode('utf-8')
        new_text = rewrite_qasm(src_text, extra)
        open(dst, 'w', newline='\n').write(new_text)
        a = non_comment_lines(src_text)
        b = non_comment_lines(new_text)
        identical = a == b
        rec = {
            'source': src, 'source_sha256': sha(src),
            'dest': dst, 'dest_sha256': sha(dst),
            'non_comment_lines_identical': identical,
            'n_non_comment_src': len(a), 'n_non_comment_dst': len(b),
        }
        if not identical:
            # first mismatch
            for i, (x, y) in enumerate(zip(a, b)):
                if x != y:
                    rec['first_mismatch_index'] = i
                    rec['src_line'] = x
                    rec['dst_line'] = y
                    break
            else:
                rec['length_mismatch'] = True
        diffs.append(rec)
        print(('OK' if identical else 'FAIL'), dst_name, rec['dest_sha256'][:16], 'non-comment identical' if identical else rec)

    # UNDO_PAIRS.md: prepend attribution; original body byte-identical as the suffix
    src_md = os.path.join(PARENT, 'UNDO_PAIRS.md')
    dst_md = os.path.join(DEST, 'UNDO_PAIRS.md')
    body = open(src_md, 'rb').read()
    preamble = (
        '# Attribution\n\n'
        + ATTRIBUTION + '\n'
        + STATUS_LABEL + '\n\n'
        + '---\n\n'
    ).encode('utf-8')
    open(dst_md, 'wb').write(preamble + body)
    md_ok = open(dst_md, 'rb').read().endswith(body)
    diffs.append({
        'source': src_md, 'source_sha256': sha(src_md),
        'dest': dst_md, 'dest_sha256': sha(dst_md),
        'original_body_is_suffix': md_ok,
        'kind': 'markdown',
    })
    print(('OK' if md_ok else 'FAIL'), 'UNDO_PAIRS.md', sha(dst_md)[:16])

    all_ok = all(
        d.get('non_comment_lines_identical', d.get('original_body_is_suffix'))
        for d in diffs
    )
    report = {
        'attribution': ATTRIBUTION,
        'status_label': STATUS_LABEL,
        'all_gate_or_body_lines_identical': all_ok,
        'files': diffs,
    }
    dest_report = os.path.join(DEST, 'data', 'gate_line_identity.json')
    json.dump(report, open(dest_report, 'w'), indent=1)
    if not all_ok:
        raise SystemExit('gate/body identity check failed; see ' + dest_report)
    print('ALL identity checks passed')

if __name__ == '__main__':
    main()
