#!/usr/bin/env python3
"""Recheck the saved Finch table, recompile Humboldt, or replay the complete family test."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
PINS = json.loads((HERE / "pins.json").read_text())
PROGRAMS = {"zero": bytes.fromhex("83 ff 01 19 c0 f7 d8 c3"),
            "mutant": bytes.fromhex("83 ff 02 19 c0 f7 d8 c3")}
DOMAIN = range(128)
PROBES = (0, 1, 2, 3, 0xffffffff)


def require(test, message):
    if not test:
        raise RuntimeError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def run(*args, data=b"", status=0, cwd=None, timeout=30):
    result = subprocess.run(args, input=data, cwd=cwd, capture_output=True, timeout=timeout)
    require(result.returncode == status,
            f"{args!r} exited {result.returncode}, wanted {status}: {result.stderr!r}")
    return result.stdout


def oracle():
    # Independent expression, with immediate predecessors used only after the
    # monotonicity of every edge in this particular finite cube has been checked.
    good, counts = [], []
    for mask in DOMAIN:
        i, t, c, r, p, w, _u = [not mask & (1 << k) for k in range(7)]
        good.append(i and ((t and (c or r)) or (p and w)))
        counts.append(int(i) * (int(t) * (int(c) + int(r)) + int(p and w)))
    cuts = []
    for mask in DOMAIN:
        predecessors = [mask ^ (1 << k) for k in range(7) if mask & (1 << k)]
        require(all(good[b] or not good[mask] for b in predecessors), "nonmonotone")
        require(good[mask] == good[mask ^ 64], "weather leaked into support")
        require(good[mask] == bool(counts[mask]), "count/support mismatch")
        if not good[mask] and all(good[b] for b in predecessors):
            cuts.append(mask)
    table = "mask,supported,minimal_cut\n" + "".join(
        f"{m},{int(good[m])},{int(m in cuts)}\n" for m in DOMAIN)
    require(table.encode() == (HERE / "outcomes.csv").read_bytes(), "CSV differs")
    require(sum(good) == 34 and cuts == [1, 18, 28, 34, 44], "benchmark drift")
    return bytes(counts), cuts


def humboldt(tmp, counts):
    command = shutil.which(os.environ.get("HUMBOLDT", "humboldt"))
    require(command is not None, "Put humboldt on PATH or set HUMBOLDT to the binary")
    hb = Path(command).resolve()
    require(digest(hb) == PINS["Humboldt"]["sha256"]["humboldt"], "Humboldt pin mismatch")
    require(run(hb, "version").strip() == b"0.6.0", "wrong Humboldt runtime")
    program, code = tmp / "finch.hb", tmp / "finch.eh02"
    run(hb, "make", HERE / "finch.txt", program)
    run(hb, "code", program, code)
    require(run(hb, "run", program) == (HERE / "outcomes.csv").read_bytes(), "HB03 table")
    require(run(hb, "run", program, "=counts") == counts, "HB03 surviving counts")
    for name, raw in PROGRAMS.items():
        require(run(hb, "run", program, "=" + name) == raw, "SP01 source " + name)
    require(run(hb, "run", program, "--steps", "1", status=1) == b"", "partial output")
    require(run(hb, "run", program, "=typo", status=1) == b"", "bad mode accepted")
    return {p.name: {"bytes": p.stat().st_size, "sha256": digest(p)} for p in (program, code)}


def build(root, tmp):
    # Copy only the pinned inputs into disposable build directories.
    for repo in ("Emperor", "Splendida", "Canary"):
        for rel, expected in PINS[repo]["sha256"].items():
            src = root / repo / rel
            dst = tmp / repo / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
            require(digest(dst) == expected, f"pin mismatch at {src}")
    run("rustc", "--edition", "2021", "-O", "Emperor/languages/x86-64/check.rs",
        "-o", "check", cwd=tmp)
    # Tiny crate root, unmodified upstream SP01 CLI and its two modules.
    sp = tmp / "Splendida/src"
    (sp / "lib.rs").write_text("#![no_std]\npub mod threshold;\npub mod sp01;\n")
    run("rustc", "--edition", "2021", "-O", "--crate-name", "splendida",
        "--crate-type", "rlib", "lib.rs", cwd=sp)
    run("rustc", "--edition", "2021", "-O", "main.rs", "--extern",
        "splendida=libsplendida.rlib", "-o", tmp / "splendida", cwd=sp)
    run("cargo", "build", "--offline", "--locked", "--target-dir", tmp / "target",
        "--bin", "canary", timeout=180, cwd=tmp / "Canary")
    return tmp / "check", tmp / "splendida", tmp / "target/debug/canary"


def family(root, tmp, counts):
    emperor, splendida, canary = build(root, tmp)
    record = {}
    header = b"SP01" + struct.pack("<I", 0)
    for name, raw in PROGRAMS.items():
        wrong = int(name == "mutant")
        require(run(emperor, "0", data=raw, status=wrong) == b"", "Emperor response")
        response = run(splendida, data=header + raw, status=wrong)
        expected = struct.pack("<IBB", 1, 1, 0) if wrong else header + raw
        require(response == expected, "Splendida result for " + name)
        # Run each under the same range contract. The mutant is a deliberate
        # negative control. Neither program is used on an external input.
        folder = tmp / name
        folder.mkdir()
        binary, module = folder / "empty.bin", folder / "empty.canary"
        binary.write_bytes(raw)
        run(canary, "adopt", binary, HERE / "empty.json", "-o", module)
        calls = {}
        for n in PROBES:
            reply = json.loads(run(canary, "call", module, "empty", f"[{n}]"))
            require(reply == {"result": int(n <= wrong)}, "wrong native answer")
            calls[n] = reply["result"]
        errors = [m for m, n in enumerate(counts) if calls[n] != int(n == 0)]
        require(errors == [m for m in DOMAIN if wrong and counts[m] == 1], "mask mismatch")
        record[name] = {"machine_code": raw.hex(), "emperor_status": wrong,
                        "splendida_status": wrong, "splendida_response": response.hex(),
                        "canary_module_sha256": digest(module),
                        "native_results": [calls[n] for n in PROBES],
                        "misclassified_masks": errors}
    require(run(splendida, data=header + PROGRAMS["zero"] + b"\x00", status=2) == b"",
            "trailing data accepted")
    record["trailing_byte_status"] = 2
    record["native_inputs"] = list(PROBES)
    return record


def inspect_record(record, counts):
    """Check the saved projection even on machines without the native tools."""
    require(record["native_inputs"] == list(PROBES), "unexpected probe domain")
    require(record["trailing_byte_status"] == 2, "grammar control changed")
    for name, raw in PROGRAMS.items():
        row = record[name]
        mutant = int(name == "mutant")
        require(row["machine_code"] == raw.hex(), "SP01 source changed")
        require(row["emperor_status"] == row["splendida_status"] == mutant, "checker status")
        response = bytes.fromhex(row["splendida_response"])
        if mutant:
            require(struct.unpack("<IBB", response) == (1, 1, 0), "bad least witness")
        else:
            require(response == b"SP01" + bytes(4) + raw, "bad proof echo")
        expected = [int(n <= mutant) for n in PROBES]
        require(row["native_results"] == expected, "bad native sample")
        errors = [m for m, n in enumerate(counts) if expected[n] != int(n == 0)]
        require(row["misclassified_masks"] == errors, "bad mask projection")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--native", action="store_true", help="also compile and run Humboldt")
    ap.add_argument("--family", type=Path, metavar="DIR",
                    help="also use pinned Emperor, Splendida and Canary in DIR, implies --native")
    args = ap.parse_args()
    counts, cuts = oracle()
    report = {"inputs": {name: digest(HERE / name) for name in
                         ("finch.txt", "empty.json", "outcomes.csv", "pins.json")},
              "supported": sum(bool(n) for n in counts),
              "route_histogram_0_to_3": [counts.count(n) for n in range(4)],
              "minimal_cuts": cuts}
    with tempfile.TemporaryDirectory(prefix="finch-") as scratch:
        tmp = Path(scratch)
        if args.native or args.family:
            report["humboldt"] = humboldt(tmp, counts)
        if args.family:
            report["family"] = family(args.family.resolve(), tmp, counts)
    receipt = json.loads((HERE / "receipt.json").read_text())
    inspect_record(receipt["family"], counts)
    for key, actual in report.items():
        require(receipt[key] == actual, "stored result differs for " + key)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
