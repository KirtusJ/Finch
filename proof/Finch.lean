import Std

/-!
Finch • ACR / Lattice experiment

A route is one sufficient set of exact pins. All its pins must be available.
Alternative routes are disjoined. Invalid empty routes cannot supply support.
Withdrawing a pin disables every route containing it. This says nothing about
whether the recorded observation is true or whether an owner should act.
-/

namespace Finch

section Generic
variable {α : Type} [DecidableEq α]

def live (d r : List α) : Bool :=
  !r.isEmpty && !(r.any d.contains)

def support (rs : List (List α)) (d : List α) : Bool :=
  rs.any (live d)

def restore (d : List α) (x : α) : List α :=
  d.filter fun y => decide (y ≠ x)

/-- Remove each distinct member once. Duplicate occurrences are removed together. -/
def irreducible (p : List α → Bool) (d : List α) : Bool :=
  p d && d.all fun x => !(p (restore d x))

def minimalCut (rs : List (List α)) (d : List α) : Bool :=
  irreducible (fun s => !(support rs s)) d

def Proper (s d : List α) : Prop :=
  s ⊆ d ∧ ∃ x ∈ d, x ∉ s

theorem live_iff (d r : List α) :
    live d r = true ↔ r ≠ [] ∧ ∀ x ∈ r, x ∉ d := by
  simp [live, List.isEmpty_eq_false_iff, List.any_eq_false]

/-- Exact witnesses for a surviving branch. -/
theorem support_iff (rs : List (List α)) (d : List α) :
    support rs d = true ↔ ∃ r ∈ rs, r ≠ [] ∧ ∀ x ∈ r, x ∉ d := by
  simp only [support, List.any_eq_true, live_iff]

/-- A loss of all support is precisely a hit on every nonempty route. -/
theorem cut_iff (rs : List (List α)) (d : List α) :
    support rs d = false ↔ ∀ r ∈ rs, r ≠ [] → ∃ x ∈ r, x ∈ d := by
  rw [support, List.any_eq_false]
  constructor
  · intro h r hr hn
    have hit : r.any d.contains = true := by
      cases hh : r.any d.contains with
      | true => rfl
      | false => exact False.elim (h r hr (by simp [live, hn, hh]))
    simpa only [List.any_eq_true, List.contains_iff_mem] using hit
  · intro h r hr ok
    obtain ⟨hn, clean⟩ := (live_iff _ _).mp ok
    obtain ⟨x, hx, hd⟩ := h r hr hn
    exact clean x hx hd

/-- Withdrawal alone cannot introduce a new surviving branch. -/
theorem withdrawal_antitone {rs : List (List α)} {s d : List α}
    (h : s ⊆ d) (hd : support rs d = true) : support rs s = true := by
  obtain ⟨r, hr, hn, ha⟩ := (support_iff rs d).mp hd
  exact (support_iff rs s).mpr ⟨r, hr, hn, fun x hx hx' => ha x hx (h hx')⟩

/-- Copying an entire route does not increase its resistance to withdrawal. -/
theorem duplicate_unchanged (rs : List (List α)) (r d : List α) :
    support (r :: r :: rs) d = support (r :: rs) d := by
  simp only [support, List.any_cons, ← Bool.or_assoc, Bool.or_self]

/-- A common dependency defeats any number of nominally separate branches. -/
theorem shared_failure {rs : List (List α)} {d : List α} {x : α}
    (common : ∀ r ∈ rs, x ∈ r) (missing : x ∈ d) : support rs d = false :=
  (cut_iff rs d).mpr fun r hr _ => ⟨x, common r hr, missing⟩

theorem mem_restore (d : List α) (x y : α) :
    y ∈ restore d x ↔ y ∈ d ∧ y ≠ x := by
  simp [restore]

/-- Single deletions suffice for any property preserved by adding elements.
    Lists have set semantics, so order and duplicates are irrelevant. -/
