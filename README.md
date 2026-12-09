# Fight Vania Record

The betting record of Mort AI, Fight Vania's betting model. Every bet Mort AI calls, whether
placed or not, and every bet Fight Vania's founder places is written to its own file and
fingerprinted before the fight.
Before each card, one code (a Merkle root) covering every bet file so far is posted here.
The bet files themselves are not posted here.

This repository is archived by [Software Heritage](https://archive.softwareheritage.org/browse/origin/?origin_url=https://github.com/FightVania/fight-vania-record),
which keeps a permanent, dated copy that cannot be deleted.

## What is in `roots/`

Each `<date>_<time>_root_<N>.json` holds:

- `time_utc`: when the root was made
- `tree_size`: how many bet files it covers (files 1 to N)
- `leaves`: the SHA-256 fingerprint of each of those files, in order
- `root`: the one code built from them
- `event`: the card it was posted before

Next to each root are three timestamp receipts, made the moment it was written:

- `.ots`: OpenTimestamps, anchored in Bitcoin
- `.digicert.tsr` and `.sectigo.tsr`: RFC 3161 timestamps signed by DigiCert and Sectigo

The two company timestamps are complete at once. The `.ots` starts as a promise from the
OpenTimestamps servers and is finished a few hours later, once Bitcoin has recorded it. A daily
job in this repository (`.github/workflows/finish-receipts.yml`, running `finish_receipts.py`)
finishes it and commits the finished receipt. It touches nothing else.

## How to check

1. **The time.** Upload the `.json` and its `.ots` at https://opentimestamps.org, or run
   `openssl ts -reply -in <file>.digicert.tsr -text` to read the signed time.
2. **The bets.** When bet files are shown, compute each one's SHA-256
   (`certutil -hashfile <file> SHA256` on Windows, `sha256sum <file>` on macOS/Linux).
   Every fingerprint must appear in `leaves`. A file that was edited, or left out, will not match.
3. **The root.** Run `python check_root.py roots/<root>.json`. It rebuilds the root from `leaves`.
   Add `--file <bet file>` to check that one bet is covered, or `--proof <proof>.json` to check a
   single bet without seeing any other.

The method is RFC 9162 (Certificate Transparency):
leaf = SHA-256(0x00 || file SHA-256), node = SHA-256(0x01 || left || right).

Each root covers every earlier bet too, so no bet can be removed later without every newer root
failing to rebuild.
