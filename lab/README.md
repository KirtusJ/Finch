# Finch on Tailorbird OS

In [the guest's Review tab](guest/review.png), all three observations say **Check inputs**. The selected judgment says **Aligned** because it cites the current claim revision. That badge answers a question about the citation. The judgment itself says to reopen the timing question.

Open [assessment.json](assessment.json) as a complete Lattice workspace to inspect the synthetic case. The guest receiver added one `Revisit` assessment on `claim@1`, retaining the original objection and the frozen selection. Its May timestamp belongs to the fiction. The archive editor retains the decision.

## What ran

1. [pins.txt](pins.txt) is a Humboldt receiver compiled with Tailorbird OS's [Lattice document engine](https://github.com/KirtusJ/Tailorbird-OS/blob/cb269496096fc30b97993efab3ea14d5721df196/lib/lattice.txt). On the host it opened all 128 Lattice documents, checked exact route membership, followed forward and reverse paths, and inspected direct drift. It checked that the objection reaches the original claim in reverse traversal while remaining outside the outgoing handoff. The route decision reads the current observation facts under the exercise's declared rules.
2. [observed.csv](observed.csv) records the withdrawal mask, six counts of direct pins needing attention, the support bit and the input file's SHA-256. The counts in order concern photograph, radio tag, field note, claim, handoff and weather. With mask 34 the counts are **1, 1, 1, 0, 0, 0** and support is **0**. A separate test follows the revised citations in the mechanically re-pinned workspace. The five handoff-related counts become zero and support remains zero. This separate probe omits weather. Desktop diagnostics still flag the historical objection’s link. The earlier objection still concerns the first claim revision.
3. [check.rs](check.rs) invokes Splendida's [finite invariant checker](https://github.com/KirtusJ/Splendida/blob/229b72d5b2b566f139eb50a7de7455df45afa2bc/src/invariant.rs). Each state contains a mask and one of seven cursor positions. At each step, keep the mask or withdraw the current record, then advance cyclically. Each state is reachable by a pass choosing the desired bits followed by skips. The resulting 896 states have 1,792 branch slots and cover all 448 distinct single-record losses. Some branches coincide when a record is already withdrawn. The receiver checks direct counts, the five specified minimal loss sets, monotonicity and weather invariance. No fairness or termination assumption is needed for closure.
4. The booted guest ran the **mask 34 case only** under QEMU with a disposable OS overlay, no network card and a temporary FAT volume. The 8,800-byte assessment produced in the guest, copied through its notes folder and returned on the volume matched the host output byte for byte. The native Lattice window then opened the assessment and displayed it beside the earlier objection. [Guest receipt](guest/guest.json) records OS and firmware hashes, console commands, results and the captured review image hash. The visual inspection is additional to the automated byte comparison. Physical hardware and persistence after reboot are outside this test.

## Controls and limits

[Splendida transcript](check.txt) records rejection of a missing start, missing successor, both shortcut policies, a wrong drift count and every one-cell support inversion. A deliberately short search buffer also failed. Splendida checks closure under the supplied rule. Its result depends on correct state equality, the local rule, the fixtures and the interpretation of the observations. Different engines used one shared experimental specification.

[Native transcript](native.txt) includes ten rejection probes and two deliberately accepted boundary probes. Reversing the claim text while preserving structured facts or removing the baseline leaves the bare receiver's row unchanged. Replay additionally checks the exact bytes of each supplied workspace against the recorded digest. These local comparisons can detect drift from the supplied files. They cannot authenticate an author, assess the prose or infer whether a real sighting occurred. Use the fixed exercise inputs only.

## Replay from the Finch directory

Python 3.12 and Rust 1.100.0 on x86-64 Linux were used. The first command only needs Python, Rust and the bundled [unmodified MIT-licensed Splendida module](vendor/Splendida/LICENSE). It checks the recorded rows offline.

```sh
python3 -B lab/replay.py
```

For fresh observations, first set up desktop Lattice as described in the main README. Set `LATTICE_ROOT` to that checkout, `TAILORBIRD_ROOT` to [Tailorbird OS 1.1.0](https://github.com/KirtusJ/Tailorbird-OS/tree/cb269496096fc30b97993efab3ea14d5721df196), and `HUMBOLDT` to the executable from [Humboldt 0.6.0](https://github.com/KirtusJ/Humboldt/tree/32e42db79d6a222f8ee434e8cf417022855d6b6c). The script verifies the required source and compiler hashes, compiles the receiver and regenerates all workspaces in a temporary directory. Optionally supply `--states DIR` for an existing set of 000.json through 127.json.

```sh
python3 -B lab/replay.py --native
```

The optional guest replay also needs QEMU x86-64, OVMF, mtools, dosfstools and Pillow. The tested QEMU was 10.0.13. Set `OVMF` to the path of OVMF_CODE_4M.fd if automatic discovery fails. Keep OVMF_VARS_4M.fd beside it. Choose a fresh output directory. The replay verifies the returned results and saves fresh images for visual inspection. Keyboard timing and layout can vary. Increase `FINCH_WAIT_SCALE` from 1 to 2 for a slow guest. Timestamps and screen hashes may differ.

```sh
python3 -B lab/replay.py --guest ./fresh-guest
```
