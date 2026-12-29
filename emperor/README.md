# Finch • When one surviving route matters

At Reed Point, removing the station clock invalidates both electronic timestamps. Lin's notebook and separate watch check still survive with the band registry. The trial asks whether a detector can tell **one** surviving route from **none**. A single changed byte makes the difference.

## Two questions for the same eight bytes

For an unsigned route count `n`, return 1 if the three stipulated routes are all gone. The receiver sets the inclusive limit to 0 before examining either program. These are System V x86-64 function bodies under Emperor's SP01 profile.

| Program | Literal bytes | Emperor | Splendida | Canary range contract | Masks misclassified |
|---|---|---|---|---|---|
| Zero only | `83 ff 01 19 c0 f7 d8 c3` | Accept | Exact request echoed | Accepted | 0 |
| Deliberate mutant | `83 ff 02 19 c0 f7 d8 c3` | Reject | Least witness 1, actual 1, expected 0 | Accepted | 22 |

Both return 0 or 1. That is the extent of the result clause in [empty.json](empty.json). Canary also checks execution against its machine contract. A strong safety result still leaves the question of which answer is correct. The discrepancy at withdrawal mask 2 supplies a concrete answer. The mutant declares the record unsupported when exactly one route remains. Splendida separately refused a trailing byte as outside the grammar, with status 2.

## Bridge from the archive to the bytes

[finch.txt](finch.txt) is a Humboldt 0.6.0 program. Each bit in the seven-bit input denotes withdrawal, with I, T, C, R, P, W, U in order from the least significant bit. It counts intact routes ITC, ITR and IPW, then emits [outcomes.csv](outcomes.csv). The count measures complete routes and carries no independence or probability interpretation. The table is a prediction from the stipulated policy, independent of Lattice's implementation. Compare the two before using it.

For each failed mask Humboldt inspects strict subsets until it finds a smaller failure or exhausts them. The Python oracle instead checks monotonicity on all 448 one-bit edges and then checks each immediate predecessor. Both find minimal failure masks 1, 18, 28, 34 and 44. Of 128 masks, respectively 94, 22, 10 and 2 leave zero, one, two and three routes. The weather bit never changes support.

Humboldt also emits the two SP01 byte strings. The replay requires byte equality with the intended sources before either reaches a checker. Canary ran each under its own checked module on counts 0, 1, 2, 3 and 4294967295. The first four cover every possible count here. The replay projects those results onto the independently checked 128-entry count vector. Ten native calls cover both variants. The recorded [receipt](receipt.json) includes the resulting error masks, status codes, response bytes and file digests.

## Replay

Run from this directory with Python 3.10 or newer. No dependency installation or external requests are needed for these two commands.

```sh
python3 replay.py
python3 -B test_replay.py -v
```

The first command recomputes the table, checks local input hashes and inspects the saved SP01 results. The second checks the original and rejects all 256 individual verdict or cut flips, a changed witness and every single deletion from the 22-mask error list. Neither invokes a native checker.

For native execution use Linux x86-64 and a trusted copy of the pinned Humboldt binary. The Lattice build used here contained the identical binary. From this directory set `HUMBOLDT` to its absolute path or put `humboldt` on PATH.

```sh
python3 replay.py --native
```

That command recompiles the Humboldt program, compares the HB03 and EH02 digests, evaluates all masks and checks two refusals, including an exhausted step budget with no partial standard output. To repeat the complete experiment, put the three upstream repositories in a common source directory. Obtain the pinned inputs once, or supply identical local trees. The following example also obtains the Humboldt runtime if needed.

```sh
D=$(mktemp -d)
for repo in Humboldt Emperor Splendida Canary
do
  rev=$(python3 -c 'import json,sys; print(json.load(open("pins.json"))[sys.argv[1]]["commit"])' "$repo")
  git clone --no-checkout "https://github.com/KirtusJ/$repo.git" "$D/$repo" || exit 1
  git -C "$D/$repo" checkout --detach "$rev" || exit 1
done
chmod +x "$D/Humboldt/humboldt"
HUMBOLDT="$D/Humboldt/humboldt" python3 replay.py --family "$D"
```

Rust and Cargo 1.100.0 were used for the full run. The replay copies only the files pinned in [pins.json](pins.json) into a temporary directory, checks their SHA-256 digests, builds Emperor's reference checker, the original Splendida SP01 CLI and the Canary CLI, and compares the new results to the receipt. The Splendida build uses a small crate root exposing only the unmodified `threshold` and `sp01` modules. Cargo builds Canary offline with its lock file. A full successful run prints the receipt again. The recorded hashes support comparison with these inputs. They cannot authenticate the archive by themselves.

## Source boundaries

- [Humboldt language](https://github.com/KirtusJ/Humboldt/blob/32e42db79d6a222f8ee434e8cf417022855d6b6c/src/page.txt) and [Emperor EH02 profile](https://github.com/KirtusJ/Humboldt/blob/32e42db79d6a222f8ee434e8cf417022855d6b6c/docs/EH02.md) define the computation and its execution limits.
- [Emperor SP01 grammar](https://github.com/KirtusJ/Emperor/blob/623e13657eeaa76757afd4e41591a4212247db1b/languages/x86-64/README.md) defines the threshold question and platform assumptions.
- [Splendida interface](https://github.com/KirtusJ/Splendida/blob/229b72d5b2b566f139eb50a7de7455df45afa2bc/docs/interface.md) defines the success echo, counterexample and refusal.
- [Canary family example](https://github.com/KirtusJ/Canary/blob/c4fff4b2cd0ab9afb8341ff56eb597610a6aa665/examples/family/README.md) inspired passing the same bytes through different contracts.

The SP01 result concerns only the final threshold applied to a count. Its scope excludes the derivation of the count, Lattice's document model, Lean's separate mathematical development and the truth of a sighting. Multiple implementations share a case specification and could share a specification error.
