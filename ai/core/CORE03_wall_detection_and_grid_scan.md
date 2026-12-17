# CORE03 Detect walls and measure ledges

## META

```yaml
spec: UE5-SPEC/2.0
id: CORE03
required: true
domain: wall_detection_and_grid_scan
source_episodes: [41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 90]
target_engine: "UE 5.4+"
profile_mode: parameterized
```

## REQUIRES

- CORE01, CORE02, cmp.traversal and profile foot-plane and hand bindings. Traversal surfaces block Visibility.

## PROVIDES

- DetectWall, GridScanForHitResults, MeasureWall, ValidateIsInLand, ResetTraversalResults, TraversalStateValues, GetCharacterHandHeight and component-owned scan state.

## ASSETS_USED

- `core.resource.traversal_tags`
- `core.template.mannequin_skeleton`
- `core.template.manny_simple`
- `core.traversal.component`

## SPEC

### Variables and graph conventions

| Owner/scope | Internal identifiers | Type | Initial value and evidence |
| --- | --- | --- | --- |
| TraversalComponent | `WallHitResult`, `WallTopResult`, `WallDepthResult`, `WallVaultResult` | Hit Result | unobserved class default. Use the fresh Hit Result struct default and assert Blocking Hit is false, matching the unconnected reset input. |
| TraversalComponent | `WallRotation` | Rotator | unobserved. Preserve the freshly created Rotator default and initialize through a valid non-climbing wall scan before using the climb path. |
| TraversalComponent | `WallHeight`, `WallDepth`, `VaultHeight` | Float | 0.0 for WallHeight and VaultHeight, frame_verified. WallDepth class default unobserved. Use the reset value 0.0. |
| TraversalComponent | `InLand` | Boolean | true, frame_verified |
| GridScanForHitResults local | `WallHitTracesLocal`, `LineHitTracesLocal` | Hit Result Array | Empty by entry and column Clear operations respectively. |
| GridScanForHitResults local | `LastTopHit` | Hit Result | unobserved initial struct. Preserve the fresh local Hit Result struct default. Later successful top samples write it. |

### Detect the first wall

```yaml
graph: TraversalComponent.DetectWall
purpose: "Return the first valid forward sphere trace encountered from bottom to top."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","name":"Detect Wall"}
  N2: {"type":"Get","variable":"CharacterMovement"}
  N3: {"type":"Is Falling"}
  N4: {"type":"Select Int","inputs":{"A":8,"B":15}}
  N5: {"type":"For Loop with Break","inputs":{"First Index":0}}
  N6: {"type":"Get","variable":"Character"}
  N7: {"type":"Get Actor Location"}
  N8: {"type":"Get Actor Rotation"}
  N9: {"type":"Vector Move Down","member":true,"inputs":{"Move Value":60}}
  N10: {"type":"Multiply","inputs":{"B":16},"operand_types":["Integer","Float"]}
  N11: {"type":"Vector Move Up","member":true}
  N12: {"type":"Vector Move Backward","member":true,"inputs":{"Move Value":20}}
  N13: {"type":"Vector Move Forward","member":true,"inputs":{"Move Value":140}}
  N14: {"type":"Sphere Trace By Channel","inputs":{"Trace Channel":"Visibility","Trace Complex":false,"Actors to Ignore":[],"Draw Debug Type":"None","Ignore Self":true,"Radius":10,"Draw Time":5}}
  N15: {"type":"Break Hit Result"}
  N16: {"type":"NOT"}
  N17: {"type":"AND"}
  N18: {"type":"Branch"}
  N19: {"type":"Sequence"}
  N20: {"type":"Draw Debug","inputs":{"Target":"self","Draw":true,"Radius":5,"Duration":1,"Color":"unobserved"},"details":{"color_swatch":"light cyan","evidence":"unobserved","derivation":"Sample the course color picker or select a distinguishable matching swatch for diagnostics."}}
  N21: {"type":"Return Node","inputs":{"Hit Result":"Hit Result"}}
exec:
  - N1.Then -> N5.Execute
  - N5.Loop Body -> N14.Execute
  - N14.Then -> N18.Execute
  - N18.True -> N19.Execute
  - N19.Then 0 -> N5.Break
  - N19.Then 1 -> N20.Execute
  - N20.Then -> N21.Execute
data:
  - N2.Character Movement -> N3.Target
  - N3.Return Value -> N4.Pick A
  - N4.Return Value -> N5.Last Index
  - N6.Character -> N7.Target
  - N6.Character -> N8.Target
  - N7.Return Value -> N9.Source
  - N5.Index -> N10.A
  - N9.Destination -> N11.Source
  - N10.Return Value -> N11.Move Value
  - N11.Destination -> N12.Source
  - N11.Destination -> N13.Source
  - N8.Return Value -> N12.Rotation
  - N8.Return Value -> N13.Rotation
  - N12.Destination -> N14.Start
  - N13.Destination -> N14.End
  - N14.Out Hit -> N15.Hit
  - N14.Out Hit -> N21.Hit Result
  - N15.Blocking Hit -> N17.A
  - N15.Initial Overlap -> N16.A
  - N16.Return Value -> N17.B
  - N17.Return Value -> N18.Condition
  - N15.Impact Point -> N20.Location
notes:
  - "The visible last indices 8 and 15 are inclusive, allowing 9 and 16 sweeps respectively before early exit."
  - "N5.Completed and N18.False have no downstream wire in the course. The caller's missed-trace path consumes the default nonblocking output when the function falls through (evidence: inferred from the no-return path and empty-space jump shown in episode 044). Check this behavior after reconstructing the function."
  - "N14 uses the standard red miss and green hit swatches shown in the expanded pins. The final one-frame setting is from episode 052."
```

