"""Finish the Bitcoin receipts in roots/.

Run once a day by .github/workflows/finish-receipts.yml. A new .ots receipt only holds a promise
from the OpenTimestamps servers; a few hours later, once Bitcoin has recorded it, `ots upgrade`
adds the finished proof. Receipts that are already finished are left alone, and nothing else
in the repository is touched. Needs the `ots` command: pip install opentimestamps-client.
"""
import subprocess
import sys
from pathlib import Path

BITCOIN_TAG = bytes.fromhex("0588960d73d71901")  # the Bitcoin attestation inside a finished receipt


def finished(path: Path) -> bool:
    return BITCOIN_TAG in path.read_bytes()


def finish_all(folder: Path, run=subprocess.run) -> tuple[int, int]:
    """Returns (finished now, still waiting)."""
    done = waiting = 0
    for ots in sorted(folder.glob("*.ots")):
        if finished(ots):
            continue
        run(["ots", "upgrade", str(ots)], capture_output=True, text=True)
        Path(str(ots) + ".bak").unlink(missing_ok=True)
        if finished(ots):
            done += 1
            print(f"finished {ots.name}")
        else:
            waiting += 1
            print(f"waiting  {ots.name}")
    return done, waiting


if __name__ == "__main__":
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else "roots")
    done, waiting = finish_all(folder) if folder.exists() else (0, 0)
    print(f"{done} receipt(s) finished, {waiting} still waiting on Bitcoin")
