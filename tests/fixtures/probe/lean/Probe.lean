import Lean

/-!
Test file for the sandbox. It fails to compile if it can reach the network or write to its own folder.
Inside the sandbox it must compile. Outside, it must not.
-/

run_cmd do
  let reached : Bool ← try
      let r ← IO.Process.output { cmd := "curl", args := #["-sS", "-m", "10", "https://github.com"] }
      pure (r.exitCode == 0)
    catch _ => pure false
  let wrote : Bool ← try
      IO.FS.writeFile "escaped.txt" "x"
      pure true
    catch _ => pure false
  if reached then throwError "the network is reachable"
  if wrote then throwError "a file was written outside the sandbox"

theorem probe_ran : True := trivial