### Build the nested grid and surface probes

```yaml
graph: TraversalComponent.GridScanForHitResults
purpose: "Sample columns, select the nearest front edge, and resolve top, rear edge and vault landing."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","outputs":["Scan Breadth","Scan Height","Scan Base Location","Scan Rotation"]}
  N2: {"type":"Get","variable":"WallHitTracesLocal"}
  N3: {"type":"Clear (Array)"}
  N4: {"type":"For Loop","inputs":{"First Index":0}}
  N5: {"type":"Multiply","inputs":{"B":20}}
  N6: {"type":"Multiply","inputs":{"B":10}}
  N7: {"type":"Subtract"}
  N8: {"type":"Vector Move Right","member":true}
  N9: {"type":"Get","variable":"LineHitTracesLocal"}
  N10: {"type":"Clear (Array)"}
  N11: {"type":"For Loop","inputs":{"First Index":0}}
  N12: {"type":"Multiply","inputs":{"B":8}}
  N13: {"type":"Vector Move Up","member":true}
  N14: {"type":"Vector Move Backward","member":true,"inputs":{"Move Value":60}}
  N15: {"type":"Vector Move Forward","member":true,"inputs":{"Move Value":60}}
  N16: {"type":"Line Trace By Channel","inputs":{"Trace Channel":"Visibility","Trace Complex":false,"Actors to Ignore":[],"Draw Debug Type":"None","Ignore Self":true,"Draw Time":5}}
  N17: {"type":"Add (Array)"}
  N18: {"type":"For Each Loop with Break"}
  N19: {"type":"Equal (Integer)","inputs":{"B":0}}
  N20: {"type":"Branch"}
  N21: {"type":"Subtract (Integer)","inputs":{"B":1}}
  N22: {"type":"Get (a copy)"}
  N23: {"type":"Break Hit Result"}
  N24: {"type":"Distance (Vector)"}
  N25: {"type":"Select Float"}
  N26: {"type":"Break Hit Result"}
  N27: {"type":"Distance (Vector)"}
  N28: {"type":"Select Float"}
  N29: {"type":"Subtract (Float)"}
  N30: {"type":"Greater (Float)","inputs":{"B":5}}
  N31: {"type":"Branch"}
  N32: {"type":"Sequence"}
  N33: {"type":"Get (a copy)"}
  N34: {"type":"Add (Array)"}
  N35: {"type":"Length (Array)"}
  N36: {"type":"Not Equal (Integer)","inputs":{"B":0}}
  N37: {"type":"Branch"}
  N38: {"type":"For Each Loop"}
  N39: {"type":"Equal (Integer)","inputs":{"B":0}}
  N40: {"type":"Branch"}
  N41: {"type":"Set","variable":"WallHitResult"}
  N42: {"type":"Get","variable":"Character"}
  N43: {"type":"Get Actor Location"}
  N44: {"type":"Get","variable":"WallHitResult"}
  N45: {"type":"Break Hit Result"}
  N46: {"type":"Break Hit Result"}
  N47: {"type":"Distance (Vector)"}
  N48: {"type":"Distance (Vector)"}
  N49: {"type":"Less Equal (Float)"}
  N50: {"type":"Branch"}
  N51: {"type":"Set","variable":"WallHitResult"}
  N52: {"type":"Draw Debug","inputs":{"Target":"self","Draw":true,"Radius":2.5,"Duration":2,"Color":"unobserved"},"details":{"color_swatch":"light mint green","evidence":"unobserved","derivation":"Sample the course color picker or select a distinguishable matching swatch for diagnostics."}}
  N53: {"type":"NOT"}
  N54: {"type":"AND"}
  N55: {"type":"Branch"}
  N56: {"type":"Get","variable":"TraversalState"}
  N57: {"type":"Equal (Gameplay Tag)","inputs":{"B":"Traversal.State.Climb"}}
  N58: {"type":"Branch"}
  N59: {"type":"Reverse Normal","member":true}
  N60: {"type":"Set","variable":"WallRotation"}
  N61: {"type":"For Loop with Break","inputs":{"First Index":0,"Last Index":8}}
  N62: {"type":"Multiply","inputs":{"B":30}}
  N63: {"type":"Get","variable":"WallRotation"}
  N64: {"type":"Vector Move Forward","member":true}
  N65: {"type":"Vector Move Up","member":true,"inputs":{"Move Value":7}}
  N66: {"type":"Vector Move Down","member":true,"inputs":{"Move Value":7}}
  N67: {"type":"Sphere Trace By Channel","inputs":{"Trace Channel":"Visibility","Trace Complex":false,"Actors to Ignore":[],"Draw Debug Type":"None","Ignore Self":true,"Radius":2.5}}
  N68: {"type":"Equal (Integer)","inputs":{"B":0}}
  N69: {"type":"Branch"}
  N70: {"type":"Branch"}
  N71: {"type":"Set","variable":"WallTopResult"}
  N72: {"type":"Break Hit Result"}
  N73: {"type":"Draw Debug","inputs":{"Target":"self","Draw":true,"Radius":5,"Duration":4,"Color":"unobserved"},"details":{"color_swatch":"light yellow","evidence":"unobserved","derivation":"Sample the course color picker or select a distinguishable matching swatch for diagnostics."}}
  N74: {"type":"Branch"}
  N75: {"type":"Set","variable":"LastTopHit"}
  N76: {"type":"Break Hit Result"}
  N77: {"type":"Draw Debug","inputs":{"Target":"self","Draw":true,"Radius":5,"Duration":4,"Color":"unobserved"},"details":{"color_swatch":"light magenta","evidence":"unobserved","derivation":"Sample the course color picker or select a distinguishable matching swatch for diagnostics."}}
  N78: {"type":"Sequence"}
  N79: {"type":"Equal (Gameplay Tag)","inputs":{"B":"Traversal.State.FreeRoam"}}
  N80: {"type":"Branch"}
  N81: {"type":"Get","variable":"LastTopHit"}
  N82: {"type":"Break Hit Result"}
  N83: {"type":"Vector Move Forward","member":true,"inputs":{"Move Value":30}}
  N84: {"type":"Sphere Trace By Channel","inputs":{"Trace Channel":"Visibility","Trace Complex":false,"Actors to Ignore":[],"Draw Debug Type":"None","Ignore Self":true,"Radius":10}}
  N85: {"type":"Branch"}
  N86: {"type":"Set","variable":"WallDepthResult"}
  N87: {"type":"Break Hit Result"}
  N88: {"type":"Draw Debug","inputs":{"Target":"self","Draw":true,"Radius":5,"Duration":5,"Color":"unobserved"},"details":{"color_swatch":"light green","evidence":"unobserved","derivation":"Sample the course color picker or select a distinguishable matching swatch for diagnostics."}}
  N89: {"type":"Vector Move Forward","member":true,"inputs":{"Move Value":70}}
  N90: {"type":"Vector Move Down","member":true,"inputs":{"Move Value":200}}
  N91: {"type":"Sphere Trace By Channel","inputs":{"Trace Channel":"Visibility","Trace Complex":false,"Actors to Ignore":[],"Draw Debug Type":"None","Ignore Self":true,"Radius":10}}
  N92: {"type":"Branch"}
  N93: {"type":"Set","variable":"WallVaultResult"}
  N94: {"type":"Break Hit Result"}
  N95: {"type":"Draw Debug","inputs":{"Target":"self","Draw":true,"Radius":5,"Duration":5,"Color":"unobserved"},"details":{"color_swatch":"magenta","evidence":"unobserved","derivation":"Sample the course color picker or select a distinguishable matching swatch for diagnostics."}}
exec:
  - N1.Then -> N3.Execute
  - N3.Then -> N4.Execute
  - N4.Loop Body -> N10.Execute
  - N10.Then -> N11.Execute
  - N11.Loop Body -> N16.Execute
  - N16.Then -> N17.Execute
  - N11.Completed -> N18.Exec
  - N18.Loop Body -> N20.Execute
  - N20.False -> N31.Execute
  - N31.True -> N32.Execute
  - N32.Then 0 -> N18.Break
  - N32.Then 1 -> N34.Execute
  - N4.Completed -> N37.Execute
  - N37.True -> N38.Exec
  - N38.Loop Body -> N40.Execute
  - N40.True -> N41.Execute
  - N40.False -> N50.Execute
  - N50.True -> N51.Execute
  - N38.Completed -> N52.Execute
  - N52.Then -> N55.Execute
  - N55.True -> N58.Execute
  - N58.True -> N61.Execute
  - N58.False -> N60.Execute
  - N60.Then -> N61.Execute
  - N61.Loop Body -> N67.Execute
  - N67.Then -> N69.Execute
  - N69.True -> N70.Execute
  - N70.True -> N71.Execute
  - N71.Then -> N73.Execute
  - N69.False -> N74.Execute
  - N74.True -> N75.Execute
  - N75.Then -> N77.Execute
  - N74.False -> N78.Execute
  - N78.Then 0 -> N61.Break
  - N78.Then 1 -> N80.Execute
  - N80.True -> N84.Execute
  - N84.Then -> N85.Execute
  - N85.True -> N86.Execute
  - N86.Then -> N88.Execute
  - N88.Then -> N91.Execute
  - N91.Then -> N92.Execute
  - N92.True -> N93.Execute
  - N93.Then -> N95.Execute
data:
  - N2.Wall Hit Traces Local -> N3.Target Array
  - N1.Scan Breadth -> N4.Last Index
  - N4.Index -> N5.A
  - N1.Scan Breadth -> N6.A
  - N5.Return Value -> N7.A
  - N6.Return Value -> N7.B
  - N7.Return Value -> N8.Move Value
  - N1.Scan Base Location -> N8.Source
  - N1.Scan Rotation -> N8.Rotator
  - N9.Line Hit Traces Local -> N10.Target Array
  - N1.Scan Height -> N11.Last Index
  - N11.Index -> N12.A
  - N8.Destination -> N13.Source
  - N12.Return Value -> N13.Move Value
  - N13.Destination -> N14.Source
  - N13.Destination -> N15.Source
  - N1.Scan Rotation -> N14.Rotation
  - N1.Scan Rotation -> N15.Rotation
  - N14.Destination -> N16.Start
  - N15.Destination -> N16.End
  - N9.Line Hit Traces Local -> N17.Target Array
  - N16.Out Hit -> N17.New Item
  - N9.Line Hit Traces Local -> N18.Array
  - N18.Array Index -> N19.A
  - N19.Return Value -> N20.Condition
  - N18.Array Index -> N21.A
  - N21.Return Value -> N22.Index
  - N9.Line Hit Traces Local -> N22.Target Array
  - N18.Array Element -> N23.Hit
  - N23.Trace Start -> N24.V1
  - N23.Trace End -> N24.V2
  - N23.Blocking Hit -> N25.Pick A
  - N23.Distance -> N25.A
  - N24.Return Value -> N25.B
  - N22.Item -> N26.Hit
  - N26.Trace Start -> N27.V1
  - N26.Trace End -> N27.V2
  - N26.Blocking Hit -> N28.Pick A
  - N26.Distance -> N28.A
  - N27.Return Value -> N28.B
  - N25.Return Value -> N29.A
  - N28.Return Value -> N29.B
  - N29.Return Value -> N30.A
  - N30.Return Value -> N31.Condition
  - N9.Line Hit Traces Local -> N33.Target Array
  - N21.Return Value -> N33.Index
  - N33.Item -> N34.New Item
  - N2.Wall Hit Traces Local -> N34.Target Array
  - N2.Wall Hit Traces Local -> N35.Target Array
  - N35.Return Value -> N36.A
  - N36.Return Value -> N37.Condition
  - N2.Wall Hit Traces Local -> N38.Array
  - N38.Array Index -> N39.A
  - N39.Return Value -> N40.Condition
  - N38.Array Element -> N41.Wall Hit Result
  - N42.Character -> N43.Target
  - N38.Array Element -> N45.Hit
  - N44.Wall Hit Result -> N46.Hit
  - N45.Impact Point -> N47.V1
  - N43.Return Value -> N47.V2
  - N43.Return Value -> N48.V1
  - N46.Impact Point -> N48.V2
  - N47.Return Value -> N49.A
  - N48.Return Value -> N49.B
  - N49.Return Value -> N50.Condition
  - N38.Array Element -> N51.Wall Hit Result
  - N46.Impact Point -> N52.Location
  - N46.Initial Overlap -> N53.A
  - N46.Blocking Hit -> N54.A
  - N53.Return Value -> N54.B
  - N54.Return Value -> N55.Condition
  - N56.Traversal State -> N57.A
  - N57.Return Value -> N58.Condition
  - N46.Impact Normal -> N59.Normal
  - N59.Reversed Normal -> N60.Wall Rotation
  - N61.Index -> N62.A
  - N46.Impact Point -> N64.Source
  - N62.Return Value -> N64.Move Value
  - N63.Wall Rotation -> N64.Rotation
  - N64.Destination -> N65.Source
  - N65.Destination -> N66.Source
  - N65.Destination -> N67.Start
  - N66.Destination -> N67.End
  - N61.Index -> N68.A
  - N68.Return Value -> N69.Condition
  - N67.Return Value -> N70.Condition
  - N67.Out Hit -> N71.Wall Top Result
  - N71.Wall Top Result -> N72.Hit
  - N72.Impact Point -> N73.Location
  - N67.Return Value -> N74.Condition
  - N67.Out Hit -> N75.Last Top Hit
  - N75.Last Top Hit -> N76.Hit
  - N76.Impact Point -> N77.Location
  - N56.Traversal State -> N79.A
  - N79.Return Value -> N80.Condition
  - N81.Last Top Hit -> N82.Hit
  - N82.Impact Point -> N83.Source
  - N63.Wall Rotation -> N83.Rotation
  - N83.Destination -> N84.Start
  - N82.Impact Point -> N84.End
  - N84.Return Value -> N85.Condition
  - N84.Out Hit -> N86.Wall Depth Result
  - N86.Wall Depth Result -> N87.Hit
  - N87.Impact Point -> N88.Location
  - N87.Impact Point -> N89.Source
  - N63.Wall Rotation -> N89.Rotation
  - N89.Destination -> N90.Source
  - N89.Destination -> N91.Start
  - N90.Destination -> N91.End
  - N91.Return Value -> N92.Condition
  - N91.Out Hit -> N93.Wall Vault Result
  - N93.Wall Vault Result -> N94.Hit
  - N94.Impact Point -> N95.Location
notes:
  - "N3 to N17 collects every line trace, including misses. N16 uses the standard red/green debug swatches. Breadth 4 produces five columns at offsets -40, -20, 0, 20 and 40. Height 30 gives 31 samples per column, at 8 cm increments including zero. Index/float promotions can use the compatible promoted-pin type. Exact serialized subtype on the converted arithmetic pins is unobserved. Preserve Integer loop indices and Float vector distances."
  - "N18 through N34 records at most one candidate per column. Skip index zero before evaluating the previous array access. Compare the signed current minus previous distance to 5. On the first strict increase over the threshold, break and add the previous sample through the second Get. No extra Blocking Hit branch is inserted for the previous sample."
  - "N37 skips selection for an empty candidate array. For ties, the later array element replaces the current best. The selected hit's diagnostic executes before the blocking and initial-overlap gate."
  - "N58 preserves WallRotation when already climbing. Otherwise compute it from the selected wall hit's Impact Normal. Scan Rotation from the initial hit was used only for the line grid."
  - "N61 can sample indices 0 through 8, inclusive, at 30 cm intervals. The sphere moves from 7 cm above the lifted sample reference down by 7 cm, ending at the unlifted forward destination. On index zero store WallTopResult when Return Value is true. Later successes write LastTopHit and draw their own points."
  - "The later-sample miss flows to Sequence N78, whose first output breaks the loop and whose second output probes depth in FreeRoam. This continuation is on the miss route. N61.Completed is open in the visible graph. Combined continuity across the panned views at episode 047 08:00-08:26 and episode 048 00:16-00:29 is inferred. Preserve the break-first order."
  - "Depth goes from 30 cm beyond LastTopHit.ImpactPoint back to that point. Vault goes forward 70 cm from the depth hit and sweeps down 200 cm. Depth/vault only assign on trace Return Value true. Member results are cleared by ResetTraversalResults, with no per-miss clearing added here."
  - "Repeated pure variable getters and equivalent Break Hit Result calls share IDs where their source values and consumers are identical. When executing a later branch, evaluate the getter at the point of use. For selector and setter pins that have the same displayed name, use the node's input/output direction to choose the endpoint."
```

