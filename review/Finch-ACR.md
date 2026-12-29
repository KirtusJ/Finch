# The objection two edits back

**Finch F2 · 29 December 2026 · focused adversarial claim review · partial scope**

**Disposition.** I would use a Finch v2 packet to inspect retained dissent when the whole archive is shareable. I would refuse to treat a clean packet or empty history as reviewer approval. A consistent replacement source defeated the strongest completeness claim. The earlier defect was in Finch’s choice of what to deliver.

## G1 · What changed and what counts

The [opening record](charter.md) fixed the target and failure criteria before the repair. The owner requested a ten-minute review, repair, re-attack, code presentation and publication to KirtusJ/Finch. This review covers a synthetic case, the checked source and the tested output formats. I constructed and challenged the changes in one session. There was no blinding or independent human review.

I used [ACR Core 1.0](https://github.com/KirtusJ/acr-protocol/blob/532032da7f9b6182f3da14076672cb0a590ec90f/method/MODULES/01_Core/SOURCE/Specification.md) §§4–6 and 10.3 for objections, scoped findings, guard order and finite tests. I checked the pinned [Scarlett copy](https://github.com/KirtusJ/scarlett/blob/af51f0b050501fa47e229d88adc861c35d2f6f41/publications/scarlett/method/MODULES/01_Core/SOURCE/Specification.md) against the same digest recorded in [inputs](../runs/inputs.json). They are the same text. I used the pinned [Lattice projection](https://github.com/KirtusJ/Lattice/blob/712071097c1ab8155fb35a4e12cdd62ff571bb07/core/query.py) and [assessment binding](https://github.com/KirtusJ/Lattice/blob/712071097c1ab8155fb35a4e12cdd62ff571bb07/core/review.py) as executable references. This is a focused use of Core, with no conformance or effectiveness claim.

**Best case for the original design.** A compact projection plus its parent is easy to move and limits disclosure. The selected review context correctly answers which assessments bind now. But copying the title once can move an older objection beyond both panels. Even selecting the old handoff can retrieve a newer assessment. [Pre-repair observations](before.txt) reproduce both failures. The original outgoing packet remained exactly 6,242 bytes in both cases of a separate deletion control.

**Repair.** Seed the traversal with every retained version of the output ID, including sibling forks and versions beyond a rollback. Follow exact pinned links, deduplicating by ID and version. Join every retained valid assessment revision to that union, preserving the author of the substantive decision, its original reason and exact subject. Mark membership in the selected context separately. Disagree and Revisit are counted together and individually labeled. A copied reason can repeat across revisions. The count measures revisions, never independent reviewers.

The new file embeds the source and a readable history index. A recipient can read the index in plain JSON or open just the file in Finch. The native inspector regenerates canonical bytes. The browser reconstructs the index and checks selected fields, without verifying full schema or digests. The raw Lattice format remains separate and unchanged.

## G5 · Attempts to defeat the repair

| Challenge | Observation | Judgment |
|---|---|---|
| Hide claim@1 behind two newer handoffs | [v3 and v2](grandparent.packet.json) both lack the selected assessment. The archive still prints Lin’s reason on claim@1. | SUPPORTED_IN_SCOPE for discoverability |
| Replace Disagree with Reviewed | [Both decisions](superseded.packet.json) survive. Only the second belongs to the selected context. | SUPPORTED_IN_SCOPE |
| Move dissent onto another subject, detach then copy a binding, or alter attribution mechanically | Generated cases preserved earlier valid assessments and excluded invalid successors. A sibling review remained recoverable. | SUPPORTED_IN_SCOPE for tested bindings |
| Remove or duplicate rows, forge a reason, attribution, target, state or outcome | Browser file picker rejected ten inconsistent files. Native inspection also rejected an unrelated workspace edit with the old digest. | SUPPORTED_IN_SCOPE for these changes |
| Remove the entire objection and regenerate honestly from the shorter source | Standalone inspection accepted a consistent substitute. Checking against the original workspace or its independently known digest rejected it. | REFUTED_IN_SCOPE for authentication from one file |
| Infer that no objections ever existed | Deleted records, unbound text and discussions outside the supplied archive cannot be reconstructed. | NOT_IDENTIFIED_IN_SCOPE |
| Infer what the reviewer knew at a saved baseline | Later records are included in the archive. A baseline selects heads. It does not date a person’s knowledge. | NOT_IDENTIFIED_IN_SCOPE |

**Faults found during this pass.** The first CLI patch failed its disclosure test. I fixed it to require explicit opt-in for either JSON export command. A workspace at the native nesting limit failed on reimport because of extra envelope levels. The inspector now allows envelope depth while validating the embedded source under unchanged Lattice limits. The raw download and Finch packet initially shared a filename. They now differ. The test oracle also initially changed a head map without changing the state used by native lookup. A detached review exposed that test error. I corrected the harness and reran it. In the earlier F1 prose I also mixed up baseline 000 and original 034. The former had no warnings, the latter two.

**Evidence.** [Replay log](replay.txt) with local command paths normalized. The [history tests](../test_history.py) use Lattice’s mesh once per output version and vary selected review heads. The Python implementation instead traverses all versions together. Both rely on Lattice binding semantics. The browser implements the join separately. All 212 comparisons matched, including repeated selections from the same source. Nine standalone positive files and ten inconsistent browser files exercised the actual picker. [Seeded stress](stress.py) added 64 edit histories of 16 operations each, checked live and locked, totaling 338 review rows over 128 reads. These are deterministic exercises, with no statistical independence assumption.

The wider replay checked the browser’s 129 fixture exports, 26 upstream tests, the Emperor-family run, Lean’s 41 declarations, hosted Tailorbird and Splendida. These constrain the earlier exercise. They do not prove the new history join. I reused the recorded guest capture and did not reboot the OS in F2.

## G6 · Release boundary

**Release as experimental.** The user-authorized GitHub destination receives the fictional fixtures, source, [offline program](../Finch.html), [presentation](Finch-Code.html) and checks. Use the [README](../README.md) for reproduction. The published review examples contain fictional records only.

The main cost is disclosure. A Finch packet includes all workspace records, including unrelated and post-baseline entries. Do not use this mode across a narrower permission boundary. The script-free reader can also reveal older reasons. The browser declines files above 4 MiB. Use the native inspector for larger packets. The ancestor checks can be expensive on long assessment chains. I did not establish worst-case latency, authenticity, correctness of free-text judgments, or any advantage of ACR over another review method. My recommendation is to retain an independently controlled source digest and the intended output and selection whenever completeness matters.
