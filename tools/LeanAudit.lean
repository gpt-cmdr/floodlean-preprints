/-
Reads compiled submission modules and prints, as JSON, each theorem's statement and the axioms it uses.

Run by tools/lean_check.py in a separate process after compilation. It loads the .olean files with
`importModules` and does not run any initializer from the submission, so the submitted file cannot
change what is reported here.
-/
import Lean

open Lean

/-- `A.B.C` to a `Name`, without requiring each part to be a plain identifier. -/
def moduleName (s : String) : Name :=
  (s.splitOn ".").foldl (fun n p => Name.str n p) Name.anonymous

def kindOf : ConstantInfo → Option String
  | .thmInfo _ => some "theorem"
  | .axiomInfo _ => some "axiom"
  | _ => none

def main (args : List String) : IO Unit := do
  searchPathRef.set (← addSearchPathFromEnv (← getBuiltinSearchPath (← findSysroot)))
  let mods := (args.map moduleName).toArray
  let env ← importModules (mods.map fun m => { module := m }) {}
  let ctx : Core.Context :=
    { fileName := "<audit>", fileMap := default, maxHeartbeats := 0, options := ({} : Options).setBool `pp.funBinderTypes true }
  let act : CoreM (Array Json) := do
    let mut out := #[]
    for m in mods do
      let some idx := env.getModuleIdx? m | throwError "module {m} was not loaded"
      for name in env.header.moduleData[idx.toNat]!.constNames do
        let some info := env.find? name | continue
        let some kind := kindOf info | continue
        if name.isInternalDetail then continue
        let axioms ← collectAxioms name
        let signature ← Meta.MetaM.run' (PrettyPrinter.ppSignature name)
        let statement := signature.fmt.pretty 100
        out := out.push <| Json.mkObj [
          ("module", toJson (toString m)), ("name", toJson (toString name)), ("kind", toJson kind),
          ("statement", toJson statement), ("axioms", toJson (axioms.map toString))]
    return out
  let (items, _) ← act.toIO ctx { env }
  IO.println (Json.mkObj [("schema", "floodlean-lean-audit/1"), ("items", toJson items)]).compress