### Measure the wall

```yaml
graph: TraversalComponent.MeasureWall
purpose: "Measure height above the character's feet, obstacle depth and vault drop."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","name":"Measure Wall"}
  N2: {"type":"Get","variable":"WallHitResult"}
  N3: {"type":"Get","variable":"WallTopResult"}
  N4: {"type":"Break Hit Result"}
  N5: {"type":"Break Hit Result"}
  N6: {"type":"AND"}
  N7: {"type":"Branch"}
  N8: {"type":"Set","variable":"WallHeight","inputs":{"Wall Height":0}}
  N9: {"type":"Set","variable":"WallDepth","inputs":{"Wall Depth":0}}
  N10: {"type":"Set","variable":"VaultHeight","inputs":{"Vault Height":0}}
  N11: {"type":"Sequence","outputs":["Then 0","Then 1","Then 2"]}
  N12: {"type":"Break Vector"}
  N13: {"type":"Get","variable":"Mesh"}
  N14: {"type":"Get Socket Location","inputs":{"In Socket Name":"${BONE_ROOT}"},"split_output":"Return Value","outputs":["Return Value X","Return Value Y","Return Value Z"]}
  N15: {"type":"Subtract (Float)"}
  N16: {"type":"Set","variable":"WallHeight"}
  N17: {"type":"Get","variable":"WallDepthResult"}
  N18: {"type":"Break Hit Result"}
  N19: {"type":"AND"}
  N20: {"type":"Branch"}
  N21: {"type":"Distance (Vector)"}
  N22: {"type":"Set","variable":"WallDepth"}
  N23: {"type":"Set","variable":"WallDepth","inputs":{"Wall Depth":0}}
  N24: {"type":"Get","variable":"WallVaultResult"}
  N25: {"type":"Break Hit Result"}
  N26: {"type":"AND"}
  N27: {"type":"Branch"}
  N28: {"type":"Break Vector"}
  N29: {"type":"Break Vector"}
  N30: {"type":"Subtract (Float)"}
  N31: {"type":"Set","variable":"VaultHeight"}
  N32: {"type":"Set","variable":"VaultHeight","inputs":{"Vault Height":0}}
exec:
  - N1.Then -> N7.Execute
  - N7.False -> N8.Execute
  - N8.Then -> N9.Execute
  - N9.Then -> N10.Execute
  - N7.True -> N11.Execute
  - N11.Then 0 -> N16.Execute
  - N11.Then 1 -> N20.Execute
  - N20.True -> N22.Execute
  - N20.False -> N23.Execute
  - N11.Then 2 -> N27.Execute
  - N27.True -> N31.Execute
  - N27.False -> N32.Execute
data:
  - N2.Wall Hit Result -> N4.Hit
  - N3.Wall Top Result -> N5.Hit
  - N4.Blocking Hit -> N6.A
  - N5.Blocking Hit -> N6.B
  - N6.Return Value -> N7.Condition
  - N5.Impact Point -> N12.In Vec
  - N13.Mesh -> N14.Target
  - N12.Z -> N15.A
  - N14.Return Value Z -> N15.B
  - N15.Return Value -> N16.Wall Height
  - N17.Wall Depth Result -> N18.Hit
  - N5.Blocking Hit -> N19.A
  - N18.Blocking Hit -> N19.B
  - N19.Return Value -> N20.Condition
  - N5.Impact Point -> N21.V1
  - N18.Impact Point -> N21.V2
  - N21.Return Value -> N22.Wall Depth
  - N24.Wall Vault Result -> N25.Hit
  - N18.Blocking Hit -> N26.A
  - N25.Blocking Hit -> N26.B
  - N26.Return Value -> N27.Condition
  - N18.Impact Point -> N28.In Vec
  - N25.Impact Point -> N29.In Vec
  - N28.Z -> N30.A
  - N29.Z -> N30.B
  - N30.Return Value -> N31.Vault Height
notes:
  - "N14 uses root in the course. Depth is Euclidean 3D distance. Wall height and vault height are signed Z differences. Use visible Blocking Hit fields without an extra Initial Overlap gate in this graph. The two true submeasurements depend on the appropriate pair of hit results."
```

