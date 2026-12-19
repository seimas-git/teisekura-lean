import LtLaw.Index

/-!
# LtLaw.Basic: pagrindiniai tipai / core types for formalised Lithuanian law

Lietuvos Respublikos teisės aktai kaip paprastos Lean reikšmės: struktūra
(straipsniai, dalys, punktai) ir nuorodos; klaidos yra duomenys, patikrinimai
yra sprendžiamos funkcijos, kurių rezultatus Lean branduolys įrodo
sugeneruotose dalyse (`LtLaw/Gen/ShardNN.lean`).

The law as plain Lean values, faults as data, checks as decidable functions
whose results are proved in the generated shards. Core Lean only, no Mathlib.
Modelled on `richardsondx/lean-canadian-law`.
-/

namespace LtLaw

/-- The numbered subdivisions of an article: a list of parts (dalis, `2.`), each
    with its points (punktas, `3)`), each with its sub-points (papunktis, `a)`).
    `(partLabel, [(pointLabel, [subPointLabel])])`. Points that precede any
    numbered part sit under the part with the empty label `""`. Labels are
    canonical (superscripts flattened, `7¹` = `71`). -/
abbrev Parts := List (String × List (String × List String))

/-- One article (straipsnis) of an instrument.
    `label` is the article number as written (`"5"`, `"2.1371"`, `"22(1)"`,
    superscripts flattened as in the source, e.g. `"301"` for 30¹).
    `repealed` is true when the heading says the article lost force. -/
structure Section where
  ctx : String
  label : String
  title : String
  repealed : Bool
  parts : Parts
  deriving DecidableEq, Repr

/-- A reference to a part / point / sub-point (`""` = not cited) of the article at `pos` of the
    same instrument; `(ctx, label)` names that article. -/
structure SubRef where
  site : String
  ctx : String
  label : String
  part : String
  point : String
  sub : String
  pos : Nat
  deriving DecidableEq, Repr

/-- A citation of ANOTHER instrument by name, resolved by the generator:
    `idx` is the cited instrument's index in `registry`, `tik` its `ik` (guards against a wrong
    index), `(ctx, label)` the article at `pos` in it; `part`/`point`/`sub` as in `subRefs`,
    `""` = not cited. -/
structure Cite where
  site : String
  idx : Nat
  tik : String
  ctx : String
  label : String
  part : String
  point : String
  sub : String
  pos : Nat
  deriving DecidableEq, Repr

/-- One consolidated instrument (Constitution, constitutional law, code or law)
    as it stands on the `main` branch.

    * `internalRefs`: (site, ctx, label, position). Site is `"<ctx>:<article>"`
      or `"frontmatter"`; (ctx, label) is the article named by an explicit
      "šio įstatymo / šio kodekso / šios Konstitucijos N straipsnis" reference;
      position is its index in the instrument's own list of (ctx, label)
      (the list length when it does not exist, i.e. out of range).
      `ctx` is `"body"`, or `"doc2"`, … where a file holds several documents
      whose numbering restarts at 1 (an enacting law followed by its code).
    * `subRefs`: `SubRef`s (site, ctx, label, part, point, sub, position): a reference to a part
      (and optionally a point and a sub-point, `""` for none) of the article at `position`:
      "šio įstatymo 5 straipsnio 3 dalies 2 punktas", "šio straipsnio 3 dalis" and
      "šios dalies 4 punktas" (the citing article/part).
    * `amendRefs`: (site, year, stem, position). Site may also be `"trailer"`
      (the instrument's own `Pakeitimai:` history). The annotation
      `[Nr. XIV-1001](../../pakeitimai/2022/XIV-1001.md)` becomes
      year `2022`, stem `"XIV-1001"`; position is its index in the list of
      amendment records of that year (`LtLaw.Index`).

    Keeping the position beside the target lets the kernel check each reference
    with one list lookup and one string comparison. -/
structure Instr where
  ik : String
  kind : String
  title : String
  sections : List Section
  internalRefs : List (String × String × String × Nat)
  subRefs : List SubRef
  extRefs : List Cite
  amendRefs : List (String × Nat × String × Nat)
  deriving DecidableEq, Repr

/-- The identities (ctx, label) of the articles of an instrument. A label alone
    is not an identity: numbering restarts where a file holds several documents. -/
def labels (i : Instr) : List (String × String) :=
  i.sections.map fun s => (s.ctx, s.label)

/-- Internal references that name no article of the instrument: the position
    carried by the reference must hold exactly the label it names.
    An empty list is a pass. Proved per instrument in the shards. -/
def internalFaults (i : Instr) : List (String × String × String) :=
  let ls := labels i
  i.internalRefs.filterMap fun r =>
    if ls[r.2.2.2]? == some (r.2.1, r.2.2.1) then none else some (r.1, r.2.1, r.2.2.1)

/-- Does the section have a part labelled `part` and, when `point ≠ ""`, that point in it
    (and, when `sub ≠ ""`, that sub-point in the point)?
    (`any`, not `find?`: the source flattens `1¹` and the eleventh part to the same label `11`.) -/
def hasSub (s : Section) (part point sub : String) : Bool :=
  s.parts.any fun p => p.1 == part &&
    (point == "" || p.2.any fun q => q.1 == point && (sub == "" || q.2.any fun x => x == sub))

/-- Part/point references whose article is missing, or lacks the cited part or
    point. Proved per instrument in the shards. -/
def subFaults (i : Instr) : List SubRef :=
  i.subRefs.filter fun r =>
    match i.sections[r.pos]? with
    | none => true
    | some s => !(s.ctx == r.ctx && s.label == r.label && hasSub s r.part r.point r.sub)

/-- Does the citation resolve in the registry: the cited instrument, the article at `pos`,
    and the cited part / point / sub-point? -/
def Cite.ok (reg : List Instr) (c : Cite) : Bool :=
  match reg[c.idx]? with
  | none => false
  | some t =>
    t.ik == c.tik &&
      (match t.sections[c.pos]? with
       | none => false
       | some s => s.ctx == c.ctx && s.label == c.label && (c.part == "" || hasSub s c.part c.point c.sub))

/-- Citations of other instruments that do not resolve. Proved per instrument in `LtLaw/Cross/*`,
    where the whole registry is in scope. -/
def extFaults (reg : List Instr) (i : Instr) : List Cite :=
  i.extRefs.filter fun c => !c.ok reg

/-- Amendment annotations whose record is not among the files of
    `pakeitimai/<year>/`: the position must hold exactly the stem it names. -/
def amendFaults (i : Instr) : List (String × Nat × String) :=
  i.amendRefs.filterMap fun r =>
    if (amendList r.2.1)[r.2.2.2]? == some r.2.2.1 then none else some (r.1, r.2.1, r.2.2.1)

end LtLaw
