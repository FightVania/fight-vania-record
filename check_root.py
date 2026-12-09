"""Check a Fight Vania root. Standard library only.

    python check_root.py roots/<root>.json                  rebuild the root from its leaves
    python check_root.py roots/<root>.json --file <bet>     check that one bet file is covered
    python check_root.py --proof <proof>.json --file <bet>  check one bet with only its proof

Method: RFC 9162. leaf = SHA-256(0x00 || file SHA-256), node = SHA-256(0x01 || left || right).
"""
import argparse
import hashlib
import json
import sys


def h(b):
    return hashlib.sha256(b).digest()


def root_of(leaves):
    if len(leaves) == 1:
        return h(b"\x00" + leaves[0])
    k = 1
    while k * 2 < len(leaves):
        k *= 2
    return h(b"\x01" + root_of(leaves[:k]) + root_of(leaves[k:]))


def check_proof(digest, index, size, path, root):
    """RFC 9162 section 2.1.3.2."""
    if index >= size:
        return False
    fn, sn, r = index, size - 1, h(b"\x00" + digest)
    for p in path:
        if sn == 0:
            return False
        if fn % 2 == 1 or fn == sn:
            r = h(b"\x01" + p + r)
            if fn % 2 == 0:
                while fn % 2 == 0 and fn != 0:
                    fn >>= 1
                    sn >>= 1
        else:
            r = h(b"\x01" + r + p)
        fn >>= 1
        sn >>= 1
    return sn == 0 and r == root


def file_sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).digest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root_file", nargs="?")
    ap.add_argument("--file")
    ap.add_argument("--proof")
    a = ap.parse_args()
    ok = True
    if a.root_file:
        doc = json.load(open(a.root_file, encoding="utf-8"))
        leaves = [bytes.fromhex(x) for x in doc["leaves"]]
        good = len(leaves) == doc["tree_size"] and root_of(leaves).hex() == doc["root"]
        print(f"root {doc['root']}: {'rebuilds from its {} leaves'.format(len(leaves)) if good else 'DOES NOT MATCH'}")
        ok &= good
        if a.file:
            d = file_sha(a.file)
            hit = d in leaves
            print(f"{a.file}: {'file {} of {}'.format(leaves.index(d) + 1, len(leaves)) if hit else 'NOT COVERED'}")
            ok &= hit
    if a.proof:
        if not a.file:
            sys.exit("--proof needs --file")
        p = json.load(open(a.proof, encoding="utf-8"))
        d = file_sha(a.file)
        good = d.hex() == p["file_sha256"] and check_proof(
            d, p["leaf_index"], p["tree_size"], [bytes.fromhex(x) for x in p["proof"]], bytes.fromhex(p["root"]))
        print(f"{a.file}: {'covered by root ' + p['root'] if good else 'PROOF FAILS'}")
        ok &= good
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