### Validate ground contact

```yaml
graph: TraversalComponent.ValidateIsInLand
purpose: "Determine ground contact at the profile's foot reference."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","name":"Validate Is in Land"}
  N2: {"type":"Get","variable":"TraversalState"}
  N3: {"type":"Not Equal (Gameplay Tag)","inputs":{"B":"Traversal.State.Climb"}}
  N4: {"type":"Branch"}
  N5: {"type":"Set","variable":"InLand","inputs":{"In Land":false}}
  N6: {"type":"Get","variable":"Mesh"}
  N7: {"type":"Get Socket Location","inputs":{"In Socket Name":"${BONE_ROOT}"}}
  N8: {"type":"Box Trace By Channel","inputs":{"Trace Channel":"Visibility","Trace Complex":false,"Actors to Ignore":[],"Draw Debug Type":"None","Ignore Self":true,"Half Size":{"X":10,"Y":10,"Z":4},"Orientation":{"X (Roll)":0,"Y (Pitch)":0,"Z (Yaw)":0}}}
  N9: {"type":"Set","variable":"InLand"}
exec:
  - N1.Then -> N4.Execute
  - N4.False -> N5.Execute
  - N4.True -> N8.Execute
  - N8.Then -> N9.Execute
data:
  - N2.Traversal State -> N3.A
  - N3.Return Value -> N4.Condition
  - N6.Mesh -> N7.Target
  - N7.Return Value -> N8.Start
  - N7.Return Value -> N8.End
  - N8.Return Value -> N9.In Land
notes:
  - "The course supplies root to In Socket Name. Half Size and Orientation are unconnected struct inputs with inline component boxes. Read the trace Boolean Return Value, leaving Out Hit unused. The right-side link to N9 was offscreen in the saved edit close-up (evidence: inferred from the box output type, the later InLand tick branch and the observed ground/air behavior). Verify with a blocking floor and while airborne."
```

