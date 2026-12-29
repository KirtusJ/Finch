// A receiver for the exact, vendored Splendida finite invariant rule.
// The graph cycles through possible withdrawals and never restores a source.
#[allow(dead_code)] // This cyclic machine only constructs the two-successor variant.
#[path = "vendor/Splendida/invariant.rs"]
mod invariant;
use invariant::{check, explore, Next, Rejection, SearchError};
use std::{env, fs};

const MASKS: usize = 128;
const STATES: usize = 7 * MASKS;
type Table = [[u8; 7]; MASKS]; // direct drift counts, then the support bit
const CSV_HEADER: &str = "mask,photo,tag,field,claim,handoff,weather,support,sha256";

#[derive(Copy, Clone, Debug, PartialEq, Eq)]
struct State {
    mask: u8,
    cursor: u8,
}
const START: State = State { mask: 0, cursor: 0 };

// Parse the measured native rows strictly. The Python recorder binds each
// row to a workspace. The syntactic digest check here alone would not do so.
fn parse(text: &str) -> Table {
    let mut lines = text.lines();
    assert_eq!(lines.next(), Some(CSV_HEADER));
    let mut table = [[0; 7]; MASKS];
    for (n, row) in table.iter_mut().enumerate() {
        let fields: Vec<&str> = lines.next().expect("missing row").split(',').collect();
        assert_eq!(fields.len(), 9);
        assert_eq!(fields[0], n.to_string());
        for (cell, value) in row.iter_mut().zip(&fields[1..8]) {
            *cell = value.parse().expect("expected unsigned integer");
            assert_eq!(cell.to_string(), *value);
        }
        let hash = fields[8];
        assert!(hash.len() == 64 && hash.bytes().all(|b| b.is_ascii_hexdigit() && !b.is_ascii_uppercase()));
    }
    assert!(lines.next().is_none());
    table
}

fn edges(at: State) -> Next<State> {
    let next = (at.cursor + 1) % 7;
    Next::Both(
        State { mask: at.mask, cursor: next },
        State { mask: at.mask | (1 << at.cursor), cursor: next },
    )
}

// Independent dual form. These five losses are sufficient to hit all routes:
// I, TP, TW, CRP and CRW. The weather bit is intentionally outside them.
const LOSSES: [u8; 5] = [1, 18, 34, 28, 44];
fn inspect(at: State, table: &Table) -> Result<Next<State>, &'static str> {
    if at.mask >= 128 || at.cursor >= 7 { return Err("invalid state"); }
    let m = at.mask;
    let row = table[m as usize];
    let drift = [7u8, 11, 49, 0, 0, 64].map(|pins| (m & pins).count_ones() as u8);
    if row[..6] != drift { return Err("incorrect direct drift"); }
    let lost = LOSSES.iter().any(|&blocked| m & blocked == blocked);
    if row[6] != u8::from(!lost) { return Err("measured support differs from cut rule"); }
    let after = table[(m | (1 << at.cursor)) as usize];
    if row[6] < after[6] { return Err("withdrawal restored support"); }
    if at.cursor == 6 && (row[..5] != after[..5] || row[6] != after[6]) {
        return Err("weather altered the claim");
    }
    Ok(edges(at))
}

fn main() {
    let path = env::args().nth(1).expect("pass observed.csv");
    let table = parse(&fs::read_to_string(path).unwrap());
    let mut space = [START; STATES];
    // Search depends only on the transition graph. Check its output with
    // the stronger local rule, which additionally reads recorded observations.
    let walk = |s| Ok::<_, ()>(edges(s));
    let graph = explore(START, &mut space, walk).expect("must enumerate every state");
    assert_eq!(graph.len(), STATES);
    let mut visited = [[false; 7]; MASKS];
    for at in graph.iter().copied() {
        assert!(!visited[at.mask as usize][at.cursor as usize]);
        visited[at.mask as usize][at.cursor as usize] = true;
    }
    assert!(visited.into_iter().flatten().all(|b| b));
    let rule = |s| inspect(s, &table);
    check(START, graph, rule).expect("observation or closure failure");
    println!("ACCEPT all {} mask/cursor pairs, {} branch slots, {} unique single-source withdrawals",
             graph.len(), graph.len()*2, graph.len()/2);
    let supported = table.iter().filter(|r| r[6] == 1).count();
    println!("{} masks have support, {} have none", supported, MASKS-supported);
    let minima: Vec<_> = (0..MASKS).filter(|&m| {
        table[m][6] == 0 && (0..7).all(|b| (m & (1<<b)) == 0 || table[m ^ (1<<b)][6] == 1)
    }).collect();
    assert_eq!(minima, vec![1, 18, 28, 34, 44]);
    println!("Minimal losses in measured rows: {minima:?}");
    // Show that a damaged proposal, small search buffer and wrong
    // observations are not accepted under the same closure obligation.
    assert!(matches!(check(START, &graph[1..], rule), Err(Rejection::MissingStart)));
    let broken = check(START, &graph[..graph.len()-1], rule).unwrap_err();
    assert!(matches!(broken, Rejection::MissingEdge{..}));
    let mut short = [START; STATES - 1];
    assert_eq!(explore(START, &mut short, walk), Err(SearchError::Capacity));
    println!("REJECT missing start, missing successor {broken:?}, insufficient search space");
    // Neither shortcut agrees with the measured support rule.
    for (name, change) in [("empty direct claim drift", 0), ("any relevant drift", 1), ("bad pin count", 2)] {
        let mut candidate = table;
        for row in &mut candidate {
            match change {
                0 => row[6] = u8::from(row[3] == 0),
                1 => row[6] = u8::from(row[..3] == [0, 0, 0]),
                _ => {}
            }
        }
        if change == 2 { candidate[34][1] = 0; }
        let err = check(START, graph, |s| inspect(s, &candidate)).unwrap_err();
        assert!(matches!(err, Rejection::Local {..}));
        println!("REJECT {name}: {err:?}");
    }
    // Every one-cell support inversion must trigger rejection.
    for m in 0..MASKS {
        let mut corrupt = table;
        corrupt[m][6] ^= 1;
        assert!(matches!(check(START, graph, |s| inspect(s, &corrupt)), Err(Rejection::Local{..})));
    }
    println!("REJECT each of 128 single support-bit inversions");
}
