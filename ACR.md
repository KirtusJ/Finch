# The clock, the watch and the empty warning list

> Historical F1 report. F2 corrects the baseline label in the warning comparison below. Original 034 had two warnings. The [new review](review/Finch-ACR.md) supersedes the old handoff guidance.

**Finch F1 · experimental construction and assessment · 29 December 2026**

A handoff can be internally consistent while the evidence no longer supports its conclusion. In this exercise, two time checks were withdrawn. Updating every outgoing citation removed two warnings. It restored zero usable routes. The one remaining workspace alert concerns an incoming review on an earlier claim version.

**Practical finding.** Preserve the exact packet, retrieve the incoming judgments on those revisions, compare the immediate parent where it matters, and bind the result to the complete source snapshot. Inspect what changed before deciding whether the claim still stands. The [paired reader](evidence/paired-reader.html) shows this sequence. A trusted source and a responsible editor are still needed.

## G1 · Basis and scope

The [opening record](charter.md) defines one construction target, F1. Its claims were constructed for this exercise. The user commissioned a program about ACR Core and Lattice, and retained decisions about adoption or publication. The archive scenario supplies no factual claim about an actual bird. The labels below use the Core finding vocabulary in a focused exercise. No claim of formal protocol conformance, independent validation or certification is made.

| Basis | Inspected material and function | Limit |
|---|---|---|
| [ACR protocol](https://github.com/KirtusJ/acr-protocol/blob/532032da7f9b6182f3da14076672cb0a590ec90f/method/MODULES/01_Core/SOURCE/Specification.md) and [Scarlett Core](https://github.com/KirtusJ/scarlett/blob/af51f0b050501fa47e229d88adc861c35d2f6f41/publications/scarlett/method/MODULES/01_Core/SOURCE/Specification.md) | Core 1.0 §§1.1–1.3 and 2.1–2.5 for authority, commissioning and scope, §§4.3–5.2 for repeated evidence, objections, rechecking and findings, §6.1 for G1/G5/G6, §10.3 for bounded trials, §14.2 for evaluation limits | Both repositories supply the same normative text. Two copies do not corroborate effectiveness. The four descriptor entries matched the checked bytes in each tree. No specialist module or command interface is claimed. |
| [Lattice graph contract](https://github.com/KirtusJ/Lattice/blob/712071097c1ab8155fb35a4e12cdd62ff571bb07/docs/contract.md) and [integration guide](https://github.com/KirtusJ/Lattice/blob/712071097c1ab8155fb35a4e12cdd62ff571bb07/docs/integration.md) | Exact revisions, selected heads, locks, graph impact, packet projection and incoming review lookup. Examined [query](https://github.com/KirtusJ/Lattice/blob/712071097c1ab8155fb35a4e12cdd62ff571bb07/core/query.py), [review](https://github.com/KirtusJ/Lattice/blob/712071097c1ab8155fb35a4e12cdd62ff571bb07/core/review.py) and [handoff](https://github.com/KirtusJ/Lattice/blob/712071097c1ab8155fb35a4e12cdd62ff571bb07/core/handoff.py) code, then ran the native graph and packet paths | A pin is a versioned reference. In Lattice, mechanical repair deliberately leaves substantive judgment to the reviewer. These examples establish no Lattice defect. |
| [W3C PROV-DM](https://www.w3.org/TR/2013/REC-prov-dm-20130430/#component2) | Recommendation of 30 April 2013, component 2 on derivation and revision. Motivates separating an original observation, its successor and a downstream use | Vocabulary and design grounding only. No claim of PROV serialization or automatic attribution. |
| [NASA Fault Tree Handbook with Aerospace Applications](https://s3vi.ndc.nasa.gov/ssri-kb/static/resources/Fault%20Tree%20Handbook_NASA.pdf#page=45) | Version 1.1, chapter 3, printed pp. 30–31. Minimal cuts and success paths motivate the inclusion tests used here | Structural analogy. No reliability estimate, event rate or independence assumption was imported. |

[Input pins and hashes](runs/inputs.json) identify the source versions. The SHA-256 of each Core specification was `649211ff2d765e06b5d5eb31dc80af6f97aedea242f2dcb5b77b3fa270ef34d6`. Local copies of the pinned checkouts supplied the builds. GitHub comparisons confirmed the Core text in both repositories and Lattice’s query source. The two external references ground terminology and the method. They supply no Reed Point observations.

## What the experiment stipulates

The reference claim in the archive is “Juniper was recorded at Reed Point before noon on 14 May 2026.” Each active record is assumed applicable to the observed event, place, day and band. The stated time error bounds must apply to the actual readings, including the absence of an unaccounted reset. Merely promising accuracy through true noon could permit a post-noon reset showing an earlier time. The model excludes that counterexample by an explicit premise. It does not establish the premise.

| Record | Weight when withdrawn | Required by |
|---|---:|---|
| I · Registry identifying band F17 | 1 | Every route |
| T · Station clock check | 2 | Photograph and tag reader |
| C · Camera frame | 4 | Photograph |
| R · Radio-tag observation | 8 | Tag reader |
| P · Observer notebook | 16 | Field observation |
| W · Separate watch check | 32 | Field observation |
| U · Weather log | 64 | Unrelated site note only |

Under the stated bounds, the three latest possible times are 11:43, 11:44 and 11:49. Each is strictly before noon. This is a derivation from synthetic inputs. A complete route needs all three of its sources, and one such route suffices by local policy.

`I AND ((T AND (C OR R)) OR (P AND W))`

Here letters denote available evidence. The integer mask encodes withdrawals, so a set bit removes the corresponding evidence. The clock and watch are distinct timing dependencies. Even a separate timing source still needs I. The number of complete routes is not a count of independent confirmations. Other policies, negative evidence and conflicts require a new assessment.

Every mask starts from the same locked selection. Each withdrawn record receives a v2 whose statement removes reliance on v1 and provides no replacement. Unchanged records keep their exact history. The separate re-pin control updates the three route cards, the claim and the handoff on mask 34. It keeps the old conclusions and the original dissent. Record timestamps are simulated. The two tools share the same inputs when reporting host and guest results.

## G5 · What was checked

| Question and acceptance criterion | Executed check | Finding |
|---|---|---|
| Does the outgoing handoff flag exactly the withdrawn cited sources once each? | Every mask passed the native source comparison, expected link and warning checks, lock and assessment checks. U remained outside the handoff. | **SUPPORTED_IN_SCOPE** for these 128 original-pin cases. |
| Is support lost whenever any relevant warning appears? | Case 002 has one distinct clock warning, two direct alerts and a surviving field route. In total 32 of 128 masks combine warnings and surviving support. | **REFUTED_IN_SCOPE** for this universal shortcut. |
| Does an outgoing packet without warnings guarantee a usable route? | Baseline 000 and re-pinned case 034 share an empty warning list. They have three and zero surviving routes respectively. | **REFUTED_IN_SCOPE** once the extra revision control is included. Their full packet bytes differ. |
| Can the outgoing packet alone identify the presence of a bound incoming objection? | In a controlled copy of case 034 the assessment component was detached, with reason and edge retained. The outgoing packet bytes and source-projection check still matched. The lookup changed from one bound judgment to zero. | **NOT_IDENTIFIED_IN_SCOPE** from the packet alone. The [paired control](evidence/controls.json) exhibits two compatible sources. |
| Do the four implementations agree on availability? | [Cross-check](runs/integration.txt) joins the native Lattice-based evaluator, Tailorbird host receiver, Humboldt and Lean by mask. Repeated, missing and out-of-order rows fail. | **SUPPORTED_IN_SCOPE** for 128 support bits. Agreement is conditional on the same interpretation of the records. |
| Was Juniper actually present before noon? | No independent observation, provenance check of a real band or measurement calibration is available. | The modeled inference is **CONDITIONAL** where a route survives. It is **UNRESOLVED** where none survives. There is no real-world sighting finding or release instruction. |

A change to a material dependency requires a recheck. This obligation and support are separate. A re-pin can leave the obligation open even after differences disappear. An assessment bound to claim@1 stays on claim@1 when a successor is produced.

### The four decisive states

| State | Distinct outgoing warnings | Direct workspace alerts | Current incoming judgments | Usable routes |
|---|---:|---:|---:|---:|
| Original | 0 | 0 | 1 | 3 |
| Station check withdrawn | 1 | 2 | 1 | 1 |
| Both time checks withdrawn | 2 | 3 | 1 | 0 |
| Same loss after updating pins | 0 | 1 | 0 | 0 |

In the last row the selected objection still points to claim@1. The current handoff now cites claim@2. Asking for handoff@1 under the current selection recovers the objection and **seven** warnings, including superseded route, claim and handoff versions. That differs from reading the original baseline. A packet alone cannot discover the incoming judgment. The companion tool retrieves it from the workspace. The [historical context](evidence/repinned.historical.json) names the [historical packet](evidence/repinned.oldPacket.json).

### Enumeration and challenges

- **Coverage.** All 128 bit patterns were enumerated without sampling. Respectively 94, 22, 10 and 2 have zero, one, two or three complete routes. The weather control doubles each six-source combination. These are state counts, not empirical frequencies.
- **Minimal cuts.** I, TP, TW, CRP and CRW are the five inclusion-minimal withdrawals that break all routes. Removing any member of a given cut restores at least one route. Of 448 distinct single-withdrawal edges, 84 cross from support to no support. Counts for I, T, C, R, P, W, U are 34, 18, 6, 6, 10, 10 and 0. Inclusion-minimal sets need not have minimum size.
- **Restoration.** Lean and enumeration found [178 minimal restoration choices](proof/repairs.csv) over the 94 failed masks. For mask 30, P alone works, as do TC and TR. These are counterfactual changes to record availability. Actual restoration requires evidence.
- **Scope counterexample.** Within the original 128, the warning IDs do determine support, because every relevant changed version there represents withdrawal. The extra re-pin is essential to the stronger counterexample. Even before it, counts can mislead. Masks 6 and 18 share two warnings and three direct alerts. Only mask 6 leaves the field route.
- **Nonunique projections.** The 128 workspaces yield 65 distinct packet IDs. Cases 2 and 66 have different source snapshots and identical packet and context bytes. The extra weather revision falls outside the handoff. Cases 0 and 64 differ in generation. This is projection behavior, with no hash collision.
- **Check strength.** A copy of case 034 with warnings removed and an updated checksum passed internal consistency. It was exactly the packet of weather-only case 064. It failed against the intended case 034 source and original receipt. Recomputing the wrong scope cannot recover missing information.

### Implementation boundaries

| Component | Observed | Remaining boundary |
|---|---|---|
| [Lattice](runs/lattice.txt) | Built the checked Canary graph backend and Humboldt programs. Exercised apply, repair, lock, diff, trace via packet, impact, diagnostics, board flags, review context, source checks and guarded writes. All 26 selected upstream tests passed. | Selected paths only. A visible disagreement is an invitation to examine a reason. The software cannot decide credibility. |
| [Lean](proof/README.md) | Lean 4.19.0 checked 41 theorem declarations. Includes positive-route monotonicity, duplicate invariance, cut and repair characterizations, bit-mask equivalences and the re-pin counterexample. | The mathematical model excludes Lattice internals, UI, compilers, authenticity and negative evidence. The separate valid-successor example shows why unconditional rejection after any change is too strong. |
| [Emperor family](emperor/README.md) | Humboldt produced the table and HB03/EH02 artifacts during replay. A one-byte mutant passed Canary's range contract but failed the Emperor and Splendida zero predicate at one remaining route. The difference misclassifies 22 masks. | Both detectors were run on five counts each, with the resulting outputs mapped across the 128 cases. The range contract is intentionally weaker than the actual question. |
| [Splendida](lab/check.txt) | The Rust invariant checker accepted 896 mask and cursor states with 1,792 branch slots. It rejected missing coverage, insufficient buffer, both shortcuts, a corrupted direct count and each single inversion of the 128 measured support bits. | The finite transition rule and local checks were supplied by this project. No claim about arbitrary graphs or the suitability of the rule follows. |
| [Tailorbird OS](lab/README.md) | On the host, the actual OS document engine ran all 128 cases and the separate control. In QEMU the guest ran case 034, wrote a Revisit assessment, and copied it through its notes folder. Its 8,800 bytes matched the host. A [repeat boot](runs/guest_repeat.json) returned the same content. | One case in the booted OS. No physical hardware or reboot-persistence claim. The bare receiver checks structured data. It is insensitive to some prose and lock changes. |
| [Browser](runs/browser.txt) | Four views at 13 widths, 129 state renderings, paired outputs, exact review submissions and minimal-change options. Four downloads were exercised through the native CLI. Wrong-snapshot and duplicate writes failed. | Headless Chromium on Linux only. A passing layout check does not establish usability or accessibility for all readers. No server or remote delivery was tested. |
| [Reader transfer](runs/reader.txt) | 212 browser queries against Lattice, with 2,899 exact ID/version occurrences, 710 warning rows and 149 judgments compared as multisets. Three missing-selection requests were rejected by both. Includes 62 queries on upstream examples. | The browser provides a bounded preview. This comparison covers specified fields on parsed inputs. Separate raw-file tests cover import errors. Native verification is required to compare the source and complete pair. |

### Corrections and adverse results preserved

A separate AI critic and the component authors tested the implementation with knowledge of its intended meaning. They were not blinded. These were development probes, not a reserved evaluation.

- The early route evaluator accepted changes to a relation, propagation flag and date. The structured kernel still cannot interpret arbitrary prose. The outer evaluator now requires the exact canonical fixture. The extra re-pin input also receives its own digest check before the Tailorbird replay.
- An early test checked dissent text too loosely. A simulated result with a wrong revision, outcome or historical packet reference could pass. The current checks compare the entire judgment, historical packet binding and precise diagnostic edges. No corrupted upstream result was observed.
- The re-pin host probe covers five direct counts plus support. Earlier wording included weather in that specific probe. The live desktop comparison separately checks the remaining objection edge.
- Browser work corrected the method dialog, explicit outcome preservation, whitespace-only reasons and keyboard focus. A numeric type test found that parsing 1.0 as 1 could present a review that native Lattice would leave unbound. The file preview now refuses decimal or exponent notation for version fields. Its direct parsed-object comparison cannot recover original numeric spelling.
- The first test launcher lacked its system browser binary. The recorded browser replay used Chrome for Testing 151.0.7922.34. Test-only mistakes around a collapsed disclosure, case-sensitive heading, a misselected fixture row and browser polling were corrected before the clean run.
- No program can infer an actual clock calibration or a verified human identity from these labels alone. The review object’s author field is a local label. The editor owns the next practical act.

## G6 · Handoff

The delivered program includes the self-contained exercise, a native paired reader and verifier, full Lattice fixtures and the returned guest workspace. The reusable reader and paired comparison were added after the initial construction brief in response to the missing-context control. They do not change the original answer key. The final check compared the delivery with the requested technologies and use case. The 128-state trial is complete. The wider product assessment remains **PARTIAL**.

The user was principal. The primary AI built the program, directed the integration, assessed the evidence and prepared delivery. Three concurrent AI work assignments covered Lean, the Emperor family and the Tailorbird/Splendida receiver. A separate AI critic tested adverse cases and compared browser projections with Lattice. All shared one case specification and host. This is coordinated development with role overlap. No participant calibration was used.

The run used connected GitHub reads, cached checkouts and tools, public technical references, a local Linux workspace, native programs, Chromium and isolated QEMU sessions. It began about 20:55 UTC on 29 December 2026. Construction, tests, repeated guest work and packaging fit within the ten-minute setup and thirty-minute build allowance. The cost record is elapsed wall time and execution scope. Token, human-attention and monetary costs were not metered. No action changed the source repositories, delivered an external message or authorized publication. Further use on consequential records calls for its own commission and source inspection.