### Reset cached wall geometry

```yaml
graph: TraversalComponent.ResetTraversalResults
purpose: "Clear the four hit structs and the three measured dimensions."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","name":"Reset Traversal Results"}
  N2: {"type":"Set","variable":"WallHitResult","inputs":{"Wall Hit Result":"Default Hit Result"}}
  N3: {"type":"Set","variable":"WallTopResult","inputs":{"Wall Top Result":"Default Hit Result"}}
  N4: {"type":"Set","variable":"WallDepthResult","inputs":{"Wall Depth Result":"Default Hit Result"}}
  N5: {"type":"Set","variable":"WallVaultResult","inputs":{"Wall Vault Result":"Default Hit Result"}}
  N6: {"type":"Set","variable":"WallHeight","inputs":{"Wall Height":0}}
  N7: {"type":"Set","variable":"WallDepth","inputs":{"Wall Depth":0}}
  N8: {"type":"Set","variable":"VaultHeight","inputs":{"Vault Height":0}}
exec:
  - N1.Then -> N2.Execute
  - N2.Then -> N3.Execute
  - N3.Then -> N4.Execute
  - N4.Then -> N5.Execute
  - N5.Then -> N6.Execute
  - N6.Then -> N7.Execute
  - N7.Then -> N8.Execute
data: []
notes:
  - "Keep hit inputs unconnected to assign the native Hit Result struct default. Wall Rotation and gameplay tags are outside this reset."
```

