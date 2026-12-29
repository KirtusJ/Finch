# Finch · A finch before noon?

**An offline ACR Core exercise and a local handoff reader for Lattice.** Open [Finch.html](Finch.html) in a modern browser. The entire exercise is in that file. No server or installation is required. Every event, observation and person in the Reed Point case is fictional.

A photograph and a radio tag put Juniper at Reed Point before noon. Both use the same station clock. Lin recorded the band separately with a watch. The archive editor wants to know what still stands if a time check is withdrawn.

## A review can disappear in two edits

[![Finch code walkthrough showing how all three handoff versions enter the search](review/Code.png)](review/Finch-Code.html)

**Try the counterexample.** Download [Finch.html](https://raw.githubusercontent.com/KirtusJ/Finch/main/Finch.html) and [grandparent.packet.json](review/grandparent.packet.json). Open the HTML locally, select **Open file → Open JSON file**, and load the packet. Read Lin’s reason at the top. Both the current and comparison panels have zero selected assessments. The earlier disagreement is still visible, tied to claim@1.

[Five-step code walkthrough](review/Finch-Code.html) · [Fresh adversarial review](review/Finch-ACR.md) · [Changed decision fixture](review/superseded.packet.json). Download HTML files to run them. GitHub’s code view does not execute them.

**Disclosure boundary.** The Finch v2 packet embeds the entire workspace, including unrelated material, reviewer labels, other branches and changes made after any selected baseline. Export only where that whole archive can be shared. A named selection does not redact the archive. The separate raw Lattice export omits incoming reviews by design.

## Try this first

1. Start at **Station clock lost**. Open the station clock. Two electronic routes lost one shared dependency. Lin’s route survives.
2. Select **Both clocks lost**, then **Pins updated**. The outgoing warning count falls to zero. No usable route returns. Click the direct alert to see why one workspace warning remains.
3. Open **All cases** and try **the packet test**. Two source workspaces yield the same outgoing packet but different bound objections.
4. In **Handoff**, export **Finch packet · full history** or record a review. Each edit batch binds both generation and complete source snapshot. Drafts are local and disappear on reload. The tool never publishes a finding.
5. Use **Open file** with [the workspace returned by Tailorbird OS](lab/assessment.json) or your own Lattice export. Inspect a selected output, a previous revision or a named baseline. For the built-in re-pinned example, follow **Inspect parent v1**.

A browser preview inside a chat or document viewer can restrict scripting and downloads. Open the saved HTML directly in a browser for the interactive controls.

## What to take into Lattice

| File | What it contains |
|---|---|
| [baseline.json](evidence/baseline.json) | Original workspace with 15 concepts, three complete routes and a fictional objection |
| [clock.json](evidence/clock.json) | One withdrawn clock, two directly affected routes |
| [Finch.json](evidence/Finch.json) | Both timing checks withdrawn, before the guest review |
| [assessment.json](lab/assessment.json) | Guest-returned workspace with the original objection and a new Revisit judgment |
| [repinned.json](evidence/repinned.json) | A mechanical citation update, original history and the First reading baseline |
| [paired-reader.html](evidence/paired-reader.html) | Script-free view of both handoff revisions in that same selection |

All workspace files above are native `lattice/v1` documents. In Lattice, open a copy and inspect Review, Mesh and Baselines. For manual changes, use a fresh copy. The separately delivered `Finch-Lattice.json` is byte-identical to `lab/assessment.json`.

## Export and inspect your own handoff

The browser reader can inspect a workspace, outgoing packet or paired file up to 4 MiB. It reads, displays and compares selected records locally. Packet-only mode marks incoming reviews unknown. The preview performs partial structural checks and does not recompute file digests. Decimal or exponent notation in a field named `version` is refused to preserve the distinction between integer and floating-point review versions.

For a native comparison, use a built [Lattice checkout](https://github.com/KirtusJ/Lattice/tree/712071097c1ab8155fb35a4e12cdd62ff571bb07). The commands below assume Linux x86-64, Python 3.11 or later and the Lattice build prerequisites. Run them from this folder. Skip cloning if the pinned checkout is available.

```sh
git clone https://github.com/KirtusJ/Lattice.git ../Lattice
git -C ../Lattice checkout --detach 712071097c1ab8155fb35a4e12cdd62ff571bb07
make -C ../Lattice all
export LATTICE_ROOT="$(cd ../Lattice && pwd)"
python3 -B finch.py packet evidence/repinned.json handoff example.pair.json --include-workspace
python3 -B inspect_packet.py example.pair.json --html history.html
python3 -B finch.py verify evidence/repinned.json handoff example.pair.json
python3 -B finch.py reader evidence/repinned.json handoff example.html
```

The standalone inspector needs only the packet as data input. It regenerates the projections from the embedded document and compares canonical bytes. Pass `--expect-workspace SHA256` with a canonical Lattice digest received independently to catch a replacement source. Use `finch.py verify` with the original workspace and intended output to check the selection too. The CLI alias `pair` creates the same v2 packet. Old v1 pairs are preview-only. The direct HTML reader also prints historical reviews across branches, including outside a lock.

Substitute a complete JSON export and an output ID. By default the native tool includes the output’s parent when present. `--earlier 1` requests another exact version. `--lock "First reading"` selects a baseline. Supply the same options when verifying. Both versions use the same selected view. Older versions are inspected against that view, so this comparison cannot recover what a reviewer knew at an earlier date. Generation can change without an output revision.

The verifier recreates both projections from the supplied workspace and compares canonical bytes. Reformatting a pair, changing the comparison or changing even an unrelated source record can therefore fail verification. A match identifies agreement with that source. The source’s authenticity and the merits of the reviews still need examination. A pair can include sensitive record bodies, reasons and author labels. Share it only with authorized recipients.

To apply a downloaded review, work on a **copy** of its matching workspace. Using the Lattice executable from its checkout, substitute your own absolute filenames.

```sh
"$LATTICE_ROOT/lattice" --db /path/to/copy.json apply /path/to/review.json
"$LATTICE_ROOT/lattice" --db /path/to/copy.json review-context handoff
```

Each case draft creates one `desk-review` assessment. Reuse of the same batch is rejected. A different workspace requires a new review. The editor retains all decisions.

## Replay the experiments

The default command needs only Python 3.11+ and no network. It checks the package manifest, recorded cross-language results, all cuts and repairs, guest file identities and detector controls. It does not re-execute native dependencies.

```sh
python3 -B replay.py
```

For the historical dissent checks run `python3 -B test_history.py --browser` and `python3 -B review/stress.py` with Lattice and browser prerequisites. Rebuild the interactive talk with `python3 -B review/present.py`.

Run any combination of the following with trusted prerequisites installed. None of these modes downloads dependencies.

| Command | Prerequisites and coverage |
|---|---|
| `python3 -B replay.py --desktop` | Built Lattice at `LATTICE_ROOT`. Fresh trial, packet checks, transfer checks, selected upstream tests and byte-for-byte HTML rebuild |
| `python3 -B replay.py --browser` | Desktop prerequisites plus Python Playwright with Chromium. Set `CHROME` to an existing Chrome executable if needed. Runs the reader and UI tests |
| `python3 -B replay.py --lean` | Lean 4.19.0 on PATH, Bash, GNU coreutils. [Proof notes](proof/README.md) |
| `python3 -B replay.py --family /path/to/trees` | Rust, Cargo and the pinned Emperor, Canary and Splendida trees. Set `HUMBOLDT` to `"$LATTICE_ROOT/build/humboldt"` or the pinned binary. [Family setup](emperor/README.md) |
| `python3 -B replay.py --receiver` | Built Lattice, Rust, `HUMBOLDT` and the pinned `TAILORBIRD_ROOT`. Regenerates the 128 host observations and runs the Splendida invariant checker |
| `python3 -B replay.py --guest ../fresh-guest` | Receiver prerequisites plus QEMU, firmware, FAT tools, Pillow and the OS image. Use a new output folder. [Guest setup](lab/README.md) |

Run `python3 -B scenario.py --out ../fresh-cases --states ../all-states` with Lattice to regenerate every individual workspace. Use `python3 -B build.py --out ../rebuilt.html` to create a separate offline reader. The kit omits external toolchains, OS images and ACR source texts. [Recorded source identities](runs/inputs.json) and [component pins](emperor/pins.json) identify the inputs.

## Evidence and scope

Read the [opening record](charter.md) and [findings](ACR.md). The [128 rows](evidence/trial.csv) describe a finite experiment. Counts are neither probabilities nor an assessment of ACR’s general effectiveness. The reader for arbitrary projects never applies the bird case’s sufficiency rule.

Kirtus Justus created ACR and Lattice. This experimental program, its fictional case, code and checks were developed by AI assistants for the hackathon. The goldfinch illustration was generated for Finch. Fraunces and IBM Plex Sans are included with their OFL notices. Lattice and Humboldt OS notices are under [web](web/), and the reused Splendida module carries its [license](lab/vendor/Splendida/LICENSE).