theorem irreducible_iff (p : List α → Bool)
    (mono : ∀ {s d : List α}, s ⊆ d → p s = true → p d = true) (d : List α) :
    irreducible p d = true ↔
      p d = true ∧ ∀ s : List α, Proper s d → p s = false := by
  simp only [irreducible, Bool.and_eq_true, List.all_eq_true, Bool.not_eq_true']
  constructor
  · rintro ⟨hd, removeOne⟩
    refine ⟨hd, ?_⟩
    rintro s ⟨hsub, x, hx, hmiss⟩
    apply Bool.eq_false_iff.mpr
    intro hs
    apply Bool.eq_false_iff.mp (removeOne x hx)
    apply mono _ hs
    intro y hy
    exact (mem_restore d x y).mpr ⟨hsub hy, fun eq => hmiss (eq ▸ hy)⟩
  · rintro ⟨hd, removeSome⟩
    refine ⟨hd, ?_⟩
    intro x hx
    apply removeSome (restore d x)
    constructor
    · intro y hy
      exact ((mem_restore d x y).mp hy).1
    · exact ⟨x, hx, fun hh => ((mem_restore d x x).mp hh).2 rfl⟩

/-- Restoring any one member of a candidate cut recovers support exactly
    when every proper subset of the cut would have left support intact. -/
theorem minimalCut_iff (rs : List (List α)) (d : List α) :
    minimalCut rs d = true ↔
      support rs d = false ∧ ∀ s : List α, Proper s d → support rs s = true := by
  have mono : ∀ {s t : List α}, s ⊆ t →
      (!support rs s) = true → (!support rs t) = true := by
    simp only [Bool.not_eq_true', Bool.eq_false_iff]
    exact fun h hs ht => hs (withdrawal_antitone h ht)
  rw [minimalCut, irreducible_iff _ mono]
  simp only [Bool.not_eq_true', Bool.not_eq_false']

/-- What is still withdrawn if all items in f are restored? -/
def after (d f : List α) : List α := d.filter fun x => !(f.contains x)

theorem mem_after (x : α) (d f : List α) :
    x ∈ after d f ↔ x ∈ d ∧ x ∉ f := by
  simp [after, Bool.eq_false_iff, List.contains_iff_mem]

def recovers (rs : List (List α)) (d f : List α) : Bool :=
  support rs (after d f)

def minimalRepair (rs : List (List α)) (d f : List α) : Bool :=
  irreducible (recovers rs d) f

theorem recovers_mono (rs : List (List α)) (d : List α)
    {f g : List α} (h : f ⊆ g) (hf : recovers rs d f = true) :
    recovers rs d g = true := by
  apply withdrawal_antitone _ hf
  intro x hx
  obtain ⟨hd, hg⟩ := (mem_after x d g).mp hx
  exact (mem_after x d f).mpr ⟨hd, fun hx' => hg (h hx')⟩

/-- A proposed restoration works exactly when it covers every missing
    input on at least one nonempty route. -/
theorem recovers_iff (rs : List (List α)) (d f : List α) :
    recovers rs d f = true ↔
      ∃ r ∈ rs, r ≠ [] ∧ ∀ x ∈ r, x ∈ d → x ∈ f := by
  simp [recovers, support_iff, mem_after]

theorem minimalRepair_iff (rs : List (List α)) (d f : List α) :
    minimalRepair rs d f = true ↔
      recovers rs d f = true ∧ ∀ s : List α, Proper s f → recovers rs d s = false :=
  irreducible_iff _ (recovers_mono rs d) f

/-- Every minimal recovery is exactly the missing part of some route.
    This excludes padding the repair with an available or unrelated item. -/
theorem repair_witness {rs : List (List α)} {d f : List α}
    (h : minimalRepair rs d f = true) :
    ∃ r ∈ rs, r ≠ [] ∧ ∀ x, x ∈ f ↔ x ∈ r ∧ x ∈ d := by
  obtain ⟨hworks, hmin⟩ := (minimalRepair_iff rs d f).mp h
  obtain ⟨r, hr, hn, hinc⟩ := (recovers_iff rs d f).mp hworks
  refine ⟨r, hr, hn, fun x => ⟨?_, fun hx => hinc x hx.1 hx.2⟩⟩
  intro hx
  apply Decidable.byContradiction
  intro hno
  have hp : Proper (restore f x) f := by
    refine ⟨fun {y} hy => ((mem_restore f x y).mp hy).1, x, hx, ?_⟩
    exact fun hh => ((mem_restore f x x).mp hh).2 rfl
  apply Bool.eq_false_iff.mp (hmin _ hp)
  apply (recovers_iff _ _ _).mpr
  refine ⟨r, hr, hn, ?_⟩
  intro y hy hd
  apply (mem_restore f x y).mpr
  exact ⟨hinc y hy hd, fun eq => hno (eq ▸ And.intro hy hd)⟩

end Generic

/-- 0 = I, 1 = T, 2 = C, 3 = R, 4 = P, 5 = W, 6 = U. -/
def routes : List (List Nat) := [[0, 1, 2], [0, 1, 3], [0, 4, 5]]

def withdrawn (mask : Nat) : List Nat := (List.range 7).filter mask.testBit

def rule (d : List Nat) : Bool :=
  let ok := fun i => !(d.contains i)
  ok 0 && ((ok 1 && (ok 2 || ok 3)) || (ok 4 && ok 5))

theorem matches_rule (d : List Nat) : support routes d = rule d := by
  simp only [routes, support, live, rule, List.any_cons, List.any_nil,
             List.isEmpty_cons, Bool.not_false, Bool.true_and, Bool.or_false,
             Bool.not_or]
  generalize d.contains 0 = i
  generalize d.contains 1 = t
  generalize d.contains 2 = c
  generalize d.contains 3 = r
  generalize d.contains 4 = p
  generalize d.contains 5 = w
  cases i <;> cases t <;> cases c <;> cases r <;> cases p <;> cases w <;> rfl

theorem withdraw_bits (m j : Nat) (hj : j < 7) :
    (withdrawn m).contains j = m.testBit j := by
  apply Bool.eq_iff_iff.mpr
  simp [withdrawn, List.mem_range, hj]

/-- Bit-level interpretation of the CSV output. A set bit means withdrawn. -/
theorem matches_bits (m : Nat) :
    support routes (withdrawn m) =
      (!m.testBit 0 && ((!m.testBit 1 && (!m.testBit 2 || !m.testBit 3)) ||
                        (!m.testBit 4 && !m.testBit 5))) := by
  rw [matches_rule]
  simp only [rule, withdraw_bits m 0 (by decide), withdraw_bits m 1 (by decide),
             withdraw_bits m 2 (by decide), withdraw_bits m 3 (by decide),
             withdraw_bits m 4 (by decide), withdraw_bits m 5 (by decide)]

/-- U is deliberately outside the support rule, even when other pins change. -/
theorem weather_control (m : Nat) :
    support routes (withdrawn (m ||| 2^6)) = support routes (withdrawn m) := by
  simp only [matches_bits, Nat.testBit_or, Nat.testBit_two_pow]
  simp

/-- The shared clock is indispensable to both electronic routes.
    Notebook and watch evidence can still provide support. -/
theorem lose_clock (m : Nat) (ht : m.testBit 1 = true) :
    support routes (withdrawn m) = (!m.testBit 0 && (!m.testBit 4 && !m.testBit 5)) := by
  simp [matches_bits, ht]

theorem lose_identity (m : Nat) (hi : m.testBit 0 = true) :
    support routes (withdrawn m) = false := by
  apply shared_failure (x := 0)
  · simp [routes]
  · exact List.contains_iff_mem.mp ((withdraw_bits m 0 (by decide)).trans hi)

def masks : List Nat := List.range 128

set_option maxRecDepth 4096 in
set_option maxHeartbeats 4000000 in
theorem minimal_masks :
    masks.filter (fun m => minimalCut routes (withdrawn m)) = [1, 18, 28, 34, 44] := by
  decide +kernel

set_option maxRecDepth 4096 in
set_option maxHeartbeats 4000000 in
theorem surviving_count :
    (masks.filter (fun m => support routes (withdrawn m))).length = 34 := by
  decide +kernel

/-- Abstract inclusion-minimality statement for the entire seven-bit domain. -/
theorem complete_masks {m : Nat} (hm : m < 128) :
    m ∈ [1, 18, 28, 34, 44] ↔
      support routes (withdrawn m) = false ∧
      ∀ s : List Nat, Proper s (withdrawn m) → support routes s = true := by
  rw [← minimal_masks, List.mem_filter, minimalCut_iff]
  exact and_iff_right (List.mem_range.mpr hm)

/-- Exact dual in terms of withdrawn evidence, rather than surviving evidence. -/
def obstructions : List (List Nat) := [[0], [1, 4], [2, 3, 4], [1, 5], [2, 3, 5]]

theorem numbered_obstructions : [1, 18, 28, 34, 44].map withdrawn = obstructions := by
  decide

/-- Every held state contains one of the minimal cuts, and conversely.
    This covers lists of arbitrary length and arbitrary extra withdrawals. -/
theorem contains_obstruction (d : List Nat) :
    support routes d = false ↔ ∃ c ∈ obstructions, c ⊆ d := by
  have eq : (!support routes d) = obstructions.any (fun c => c.all d.contains) := by
    rw [matches_rule]
    simp only [obstructions, rule, List.any_cons, List.any_nil, List.all_cons,
               List.all_nil, Bool.and_true, Bool.or_false]
    generalize d.contains 0 = i
    generalize d.contains 1 = t
    generalize d.contains 2 = c
    generalize d.contains 3 = r
    generalize d.contains 4 = p
    generalize d.contains 5 = w
    cases i <;> cases t <;> cases c <;> cases r <;> cases p <;> cases w <;> rfl
  rw [← Bool.not_eq_true', eq, List.any_eq_true]
  simp only [List.all_eq_true, List.contains_iff_mem, List.subset_def]

/-- All inclusion-minimal restoration masks for a withdrawn mask. -/
def repairs (m : Nat) : List Nat :=
  masks.filter fun q => minimalRepair routes (withdrawn m) (withdrawn q)

theorem complete_repairs {m q : Nat} (hq : q < 128) :
    q ∈ repairs m ↔
      recovers routes (withdrawn m) (withdrawn q) = true ∧
      ∀ s : List Nat, Proper s (withdrawn q) → recovers routes (withdrawn m) s = false := by
  rw [repairs, List.mem_filter, minimalRepair_iff]
  exact and_iff_right (List.mem_range.mpr hq)

section MaskBridge

theorem small_mem (k : Nat) (hk : k < 128) (i : Nat) :
    i ∈ withdrawn k ↔ k.testBit i = true := by
  simp only [withdrawn, List.mem_filter, List.mem_range]
  refine ⟨And.right, fun hi => ⟨?_, hi⟩⟩
  apply Nat.lt_of_not_le
  intro h
  have hpow : 128 ≤ 2^i := Nat.pow_le_pow_right (by decide : 2 > 0) h
  exact Bool.eq_false_iff.mp (Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le hk hpow)) hi

/-- Mask k selects a set of pins. The other mask m marks the withdrawn pins.
    Requiring every selected position of m to equal b describes either an
    entirely available route (false) or a fully withdrawn obstruction (true). -/
theorem mask_test (m k : Nat) (hk : k < 128) (b : Bool) :
    (m &&& k) = (if b then k else 0) ↔ ∀ i ∈ withdrawn k, m.testBit i = b := by
  constructor
  · intro h i hi
    have hb := congrArg (fun v : Nat => v.testBit i) h
    have hki := (small_mem k hk i).mp hi
    cases b <;> simpa [Nat.testBit_and, hki] using hb
  · intro h
    apply Nat.eq_of_testBit_eq
    intro i
    rw [Nat.testBit_and]
    cases hki : k.testBit i with
    | false => cases b <;> simp [hki]
    | true =>
      rw [h i ((small_mem k hk i).mpr hki)]
      cases b <;> simp [hki]

theorem mask_zero (m k : Nat) (hm : m < 128) (hk : k < 128) :
    (m &&& k) = 0 ↔ ∀ i ∈ withdrawn k, i ∉ withdrawn m := by
  have h := mask_test m k hk false
  simpa only [small_mem m hm, Bool.not_eq_true] using h

theorem mask_full (m k : Nat) (hm : m < 128) (hk : k < 128) :
    (m &&& k) = k ↔ withdrawn k ⊆ withdrawn m := by
  have h := mask_test m k hk true
  simpa only [List.subset_def, small_mem m hm] using h

theorem numbered_routes : [7, 11, 49].map withdrawn = routes := by decide

/-- The positive test used by the Emperor-family route program. -/
theorem route_masks {m : Nat} (hm : m < 128) :
    support routes (withdrawn m) = true ↔ ∃ k ∈ [7, 11, 49], (m &&& k) = 0 := by
  rw [support_iff, ← numbered_routes]
  constructor
  · rintro ⟨r, hr, _, ok⟩
    obtain ⟨k, hk, rfl⟩ := List.mem_map.mp hr
    have hlt : k < 128 := by
      simp at hk
      omega
    exact ⟨k, hk, (mask_zero m k hm hlt).mpr ok⟩
  · rintro ⟨k, hk, ok⟩
    have hlt : k < 128 := by
      simp at hk
      omega
    refine ⟨withdrawn k, List.mem_map_of_mem hk, ?_, (mask_zero m k hm hlt).mp ok⟩
    simp at hk
    rcases hk with rfl | rfl | rfl <;> decide

/-- The dual test used by the Splendida receiver. -/
theorem loss_masks {m : Nat} (hm : m < 128) :
    support routes (withdrawn m) = false ↔
      ∃ k ∈ [1, 18, 28, 34, 44], (m &&& k) = k := by
  rw [contains_obstruction, ← numbered_obstructions]
  constructor
  · rintro ⟨c, hc, ok⟩
    obtain ⟨k, hk, rfl⟩ := List.mem_map.mp hc
    have hlt : k < 128 := by
      simp at hk
      omega
    exact ⟨k, hk, (mask_full m k hm hlt).mpr ok⟩
  · rintro ⟨k, hk, ok⟩
    have hlt : k < 128 := by
      simp at hk
      omega
    exact ⟨withdrawn k, List.mem_map_of_mem hk, (mask_full m k hm hlt).mp ok⟩

end MaskBridge

section Pinning

/-- Pin identity involves both the source and its exact revision. -/
structure Pin where
  src : Nat
  rev : Nat
  deriving DecidableEq

/-- Replace the pin on each cited input without adding or removing routes. -/
def rebind {α β : Type} (f : α → β) (rs : List (List α)) : List (List β) :=
  rs.map (List.map f)

/-- Only cited statuses are required to agree. Different exact identities
    can otherwise be withdrawn independently before and after rebinding. -/
theorem rebind_support {α β : Type} [DecidableEq α] [DecidableEq β]
    (f : α → β) (rs : List (List α)) (before : List α) (next : List β)
    (same : ∀ r ∈ rs, ∀ x ∈ r, f x ∈ next ↔ x ∈ before) :
    support (rebind f rs) next = support rs before := by
  apply Bool.eq_iff_iff.mpr
  rw [support_iff, support_iff]
  constructor
  · rintro ⟨s, hs, hn, ha⟩
    obtain ⟨r, hr, rfl⟩ := List.mem_map.mp hs
    refine ⟨r, hr, fun hh => hn (hh ▸ rfl), ?_⟩
    intro x hx hbad
    exact ha (f x) (List.mem_map_of_mem hx) ((same r hr x hx).mpr hbad)
  · rintro ⟨r, hr, hn, ha⟩
    refine ⟨r.map f, List.mem_map_of_mem hr, ?_, ?_⟩
    · simpa using hn
    · intro y hy hbad
      obtain ⟨x, hx, rfl⟩ := List.mem_map.mp hy
      exact ha x hx ((same r hr x hx).mp hbad)

def refresh (selected : Nat → Nat) (p : Pin) : Pin :=
  ⟨p.src, selected p.src⟩

/-- Mismatch of cited source revision versus selected revision only.
    Other Lattice diagnostics and review bindings are outside this model. -/
def drift (selected : Nat → Nat) (rs : List (List Pin)) : Bool :=
  rs.any fun r => r.any fun p => decide (p.rev ≠ selected p.src)

theorem refresh_clears_drift (selected : Nat → Nat) (rs : List (List Pin)) :
    drift selected (rebind (refresh selected) rs) = false := by
  simp [drift, rebind, List.any_eq_false, List.forall_mem_map, refresh]

/-- The archive fixture stipulates that a withdrawal disables reliance on
    both v1 and v2. The original snapshot remains available for inspection. -/
def blocked (d : List Nat) : List Pin :=
  d.flatMap fun x => [⟨x, 1⟩, ⟨x, 2⟩]

theorem blocked_iff (x v : Nat) (d : List Nat) :
    (Pin.mk x v) ∈ blocked d ↔ x ∈ d ∧ (v = 1 ∨ v = 2) := by
  simp [blocked, List.mem_flatMap]
  constructor
  · rintro ⟨y, hy, ⟨rfl, hv⟩ | ⟨rfl, hv⟩⟩
    · exact ⟨hy, Or.inl hv⟩
    · exact ⟨hy, Or.inr hv⟩
  · rintro ⟨hx, hv | hv⟩
    · exact ⟨x, hx, Or.inl ⟨rfl, hv⟩⟩
    · exact ⟨x, hx, Or.inr ⟨rfl, hv⟩⟩

def initial (x : Nat) : Pin := ⟨x, 1⟩
def heads (d : List Nat) (x : Nat) : Nat := if x ∈ d then 2 else 1

/-- For every withdrawal pattern and every family of source routes,
    stale and refreshed citations yield the same support in this fixture. -/
theorem mechanical_repin (rs : List (List Nat)) (d : List Nat) :
    let stale := rebind initial rs
    let fresh := rebind (refresh (heads d)) stale
    drift (heads d) fresh = false ∧
    support fresh (blocked d) = support stale (blocked d) ∧
    support stale (blocked d) = support rs d := by
  refine ⟨refresh_clears_drift _ _, ?_, ?_⟩
  · apply rebind_support
    intro r hr p hp
    obtain ⟨s, _, rfl⟩ := List.mem_map.mp hr
    obtain ⟨x, _, rfl⟩ := List.mem_map.mp hp
    by_cases hx : x ∈ d <;> simp [refresh, initial, heads, hx, blocked_iff]
  · apply rebind_support
    intro r hr x hx
    simp [initial, blocked_iff]

/-- T and W withdrawn, mask 34. If W v2 instead supplied a valid check,
    the very same refreshed route would recover. That control violates the
    unchanged-status premise and demonstrates that the premise matters. -/
theorem watch_control :
    let d := withdrawn 34
    let stale := rebind initial routes
    let fresh := rebind (refresh (heads d)) stale
    let alternate := restore (blocked d) (Pin.mk 5 2)
    drift (heads d) stale = true ∧ drift (heads d) fresh = false ∧
    support stale (blocked d) = false ∧ support fresh (blocked d) = false ∧
    support stale alternate = false ∧ support fresh alternate = true := by
  decide

/-- The ordered list includes repeated occurrences. In particular both
    electronic routes cite the same clock. This projection omits no-canon
    flags, incoming reviews and every other kind of Lattice metadata. -/
def mismatches (selected : Nat → Nat) (rs : List (List Pin)) : List Pin :=
  rs.flatten.filter fun p => decide (p.rev ≠ selected p.src)

theorem mismatch_iff (selected : Nat → Nat) (rs : List (List Pin)) :
    drift selected rs = true ↔ ∃ p, p ∈ mismatches selected rs := by
  simp only [drift, List.any_eq_true, mismatches, List.mem_filter, List.mem_flatten]
  constructor
  · rintro ⟨r, hr, p, hp, h⟩
    exact ⟨p, ⟨r, hr, hp⟩, h⟩
  · rintro ⟨p, ⟨r, hr, hp⟩, h⟩
    exact ⟨r, hr, p, hp, h⟩

/-- Clock withdrawal leaves two mismatched references to a single source
    while the third route survives. -/
theorem stale_control :
    let d := withdrawn 2
    let stale := rebind initial routes
    mismatches (heads d) stale = [⟨1, 1⟩, ⟨1, 1⟩] ∧
    support stale (blocked d) = true := by
  decide

/-- There is no correct decision function of the exact mismatch list alone,
    even on just the aligned baseline and the re-pinned mask 34. -/
theorem mismatch_list_insufficient :
    let baseline := rebind initial routes
    let d := withdrawn 34
    let fresh := rebind (refresh (heads d)) baseline
    ¬ ∃ classify : List Pin → Bool,
      classify (mismatches (heads []) baseline) = support baseline (blocked []) ∧
      classify (mismatches (heads d) fresh) = support fresh (blocked d) := by
  rintro baseline d fresh ⟨classify, hb, hf⟩
  have same : mismatches (heads []) baseline = mismatches (heads d) fresh := by
    decide
  have diff : support baseline (blocked []) ≠ support fresh (blocked d) := by
    decide
  exact diff (hb.symm.trans ((congrArg classify same).trans hf))

end Pinning

end Finch

open Finch in
def main (args : List String) : IO Unit := do
  match args with
  | [] =>
    IO.println "mask,support,minimal_cut"
    for m in masks do
      let d := withdrawn m
      IO.println s!"{m},{(support routes d).toNat},{(minimalCut routes d).toNat}"
  | ["repairs"] =>
    IO.println "mask,repair"
    for m in masks do
      if !(support routes (withdrawn m)) then
        for q in repairs m do
          IO.println s!"{m},{q}"
  | _ => throw (IO.userError "Usage: lean --run Finch.lean [repairs]")