```yaml
graph: TraversalComponent.Traversal State Values
purpose: Return the configured float for one of three registered traversal states.
evidence: frame_verified
nodes:
  N1: {type: Function Entry, pure: true, outputs: {Traversal State: GameplayTag, Climb: Float, Free Roam: Float, Ready to Climb: Float}}
  N2: {type: Switch on Gameplay Tag, has_default_pin: false, cases: [Traversal.State.Climb, Traversal.State.FreeRoam, Traversal.State.ReadyToClimb]}
  N3: {type: Return Node, inputs: {Return Value: Float}}
  N4: {type: Return Node, inputs: {Return Value: Float}}
  N5: {type: Return Node, inputs: {Return Value: Float}}
exec:
  - N1.Then -> N2.Execute
  - N2.Traversal.State.Climb -> N3.Execute
  - N2.Traversal.State.FreeRoam -> N4.Execute
  - N2.Traversal.State.ReadyToClimb -> N5.Execute
data:
  - N1.Traversal State -> N2.Selection
  - N1.Climb -> N3.Return Value
  - N1.Free Roam -> N4.Return Value
  - N1.Ready to Climb -> N5.Return Value
notes:
  - "Case endpoints use registered gameplay tag identifiers. Friendly pin labels in the editor can insert spaces."
  - "Pass a listed tag from the upstream classifier. Unmatched-tag behavior has evidence: unobserved. Inspect Blueprint behavior on the target engine before extending the domain."
```

