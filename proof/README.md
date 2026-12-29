# What a clean handoff can hide

The baseline and the re-pinned clock-and-watch withdrawal both have an empty list of mismatched source revisions. One supports the stipulated claim and the other leaves no route intact. **No function of this list alone can give the right answer in both cases.** Lean checks the argument in `mismatch_list_insufficient`.

In the opposite direction, withdrawing the station clock alone creates two mismatched references to one clock. The notebook and separately checked watch still furnish a route when the band registry is available. See `stale_control`. This counts occurrences on the three source routes. The Lattice handoff packet reports distinct affected inputs for these fixtures.

## Replay

Run these commands from this directory with Lean 4.19.0, Bash and GNU coreutils. Only Lean's bundled standard library is required.

```sh
bash check.sh
```

The script treats warnings as errors, inspects the axiom dependencies of all 41 theorem declarations, then regenerates both outputs from the freshly checked module in a temporary directory. It fails on a byte difference. The captured run in `check.log` reports only standard Lean `propext` and `Quot.sound` where axioms were used. The enumeration proofs use kernel reduction. For individual checks and CSV output, run any of the following.

```sh
lean -DwarningAsError=true Finch.lean
lean --run Finch.lean
lean --run Finch.lean repairs
```

## Which proof addresses which question?

| Question | Result in Finch.lean |
| --- | --- |
| What qualifies as support? | `support_iff` requires at least one nonempty route on which every input remains available. `cut_iff` characterizes failure by hitting every such route. |
| Can a copied route provide extra protection? | `duplicate_unchanged` proves copying a route leaves the result unchanged. `shared_failure` applies to any number of routes sharing one required input. |
| Does a withdrawal ever create support? | `withdrawal_antitone` rules this out for any fixed family of positive routes. `weather_control` proves that setting the unrelated weather bit preserves this result for Finch. |
| Why test single removals for minimality? | `irreducible_iff` proves the test equivalent to checking every proper subset for any property preserved by adding elements. The two applications are `minimalCut_iff` and `minimalRepair_iff`. |
| What connects the native rules? | `matches_bits` proves the Boolean formula. `route_masks` proves the positive bit test used in the Emperor-family program. `loss_masks` proves the complementary bit test used by the Splendida receiver. |
| Are all cuts accounted for? | `complete_masks` covers every seven-bit mask. `contains_obstruction` shows that loss is equivalent to containing one of the five minimal cuts. |
| Why these restoration choices? | `complete_repairs` covers all seven-bit repair masks. `repair_witness` shows that each minimal restoration is precisely the missing part of some route. |
| When can refreshing a citation change the answer? | `rebind_support` requires corresponding exact pins to have equal withdrawal status. `mechanical_repin` establishes this condition for the fixture policy. `watch_control` supplies a counterfactual valid W v2 that changes the refreshed result. |

## Read the outputs

A set bit means withdrawn. The weights of I, T, C, R, P, W, U are 1, 2, 4, 8, 16, 32, 64. The three sufficient routes are ITC, ITR and IPW. The table in `table.csv` contains all 128 masks, including 34 with support. The five inclusion-minimal cuts are I (1), TP (18), CRP (28), TW (34) and CRW (44).

The file `repairs.csv` lists 178 pairs of a held mask and a set of inputs whose restored validity would recover a route. Each set is minimal under inclusion. For mask 30, restoring P alone (16) works, as do the two larger choices TC (6) and TR (10). A restoration is a counterfactual assumption. The archive still needs actual evidence and assessment. Changing a citation by itself cannot supply either.

## Boundary of the claim

The [Lattice integration contract](https://github.com/KirtusJ/Lattice/blob/712071097c1ab8155fb35a4e12cdd62ff571bb07/docs/integration.md) distinguishes exact revisions, selection and canon. Its [worked example](https://github.com/KirtusJ/Lattice/blob/712071097c1ab8155fb35a4e12cdd62ff571bb07/docs/work.md) illustrates how updating a citation can preserve a wrong sentence. Finch stipulates its own positive route semantics in the [opening record](../charter.md). A withdrawal in version 2 disables reliance on both versions in this experiment. The original observation stays in the archive.

Lean models source pins as exact (source, revision) pairs. Its mismatch list covers source revision differences on the three routes only. The theorem excludes unsettled canon, incoming reviews, body changes, contradictory records and general graph traversal. The CSV comparisons exercise the software boundary separately. The proofs do not verify Lattice internals, native binaries, the compiler, the truth of the sighting or an editorial decision.