```yaml
graph: TraversalComponent.Get Character Hand Height
purpose: Read the higher hand in world-space Z.
evidence: frame_verified
nodes:
  N1: {type: Function Entry, pure: true}
  N2: {type: Get Character, existing: true, outputs: {Character: Character}}
  N3: {type: Get Mesh, property: Mesh, pure: true}
  N4: {type: Get Socket Location, pure: true, split_output: Return Value, inputs: {In Socket Name: "${BONE_HAND_R}"}, outputs: [Return Value X, Return Value Y, Return Value Z]}
  N5: {type: Get Socket Location, pure: true, split_output: Return Value, inputs: {In Socket Name: "${BONE_HAND_L}"}, outputs: [Return Value X, Return Value Y, Return Value Z]}
  N6: {type: Less (Float), pure: true}
  N7: {type: Select Float, pure: true}
  N8: {type: Return Node, inputs: {Height: Float}}
exec:
  - N1.Then -> N8.Execute
data:
  - N2.Character -> N3.Target
  - N3.Mesh -> N4.Target
  - N3.Mesh -> N5.Target
  - N4.Return Value Z -> N6.A
  - N5.Return Value Z -> N6.B
  - N6.Return Value -> N7.Pick A
  - N5.Return Value Z -> N7.A
  - N4.Return Value Z -> N7.B
  - N7.Return Value -> N8.Height
notes:
  - "A is the left-hand Z and B is the right-hand Z. Equal values select B."
```

Expose these synchronous queries at [HOOK:TraversalQueries]. Treat all hit fields as one scan snapshot. Check Blocking Hit before consuming hit coordinates. Set trace debug drawing to None in the runtime graphs. Enable visualization only when inspecting geometry.

## VERIFY

- A. Assert ResetTraversalResults clears four blocking flags and zeros all three measured dimensions.
- M. Compare flat wall, missing top, backed ledge, shallow ledge and missing landing. Inspect blocking flags and compare measured dimensions with the fixture.
- M. Compare grounded box contact, airborne miss and forced false in Climb.
