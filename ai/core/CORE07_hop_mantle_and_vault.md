# CORE07 Select and trigger final traversal actions

## META

```yaml
spec: UE5-SPEC/2.0
id: CORE07
required: true
domain: hop_mantle_and_vault
source_episodes: [41, 42, 48, 52, 58, 73, 79, 81, 83, 84, 86, 88, 89, 90, 91, 96, 98, 100, 101]
target_engine: "UE 5.4+"
profile_mode: parameterized
```

## REQUIRES

- CORE01, CORE02, CORE03, CORE04, CORE05, CORE06, cmp.traversal, [HOOK:TraversalQueries], [HOOK:PlayTraversalAction] and [HOOK:ClimbMovementIK].

## PROVIDES

- TriggerTraversalAction, DecideTraversalType, DecideClimbOrHop, ValidateAirHang, ValidateClimbSurface, ValidateMantleSurface, ValidateVaultSurface, direction/hop helpers, and the final TickGraph.

## ASSETS_USED

- `core.resource.traversal_tags`
- `core.template.ia_jump`
- `core.template.imc_default`
- `core.template.mannequin_skeleton`
- `core.template.manny_simple`
- `core.template.thirdperson_character`
- `core.traversal.component`

## SPEC

### Component-owned request state

Create CurrentClimbHitResult as a Hit Result initialized with its fresh struct default. Declare PreviousClimbStyle as a Gameplay Tag local to DecideClimbOrHop. In FindHopLocation declare VerticalHopDistance and HorizontalHopDistance as Float locals initialized to 0. Use NextClimbHitResult and TraversalAction from CORE04 and IsDropping and the signed movement axes from CORE05.

```yaml
graph: BP_ThirdPersonCharacter.EventGraph
purpose: "Route IA_Jump.Started into the traversal component."
evidence: frame_verified
nodes:
  N1: {"type":"EnhancedInputAction IA_Jump","existing":true}
  N2: {"type":"Get","variable":"TraversalComponent"}
  N3: {"type":"Trigger Traversal Action","member":true,"inputs":{"Jump Action":true}}
exec:
  - N1.Started -> N3.Execute
data:
  - N2.Traversal Component -> N3.Target
notes:
  - "Remove the old direct Jump and Stop Jumping bindings. Triggered, Ongoing, Canceled and Completed are open in this block. The upstream input mapping stays responsible for routing the jump action."
  - "[HOOK:RouteTraversalAction] Consume the jump event once and route to the component."
```

```yaml
graph: TraversalComponent.TriggerTraversalAction
section: Initial wall grid scan
purpose: Set scan size by state and anchor the climb scan at hand height.
evidence: frame_verified
nodes:
  N1: {type: Detect Wall, existing: true, identity: wall-detection call feeding Break Hit Result}
  N2: {type: Break Hit Result, existing: true, outputs: [Blocking Hit, Impact Point, Impact Normal]}
  N3: {type: Branch, existing: true, identity: wall detection Blocking Hit}
  N4: {type: Reverse Normal, existing: true, pure: true}
  N5: {type: Grid Scan for Hit Results, existing: true, inputs: {Target: self}}
  N6: {type: Measure Wall, existing: true, inputs: {Target: self}}
  N7: {type: Get Traversal State, property: TraversalState, outputs: {Traversal State: GameplayTag}}
  N8: {type: Traversal State Values, pure: true, inputs: {Climb: 2.0, Free Roam: 4.0, Ready to Climb: 0.0}}
  N9: {type: Traversal State Values, pure: true, inputs: {Climb: 7.0, Free Roam: 30.0, Ready to Climb: 0.0}}
  N10: {type: Truncate, pure: true}
  N11: {type: Truncate, pure: true}
  N12: {type: Break Vector, pure: true}
  N13: {type: Get Character Hand Height, pure: true}
  N14: {type: Traversal State Values, pure: true, inputs: {Ready to Climb: 0.0}}
  N15: {type: Make Vector, pure: true}
  N16: {type: Get Traversal State, property: TraversalState, outputs: {Traversal State: GameplayTag}}
  N17: {type: Get Traversal State, property: TraversalState, outputs: {Traversal State: GameplayTag}}
  N18: {type: Function Entry, outputs: [Jump Action]}
  N19: {type: Get, variable: TraversalAction}
  N20: {type: Equal (Gameplay Tag), inputs: {B: Traversal.Action.NoAction}}
  N21: {type: Branch}
  N22: {type: Can Start Traversal, kind: host permission hook, default: true}
  N23: {type: Branch}
  N24: {type: Reset Traversal Results}
  N25: {type: Branch}
  N26: {type: Get, variable: Character}
  N27: {type: Jump}
  N28: {type: Decide Traversal Type}
  N29: {type: OR Boolean}
  N30: {type: Equal (Gameplay Tag), inputs: {B: Traversal.State.FreeRoam}}
  N31: {type: Equal (Gameplay Tag), inputs: {B: Traversal.State.Climb}}
  N32: {type: AND Boolean}
  N33: {type: AND Boolean}
exec:
  - N18.Then -> N21.Execute
  - N21.True -> N23.Execute
  - N23.True -> N24.Execute
  - N24.Then -> N1.Execute
  - N3.False -> N25.Execute
  - N25.True -> N27.Execute
  - N6.Then -> N28.Execute
  - N1.Then -> N3.Execute
  - N3.True -> N5.Execute
  - N5.Then -> N6.Execute
data:
  - N19.Traversal Action -> N20.A
  - N20.Return Value -> N21.Condition
  - N22.Return Value -> N32.A
  - N7.Traversal State -> N30.A
  - N7.Traversal State -> N31.A
  - N30.Return Value -> N29.A
  - N31.Return Value -> N29.B
  - N29.Return Value -> N32.B
  - N32.Return Value -> N23.Condition
  - N18.Jump Action -> N33.A
  - N30.Return Value -> N33.B
  - N33.Return Value -> N25.Condition
  - N26.Character -> N27.Target
  - N18.Jump Action -> N28.Jump Action
  - N1.Hit Result -> N2.Hit
  - N2.Blocking Hit -> N3.Condition
  - N2.Impact Normal -> N4.Normal
  - N4.Reversed Normal -> N5.Scan Rotation
  - N7.Traversal State -> N8.Traversal State
  - N16.Traversal State -> N9.Traversal State
  - N17.Traversal State -> N14.Traversal State
  - N8.Return Value -> N10.A
  - N9.Return Value -> N11.A
  - N10.Return Value -> N5.Scan Breadth
  - N11.Return Value -> N5.Scan Height
  - N2.Impact Point -> N12.In Vec
  - N12.X -> N15.X
  - N12.Y -> N15.Y
  - N12.Z -> N14.Free Roam
  - N13.Height -> N14.Climb
  - N14.Return Value -> N15.Z
  - N15.Return Value -> N5.Scan Base Location
notes:
  - "[HOOK:PreTraversalAttempt] Evaluate adapter permission before scanning. Implement Can Start Traversal as a pure function delegating to the host policy, returning true by default."
  - "[HOOK:TraversalQueries] A blocking detection feeds one scan and measurement pass."
  - "[ROBUSTNESS_GUARD] Clear scan outputs once before detection. Gate scanning to FreeRoam or Climb. Only explicit FreeRoam attempts fall back to Jump."
  - "Truncate the selected float counts to integers. The Climb base uses the higher hand Z. FreeRoam uses the initial impact Z."
```

```yaml
graph: "TraversalComponent.DecideTraversalType"
section: "Complete traversal action selection"
purpose: "Select Mantle or Vault, or validate the existing shared climb continuation."
evidence: frame_verified
nodes:
  N1: {"type":"Switch on Gameplay Tag","pin_tags":["Traversal.State.FreeRoam","Traversal.State.Climb"],"has_default_pin":false}
  N2: {"type":"Get","variable":"InLand","pure":true,"existing":true}
  N3: {"type":"Branch"}
  N4: {"type":"Get","variable":"WallHeight","pure":true,"existing":true}
  N5: {"type":"In Range (Float)","existing":true,"inputs":{"Min":90,"Max":160,"Inclusive Min":true,"Inclusive Max":true}}
  N6: {"type":"Branch"}
  N7: {"type":"Get","variable":"WallDepth","pure":true,"existing":true}
  N8: {"type":"In Range (Float)","existing":true,"inputs":{"Min":0,"Max":120,"Inclusive Min":true,"Inclusive Max":true}}
  N9: {"type":"Branch"}
  N10: {"type":"Get","variable":"VaultHeight","pure":true,"existing":true}
  N11: {"type":"In Range (Float)","existing":true,"inputs":{"Min":60,"Max":120,"Inclusive Min":true,"Inclusive Max":true}}
  N12: {"type":"Branch"}
  N13: {"type":"Get","variable":"CharacterMovement","pure":true,"existing":true}
  N14: {"type":"Get Velocity","pure":true,"existing":true}
  N15: {"type":"Vector Length","pure":true,"existing":true}
  N16: {"type":"Greater (Float)","inputs":{"B":20},"existing":true}
  N17: {"type":"Branch"}
  N18: {"type":"Validate Mantle Surface","pure":true,"existing":true}
  N19: {"type":"Branch"}
  N20: {"type":"Set Traversal Action","inputs":{"Target":"self","New Traversal Action":"Traversal.Action.Mantle"}}
  N21: {"type":"Set Traversal Action","inputs":{"Target":"self","New Traversal Action":"Traversal.Action.NoAction"}}
  N22: {"type":"Validate Mantle Surface","pure":true,"existing":true}
  N23: {"type":"Branch"}
  N24: {"type":"Set Traversal Action","inputs":{"Target":"self","New Traversal Action":"Traversal.Action.Mantle"}}
  N25: {"type":"Set Traversal Action","inputs":{"Target":"self","New Traversal Action":"Traversal.Action.NoAction"}}
  N26: {"type":"Validate Mantle Surface","pure":true,"existing":true}
  N27: {"type":"Branch"}
  N28: {"type":"Set Traversal Action","inputs":{"Target":"self","New Traversal Action":"Traversal.Action.Mantle"}}
  N29: {"type":"Set Traversal Action","inputs":{"Target":"self","New Traversal Action":"Traversal.Action.NoAction"}}
  N30: {"type":"Validate Vault Surface","pure":true}
  N31: {"type":"Branch"}
  N32: {"type":"Set Traversal Action","inputs":{"Target":"self","New Traversal Action":"Traversal.Action.Vault"}}
  N33: {"type":"Set Traversal Action","inputs":{"Target":"self","New Traversal Action":"Traversal.Action.NoAction"}}
  N34: {"type":"Less (Float)","inputs":{"B":250},"existing":true}
  N35: {"type":"Branch"}
  N36: {"type":"Set Traversal Action","inputs":{"Target":"self","New Traversal Action":"Traversal.Action.NoAction"}}
  N37: {"type":"Get","variable":"WallTopResult","pure":true,"existing":true}
  N38: {"type":"Break Hit Result","pure":true}
  N39: {"type":"Get","variable":"WallRotation","pure":true,"existing":true}
  N40: {"type":"Validate Climb Surface","pure":true}
  N41: {"type":"Branch"}
  N42: {"type":"Decide Climb Style","inputs":{"Target":"self"},"existing":true}
  N43: {"type":"Set Traversal Action","inputs":{"Target":"self","New Traversal Action":"Traversal.Action.NoAction"}}
  N44: {type: Function Entry, outputs: [Jump Action]}
  N45: {type: Branch}
  N46: {type: Get, variable: TraversalState}
  N47: {type: Set Traversal Action, inputs: {New Traversal Action: Traversal.Action.NoAction}}
  N48: {type: Branch}
  N49: {type: Get, variable: Character}
  N50: {type: Jump}
  N51: {type: Decide Climb or Hop}
  N52: {type: Set, variable: NextClimbHitResult}
  N53: {type: Validate Air Hang, pure: true}
  N54: {type: Branch}
  N55: {type: Get, variable: ClimbStyle}
  N56: {type: Equal (Gameplay Tag), inputs: {B: Traversal.ClimbStyle.BracedClimb}}
  N57: {type: Branch}
  N58: {type: Branch}
  N59: {type: Set Traversal Action, inputs: {New Traversal Action: Traversal.Action.BracedClimb}}
  N60: {type: Set Traversal Action, inputs: {New Traversal Action: Traversal.Action.FreeHang}}
  N61: {type: Set Traversal Action, inputs: {New Traversal Action: Traversal.Action.BracedClimb.FallingClimb}}
  N62: {type: Set Traversal Action, inputs: {New Traversal Action: Traversal.Action.FreeHang.FallingClimb}}
  N63: {type: Equal (Gameplay Tag), inputs: {B: Traversal.State.FreeRoam}}
  N64: {type: AND Boolean}
  N65: {type: Get, variable: WallDepthResult}
  N66: {type: Break Hit Result}
  N67: {type: Get, variable: WallVaultResult}
  N68: {type: Break Hit Result}
  N69: {type: AND Boolean}
  N70: {type: Branch}
exec:
  - N44.Then -> N45.Execute
  - N45.True -> N1.Execute
  - N45.False -> N47.Execute
  - N47.Then -> N48.Execute
  - N48.True -> N50.Execute
  - N1.Traversal.State.Climb -> N51.Execute
  - N42.Then -> N52.Execute
  - N52.Then -> N54.Execute
  - N54.True -> N58.Execute
  - N54.False -> N70.Execute
  - N70.True -> N57.Execute
  - N70.False -> N43.Execute
  - N57.True -> N59.Execute
  - N57.False -> N60.Execute
  - N58.True -> N61.Execute
  - N58.False -> N62.Execute
  - "N1.Traversal. State. Free Roam -> N3.Execute"
  - "N3.True -> N6.Execute"
  - "N3.False -> N41.Execute"
  - "N6.True -> N9.Execute"
  - "N6.False -> N35.Execute"
  - "N9.True -> N12.Execute"
  - "N9.False -> N19.Execute"
  - "N12.True -> N17.Execute"
  - "N12.False -> N23.Execute"
  - "N17.True -> N31.Execute"
  - "N17.False -> N27.Execute"
  - "N19.True -> N20.Execute"
  - "N19.False -> N21.Execute"
  - "N23.True -> N24.Execute"
  - "N23.False -> N25.Execute"
  - "N27.True -> N28.Execute"
  - "N27.False -> N29.Execute"
  - "N31.True -> N32.Execute"
  - "N31.False -> N33.Execute"
  - "N35.True -> N41.Execute"
  - "N35.False -> N36.Execute"
  - "N41.True -> N42.Execute"
  - "N41.False -> N43.Execute"
data:
  - N2.In Land -> N70.Condition
  - N38.Blocking Hit -> N45.Condition
  - N46.Traversal State -> N1.Selection
  - N46.Traversal State -> N63.A
  - N63.Return Value -> N64.A
  - N44.Jump Action -> N64.B
  - N64.Return Value -> N48.Condition
  - N49.Character -> N50.Target
  - N37.Wall Top Result -> N52.Next Climb Hit Result
  - N53.Return Value -> N54.Condition
  - N55.Climb Style -> N56.A
  - N56.Return Value -> N57.Condition
  - N56.Return Value -> N58.Condition
  - N65.Wall Depth Result -> N66.Hit
  - N67.Wall Vault Result -> N68.Hit
  - N66.Blocking Hit -> N69.A
  - N68.Blocking Hit -> N69.B
  - N8.Return Value -> N69.C
  - "N2.In Land -> N3.Condition"
  - "N4.Wall Height -> N5.Value"
  - "N5.Return Value -> N6.Condition"
  - "N7.Wall Depth -> N8.Value"
  - "N69.Return Value -> N9.Condition"
  - "N10.Vault Height -> N11.Value"
  - "N11.Return Value -> N12.Condition"
  - "N13.Character Movement -> N14.Target"
  - "N14.Velocity -> N15.A"
  - "N15.Return Value -> N16.A"
  - "N16.Return Value -> N17.Condition"
  - "N18.Can Mantle -> N19.Condition"
  - "N22.Can Mantle -> N23.Condition"
  - "N26.Can Mantle -> N27.Condition"
  - "N30.Can Vault -> N31.Condition"
  - "N4.Wall Height -> N34.A"
  - "N34.Return Value -> N35.Condition"
  - "N37.Wall Top Result -> N38.Hit"
  - "N38.Impact Point -> N40.Location"
  - "N39.Wall Rotation -> N40.Rotation"
  - "N40.Can Climb -> N41.Condition"
  - "N38.Impact Point -> N42.Location"
  - "N39.Wall Rotation -> N42.Rotation"
notes:
  - "101 places one hanging capsule check at the shared entrance after the airborne and grounded routes converge. Execute Decide Climb Style and snapshot the top hit only after positive clearance."
  - "[ROBUSTNESS_GUARD] Vault requires both blocking depth and landing hits as well as the scalar tests. Missing depth or landing routes to the same clearance-checked mantle fallback as an out-of-range depth."
  - "[ROBUSTNESS_GUARD] When the airborne catch predicate fails outside InLand, leave NoAction instead of playing a ground take."
```

```yaml
graph: TraversalComponent.ValidateAirHang
purpose: Select falling climb only for a blocking ledge with the airborne head sufficiently above its impact point.
evidence: frame_verified
variables:
  ClimbLocationZ: {scope: local, type: Float}
  HeadZ: {scope: local, type: Float}
nodes:
  N1: {type: Function Entry, pure: true}
  N2: {type: Get NextClimbHitResult, existing: true}
  N3: {type: Break Hit Result}
  N4: {type: Branch}
  N5: {type: Return Node, inputs: {Return Value: false}}
  N6: {type: Break Vector}
  N7: {type: Set ClimbLocationZ}
  N8: {type: Get Mesh, existing: true}
  N9: {type: Get Socket Location, pure: true, split_output: Return Value, inputs: {In Socket Name: '${BONE_HEAD}'}}
  N10: {type: Set HeadZ}
  N11: {type: Get HeadZ}
  N12: {type: Get ClimbLocationZ}
  N13: {type: Subtract}
  N14: {type: Greater, inputs: {B: 30.0}}
  N15: {type: Branch}
  N16: {type: Return Node, inputs: {Return Value: false}}
  N17: {type: Get InLand, existing: true}
  N18: {type: Branch}
  N19: {type: Return Node, inputs: {Return Value: false}}
  N20: {type: Return Node, inputs: {Return Value: true}}
exec:
  - N1.Then -> N4.Execute
  - N4.False -> N5.Execute
  - N4.True -> N7.Execute
  - N7.Then -> N10.Execute
  - N10.Then -> N15.Execute
  - N15.False -> N16.Execute
  - N15.True -> N18.Execute
  - N18.True -> N19.Execute
  - N18.False -> N20.Execute
data:
  - N2.Next Climb Hit Result -> N3.Hit
  - N3.Blocking Hit -> N4.Condition
  - N3.Impact Point -> N6.In Vec
  - N6.Z -> N7.Climb Location Z
  - N8.Mesh -> N9.Target
  - N9.Return Value Z -> N10.Head Z
  - N11.Head Z -> N13.A
  - N12.Climb Location Z -> N13.B
  - N13.Return Value -> N14.A
  - N14.Return Value -> N15.Condition
  - N17.In Land -> N18.Condition
notes:
  - "081 05:34-07:33. The threshold is strict and subtraction is head minus ledge. Pure refers to the call node. The function body has execution wires."
```

### Climb clearance

```yaml
graph: "TraversalComponent.ValidateClimbSurface"
section: "Pure function"
purpose: "Reject climb setups whose hanging capsule would overlap geometry."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","pure":true,"outputs":{"Location":"Vector","Rotation":"Rotator"}}
  N2: {"type":"Vector Move Down","inputs":{"Move Value":90},"existing":true}
  N3: {"type":"Vector Move Backward","inputs":{"Move Value":55},"existing":true}
  N4: {"type":"Capsule Trace By Channel","inputs":{"Radius":25,"Half Height":82,"Trace Channel":"Visibility","Trace Complex":false,"Actors to Ignore":[],"Draw Debug Type":"None","Ignore Self":true}}
  N5: {"type":"NOT"}
  N6: {"type":"Return Node"}
exec:
  - "N1.Then -> N4.Execute"
  - "N4.Then -> N6.Execute"
data:
  - "N1.Location -> N2.Source"
  - "N2.Destination -> N3.Source"
  - "N1.Rotation -> N3.Rotation"
  - "N3.Destination -> N4.Start"
  - "N3.Destination -> N4.End"
  - "N4.Return Value -> N5.A"
  - "N5.Return Value -> N6.Can Climb"
notes:
  - "101 01:26-02:10. Can Climb is Boolean. Use 90 down in world Z, then 55 backward relative to Rotation. The separate capsule constants are course values. Calibrate the hanging center and profile capsule shape when using another skeleton."
```

### Vault clearance

```yaml
graph: "TraversalComponent.ValidateVaultSurface"
section: "Pure function"
purpose: "Test a reduced-height capsule at the wall top and return whether it is clear."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","pure":true}
  N2: {"type":"Get","variable":"WallTopResult","pure":true,"existing":true}
  N3: {"type":"Break Hit Result","pure":true}
  N4: {"type":"Get","variable":"CapsuleComponent","pure":true,"existing":true}
  N5: {"type":"Get Capsule Half Height","pure":true}
  N6: {"type":"Divide","inputs":{"B":2}}
  N7: {"type":"Add","inputs":{"B":20}}
  N8: {"type":"Vector Move Up","pure":true,"existing":true}
  N9: {"type":"Capsule Trace By Channel","inputs":{"Radius":25,"Trace Channel":"Visibility","Trace Complex":false,"Actors to Ignore":[],"Draw Debug Type":"None","Ignore Self":true}}
  N10: {"type":"NOT"}
  N11: {"type":"Return Node"}
exec:
  - "N1.Then -> N9.Execute"
  - "N9.Then -> N11.Execute"
data:
  - "N2.Wall Top Result -> N3.Hit"
  - "N3.Impact Point -> N8.Source"
  - "N4.Capsule Component -> N5.Target"
  - "N5.Capsule Half Height -> N6.A"
  - "N6.Return Value -> N7.A"
  - "N7.Return Value -> N8.Move Value"
  - "N6.Return Value -> N9.Half Height"
  - "N8.Destination -> N9.Start"
  - "N8.Destination -> N9.End"
  - "N9.Return Value -> N10.A"
  - "N10.Return Value -> N11.Can Vault"
notes:
  - "100 01:25-02:12. Use the Capsule Half Height property and the top hit even though the function validates Vault. Can Vault is Boolean. No parameters. The screenshot with the NOT search shows insertion in progress. The final output wiring is inferred from the dragged Return Value, the selected NOT Boolean and the Can Vault caller."
```

```yaml
graph: TraversalComponent.ValidateMantleSurface
purpose: Check the standing capsule space above the detected ledge top.
evidence: frame_verified
nodes:
  N1: {type: Function Entry, pure: true}
  N2: {type: Get WallTopResult, existing: true}
  N3: {type: Break Hit Result}
  N4: {type: Get Capsule Component, existing: true}
  N5: {type: Get Capsule Half Height, pure: true}
  N6: {type: Add, inputs: {B: 10.0}}
  N7: {type: Vector Move Up, pure: true, existing: true}
  N8: {type: Capsule Trace By Channel, inputs: {Radius: 25.0, Trace Channel: Visibility, Trace Complex: false, Actors to Ignore: [], Draw Debug Type: None, Ignore Self: true, Trace Color: red, Trace Hit Color: green, Draw Time: 2.0}}
  N9: {type: NOT}
  N10: {type: Return Node}
exec:
  - N1.Then -> N8.Execute
  - N8.Then -> N10.Execute
data:
  - N2.Wall Top Result -> N3.Hit
  - N3.Impact Point -> N7.Source
  - N4.Capsule Component -> N5.Target
  - N5.Capsule Half Height -> N6.A
  - N6.Return Value -> N7.Move Value
  - N7.Destination -> N8.Start
  - N7.Destination -> N8.End
  - N5.Capsule Half Height -> N8.Half Height
  - N8.Return Value -> N9.A
  - N9.Return Value -> N10.Can Mantle
notes:
  - "084 02:38-03:43. The half-height comes from the Capsule Half Height property itself. The +10 changes the center only. The trace has identical start and end."
  - "N10.Can Mantle is Boolean. The caller supplies a valid WallTopResult through its existing traversal detection."
```

```yaml
graph: TraversalComponent.GetControllerDirection
purpose: Convert the stored forward and right input signs to an exact direction tag.
evidence: frame_verified
nodes:
  N1: {type: Function Entry, pure: true}
  N2: {type: Return Node, pin_types: {Direction: Gameplay Tag}}
  N3: {type: Get ForwardValue, existing: true}
  N4: {type: Get RightValue, existing: true}
  N5: {type: Equal (Float), inputs: {B: 0.0}}
  N6: {type: Greater (Float), inputs: {B: 0.0}}
  N7: {type: AND}
  N8: {type: Select, inputs: {'True': Traversal.Direction.Right}}
  N9: {type: Equal (Float), inputs: {B: 0.0}}
  N10: {type: Less (Float), inputs: {B: 0.0}}
  N11: {type: AND}
  N12: {type: Select, inputs: {'True': Traversal.Direction.Left}}
  N13: {type: Greater (Float), inputs: {B: 0.0}}
  N14: {type: Equal (Float), inputs: {B: 0.0}}
  N15: {type: AND}
  N16: {type: Select, inputs: {'True': Traversal.Direction.Forward}}
  N17: {type: Less (Float), inputs: {B: 0.0}}
  N18: {type: Equal (Float), inputs: {B: 0.0}}
  N19: {type: AND}
  N20: {type: Select, inputs: {'True': Traversal.Direction.Backward}}
  N21: {type: Less (Float), inputs: {B: 0.0}}
  N22: {type: Less (Float), inputs: {B: 0.0}}
  N23: {type: AND}
  N24: {type: Select, inputs: {'True': Traversal.Direction.BackwardLeft}}
  N25: {type: Less (Float), inputs: {B: 0.0}}
  N26: {type: Greater (Float), inputs: {B: 0.0}}
  N27: {type: AND}
  N28: {type: Select, inputs: {'True': Traversal.Direction.BackwardRight}}
  N29: {type: Greater (Float), inputs: {B: 0.0}}
  N30: {type: Greater (Float), inputs: {B: 0.0}}
  N31: {type: AND}
  N32: {type: Select, inputs: {'True': Traversal.Direction.ForwardRight}}
  N33: {type: Greater (Float), inputs: {B: 0.0}}
  N34: {type: Less (Float), inputs: {B: 0.0}}
  N35: {type: AND}
  N36: {type: Select, inputs: {'True': Traversal.Direction.ForwardLeft}}
  N37: {type: Equal (Float), inputs: {B: 0.0}}
  N38: {type: Equal (Float), inputs: {B: 0.0}}
  N39: {type: AND}
  N40: {type: Select, inputs: {'True': Traversal.Direction.Forward, 'False': Traversal.Direction.Forward}}
exec:
  - N1.Then -> N2.Execute
data:
  - N3.Forward Value -> N5.A
  - N4.Right Value -> N6.A
  - N5.Return Value -> N7.A
  - N6.Return Value -> N7.B
  - N7.Return Value -> N8.Index
  - N8.Return Value -> N2.Direction
  - N3.Forward Value -> N9.A
  - N4.Right Value -> N10.A
  - N9.Return Value -> N11.A
  - N10.Return Value -> N11.B
  - N11.Return Value -> N12.Index
  - N12.Return Value -> N8.False
  - N3.Forward Value -> N13.A
  - N4.Right Value -> N14.A
  - N13.Return Value -> N15.A
  - N14.Return Value -> N15.B
  - N15.Return Value -> N16.Index
  - N16.Return Value -> N12.False
  - N3.Forward Value -> N17.A
  - N4.Right Value -> N18.A
  - N17.Return Value -> N19.A
  - N18.Return Value -> N19.B
  - N19.Return Value -> N20.Index
  - N20.Return Value -> N16.False
  - N3.Forward Value -> N21.A
  - N4.Right Value -> N22.A
  - N21.Return Value -> N23.A
  - N22.Return Value -> N23.B
  - N23.Return Value -> N24.Index
  - N24.Return Value -> N20.False
  - N3.Forward Value -> N25.A
  - N4.Right Value -> N26.A
  - N25.Return Value -> N27.A
  - N26.Return Value -> N27.B
  - N27.Return Value -> N28.Index
  - N28.Return Value -> N24.False
  - N3.Forward Value -> N29.A
  - N4.Right Value -> N30.A
  - N29.Return Value -> N31.A
  - N30.Return Value -> N31.B
  - N31.Return Value -> N32.Index
  - N32.Return Value -> N28.False
  - N3.Forward Value -> N33.A
  - N4.Right Value -> N34.A
  - N33.Return Value -> N35.A
  - N34.Return Value -> N35.B
  - N35.Return Value -> N36.Index
  - N36.Return Value -> N32.False
  - N3.Forward Value -> N37.A
  - N4.Right Value -> N38.A
  - N37.Return Value -> N39.A
  - N38.Return Value -> N39.B
  - N39.Return Value -> N40.Index
  - N40.Return Value -> N36.False
notes:
  - "083 01:00-07:28. Every Select is Boolean-indexed and returns a Gameplay Tag. Shared getter nodes represent the repeated course getters."
  - "The final Select uses Forward when both axes are zero and Forward as its fallback. Thus tapping the climb action with zero input qualifies for the forward gate."
```

### Direction lookup and signed scan offsets

Episode 088, 00:15-04:08 and 04:11-07:13.

```yaml
graph: TraversalComponent.Direction Values
purpose: Return the supplied float for one of eight direction tags.
evidence: frame_verified
nodes:
  N1: {type: Function Entry, pure: true, outputs: {Direction: GameplayTag, Forward: Float, Backward: Float, Left: Float, Right: Float, Forward Left: Float, Forward Right: Float, Backward Left: Float, Backward Right: Float}}
  N2: {type: Switch on Gameplay Tag, has_default_pin: false, cases: [Traversal.Direction.Forward, Traversal.Direction.Backward, Traversal.Direction.Left, Traversal.Direction.Right, Traversal.Direction.ForwardLeft, Traversal.Direction.ForwardRight, Traversal.Direction.BackwardLeft, Traversal.Direction.BackwardRight]}
  N3: {type: Return Node, inputs: {Return Value: Float}}
  N4: {type: Return Node, inputs: {Return Value: Float}}
  N5: {type: Return Node, inputs: {Return Value: Float}}
  N6: {type: Return Node, inputs: {Return Value: Float}}
  N7: {type: Return Node, inputs: {Return Value: Float}}
  N8: {type: Return Node, inputs: {Return Value: Float}}
  N9: {type: Return Node, inputs: {Return Value: Float}}
  N10: {type: Return Node, inputs: {Return Value: Float}}
exec:
  - N1.Then -> N2.Execute
  - N2.Traversal.Direction.Forward -> N3.Execute
  - N2.Traversal.Direction.Backward -> N4.Execute
  - N2.Traversal.Direction.Left -> N5.Execute
  - N2.Traversal.Direction.Right -> N6.Execute
  - N2.Traversal.Direction.ForwardLeft -> N7.Execute
  - N2.Traversal.Direction.ForwardRight -> N8.Execute
  - N2.Traversal.Direction.BackwardLeft -> N9.Execute
  - N2.Traversal.Direction.BackwardRight -> N10.Execute
data:
  - N1.Direction -> N2.Selection
  - N1.Forward -> N3.Return Value
  - N1.Backward -> N4.Return Value
  - N1.Left -> N5.Return Value
  - N1.Right -> N6.Return Value
  - N1.Forward Left -> N7.Return Value
  - N1.Forward Right -> N8.Return Value
  - N1.Backward Left -> N9.Return Value
  - N1.Backward Right -> N10.Return Value
notes:
  - "Case endpoints use registered gameplay tag identifiers. Friendly pin labels in the editor can insert spaces."
  - "Pass a listed tag from the upstream classifier. Unmatched-tag behavior has evidence: unobserved. Inspect Blueprint behavior on the target engine before extending the domain."
```

```yaml
graph: TraversalComponent.Get Horizontal and Vertical Hop Distance
purpose: Convert the controller direction to two signed offsets in Unreal units.
evidence: frame_verified
nodes:
  N1: {type: Function Entry, pure: true}
  N2: {type: Get Controller Direction, existing: true, pure: true, outputs: {Direction: GameplayTag}}
  N3: {type: Direction Values, pure: true, inputs: {Forward: 1.0, Backward: -7.5, Left: -2.5, Right: -2.5, Forward Left: 0.5, Forward Right: 0.5, Backward Left: -4.0, Backward Right: -4.0}}
  N4: {type: Direction Values, pure: true, inputs: {Forward: 0.0, Backward: 0.0, Left: -1.0, Right: 1.0, Forward Left: -0.75, Forward Right: 0.75, Backward Left: -0.75, Backward Right: 0.75}}
  N5: {type: Multiply, pure: true, inputs: {B: 25.0}}
  N6: {type: Multiply, pure: true, inputs: {B: 140.0}}
  N7: {type: Return Node, inputs: {Vertical Hop Distance: Float, Horizontal Hop Distance: Float}}
exec:
  - N1.Then -> N7.Execute
data:
  - N2.Direction -> N3.Direction
  - N2.Direction -> N4.Direction
  - N3.Return Value -> N5.A
  - N4.Return Value -> N6.A
  - N5.Return Value -> N7.Vertical Hop Distance
  - N6.Return Value -> N7.Horizontal Hop Distance
```

### Action tag selection

Episode 089, 00:28-04:03 and 04:04-08:54.

```yaml
graph: TraversalComponent.Hop Direction Action
purpose: Return the supplied action tag for the selected direction tag.
evidence: frame_verified
nodes:
  N1: {type: Function Entry, pure: true, outputs: {Direction: GameplayTag, Forward: GameplayTag, Backward: GameplayTag, Left: GameplayTag, Right: GameplayTag, Forward Left: GameplayTag, Forward Right: GameplayTag, Backward Left: GameplayTag, Backward Right: GameplayTag}}
  N2: {type: Switch on Gameplay Tag, has_default_pin: false, cases: [Traversal.Direction.Forward, Traversal.Direction.Backward, Traversal.Direction.Left, Traversal.Direction.Right, Traversal.Direction.ForwardLeft, Traversal.Direction.ForwardRight, Traversal.Direction.BackwardLeft, Traversal.Direction.BackwardRight]}
  N3: {type: Return Node, inputs: {Return Value: GameplayTag}}
  N4: {type: Return Node, inputs: {Return Value: GameplayTag}}
  N5: {type: Return Node, inputs: {Return Value: GameplayTag}}
  N6: {type: Return Node, inputs: {Return Value: GameplayTag}}
  N7: {type: Return Node, inputs: {Return Value: GameplayTag}}
  N8: {type: Return Node, inputs: {Return Value: GameplayTag}}
  N9: {type: Return Node, inputs: {Return Value: GameplayTag}}
  N10: {type: Return Node, inputs: {Return Value: GameplayTag}}
exec:
  - N1.Then -> N2.Execute
  - N2.Traversal.Direction.Forward -> N3.Execute
  - N2.Traversal.Direction.Backward -> N4.Execute
  - N2.Traversal.Direction.Left -> N5.Execute
  - N2.Traversal.Direction.Right -> N6.Execute
  - N2.Traversal.Direction.ForwardLeft -> N7.Execute
  - N2.Traversal.Direction.ForwardRight -> N8.Execute
  - N2.Traversal.Direction.BackwardLeft -> N9.Execute
  - N2.Traversal.Direction.BackwardRight -> N10.Execute
data:
  - N1.Direction -> N2.Selection
  - N1.Forward -> N3.Return Value
  - N1.Backward -> N4.Return Value
  - N1.Left -> N5.Return Value
  - N1.Right -> N6.Return Value
  - N1.Forward Left -> N7.Return Value
  - N1.Forward Right -> N8.Return Value
  - N1.Backward Left -> N9.Return Value
  - N1.Backward Right -> N10.Return Value
notes:
  - "Case endpoints use registered gameplay tag identifiers. Friendly pin labels in the editor can insert spaces."
  - "Pass a listed tag from the upstream classifier. Unmatched-tag behavior has evidence: unobserved. Inspect Blueprint behavior on the target engine before extending the domain."
```

```yaml
graph: TraversalComponent.Select Hop Action
purpose: Choose the gameplay action tag from the controller direction and component climb style.
evidence: frame_verified
nodes:
  N1: {type: Function Entry, pure: true}
  N2: {type: Get Controller Direction, existing: true, pure: true, outputs: {Direction: GameplayTag}}
  N3: {type: Get Climb Style, existing: true, outputs: {Climb Style: GameplayTag}}
  N4: {type: Equal (Gameplay Tag), pure: true, inputs: {B: Traversal.ClimbStyle.BracedClimb}}
  N5: {type: Select, index_type: Boolean, value_type: GameplayTag, inputs: {"False": Traversal.Action.FreeHang.HopDown, "True": Traversal.Action.BracedClimb.HopDown}}
  N6: {type: Select, index_type: Boolean, value_type: GameplayTag, inputs: {"False": Traversal.Action.FreeHang.HopLeft, "True": Traversal.Action.BracedClimb.HopLeft}}
  N7: {type: Select, index_type: Boolean, value_type: GameplayTag, inputs: {"False": Traversal.Action.FreeHang.HopRight, "True": Traversal.Action.BracedClimb.HopRight}}
  N8: {type: Select, index_type: Boolean, value_type: GameplayTag, inputs: {"False": Traversal.Action.FreeHang.HopLeft, "True": Traversal.Action.BracedClimb.HopLeftUp}}
  N9: {type: Select, index_type: Boolean, value_type: GameplayTag, inputs: {"False": Traversal.Action.FreeHang.HopRight, "True": Traversal.Action.BracedClimb.HopRightUp}}
  N10: {type: Hop Direction Action, pure: true, inputs: {Forward: Traversal.Action.BracedClimb.HopUp}}
  N11: {type: Return Node, inputs: {Traversal Action: GameplayTag}}
exec:
  - N1.Then -> N11.Execute
data:
  - N2.Direction -> N10.Direction
  - N3.Climb Style -> N4.A
  - N4.Return Value -> N5.Index
  - N4.Return Value -> N6.Index
  - N4.Return Value -> N7.Index
  - N4.Return Value -> N8.Index
  - N4.Return Value -> N9.Index
  - N5.Return Value -> N10.Backward
  - N6.Return Value -> N10.Left
  - N7.Return Value -> N10.Right
  - N8.Return Value -> N10.Forward Left
  - N9.Return Value -> N10.Forward Right
  - N6.Return Value -> N10.Backward Left
  - N7.Return Value -> N10.Backward Right
  - N10.Return Value -> N11.Traversal Action
notes:
  - "The Backward Left and Backward Right pins share the corresponding Left and Right Select nodes."
  - "Forward supplies BracedClimb.HopUp for any climb style at this helper boundary."
```

```yaml
graph: TraversalComponent.Find Hop Location
purpose: Scan from the previous top impact displaced by the two signed direction offsets.
evidence: frame_verified
nodes:
  N1: {type: Function Entry, pure: false}
  N2: {type: Get Horizontal and Vertical Hop Distance, pure: true}
  N3: {type: Set Vertical Hop Distance, local: VerticalHopDistance}
  N4: {type: Set Horizontal Hop Distance, local: HorizontalHopDistance}
  N5: {type: Get Horizontal Hop Distance, local: HorizontalHopDistance}
  N6: {type: Get Vertical Hop Distance, local: VerticalHopDistance}
  N7: {type: Get Current Climb Hit Result, existing: true}
  N8: {type: Break Hit Result, pure: true}
  N9: {type: Get Character, existing: true}
  N10: {type: Get Actor Rotation, pure: true}
  N11: {type: Vector Move Right, existing: true, pure: true}
  N12: {type: Vector Move Up, existing: true, pure: true}
  N13: {type: Get Wall Rotation, existing: true}
  N14: {type: Grid Scan for Hit Results, existing: true, inputs: {Target: self, Scan Breadth: 5, Scan Height: 20}}
  N15: {type: Return Node}
  N16: {type: Set, variable: WallTopResult, inputs: {Wall Top Result: Default Hit Result}}
exec:
  - N1.Then -> N3.Execute
  - N3.Then -> N4.Execute
  - N4.Then -> N16.Execute
  - N16.Then -> N14.Execute
  - N14.Then -> N15.Execute
data:
  - N2.Vertical Hop Distance -> N3.Vertical Hop Distance
  - N2.Horizontal Hop Distance -> N4.Horizontal Hop Distance
  - N7.Current Climb Hit Result -> N8.Hit
  - N8.Impact Point -> N11.Source
  - N9.Character -> N10.Target
  - N10.Return Value -> N11.Rotator
  - N5.Horizontal Hop Distance -> N11.Move Value
  - N11.Destination -> N12.Source
  - N6.Vertical Hop Distance -> N12.Move Value
  - N12.Destination -> N14.Scan Base Location
  - N13.Wall Rotation -> N14.Scan Rotation
notes:
  - "Find Hop Location is public with no data inputs or outputs. Its scan executes the existing Grid Scan for Hit Results side effects."
  - "[ROBUSTNESS_GUARD] Use the snapshotted top impact as the origin and clear WallTopResult before the candidate scan. This prevents a miss from reusing the original ledge."
  - "Character actor rotation orients the lateral displacement. Wall Rotation orients the grid scan."
```

```yaml
graph: TraversalComponent.DecideClimbOrHop
purpose: Choose a climb-up montage only for a forward-sector request with overhead clearance.
evidence: frame_verified
nodes:
  N1: {type: Function Entry}
  N2: {type: Get Controller Direction, pure: true}
  N3: {type: Equal (Gameplay Tag), inputs: {B: Traversal.Direction.Forward}}
  N4: {type: Equal (Gameplay Tag), inputs: {B: Traversal.Direction.ForwardLeft}}
  N5: {type: Equal (Gameplay Tag), inputs: {B: Traversal.Direction.ForwardRight}}
  N6: {type: OR}
  N7: {type: Branch}
  N8: {type: Validate Mantle Surface, pure: true}
  N9: {type: Branch}
  N10: {type: Get ClimbStyle, existing: true}
  N11: {type: Equal (Gameplay Tag), inputs: {B: Traversal.ClimbStyle.BracedClimb}}
  N12: {type: Branch}
  N13: {type: Set Traversal Action, inputs: {Target: self, New Traversal Action: Traversal.Action.BracedClimb.ClimbUp}}
  N14: {type: Set Traversal Action, inputs: {Target: self, New Traversal Action: Traversal.Action.FreeHang.ClimbUp}}
  N15: {type: Set, variable: CurrentClimbHitResult}
  N16: {type: Get, variable: WallTopResult}
  N17: {type: Find Hop Location}
  N18: {type: Break Hit Result}
  N19: {type: Branch}
  N20: {type: Get, variable: CurrentClimbHitResult}
  N21: {type: Set, variable: WallTopResult}
  N22: {type: Get, variable: WallRotation}
  N23: {type: Decide Climb Style, inputs: {Target: self}}
  N24: {type: Set, variable: NextClimbHitResult}
  N25: {type: Select Hop Action, pure: true}
  N26: {type: Set Traversal Action, inputs: {Target: self}}
  N27: {type: Get, variable: ClimbStyle}
  N28: {type: Set, variable: PreviousClimbStyle}
  N29: {type: Equal (Gameplay Tag), inputs: {B: Traversal.Action.NoAction}}
  N30: {type: Branch}
  N31: {type: Get, variable: PreviousClimbStyle}
  N32: {type: Set Climb Style, inputs: {Target: self}}
exec:
  - N1.Then -> N7.Execute
  - N7.True -> N9.Execute
  - N9.True -> N12.Execute
  - N7.False -> N15.Execute
  - N9.False -> N15.Execute
  - N15.Then -> N28.Execute
  - N28.Then -> N17.Execute
  - N17.Then -> N19.Execute
  - N19.False -> N21.Execute
  - N19.True -> N23.Execute
  - N23.Then -> N30.Execute
  - N30.False -> N24.Execute
  - N24.Then -> N26.Execute
  - N30.True -> N32.Execute
  - N32.Then -> N21.Execute
  - N12.True -> N13.Execute
  - N12.False -> N14.Execute
data:
  - N2.Direction -> N3.A
  - N2.Direction -> N4.A
  - N2.Direction -> N5.A
  - N3.Return Value -> N6.A
  - N4.Return Value -> N6.B
  - N5.Return Value -> N6.C
  - N6.Return Value -> N7.Condition
  - N8.Can Mantle -> N9.Condition
  - N10.Climb Style -> N11.A
  - N11.Return Value -> N12.Condition
  - N16.Wall Top Result -> N15.Current Climb Hit Result
  - N16.Wall Top Result -> N18.Hit
  - N18.Blocking Hit -> N19.Condition
  - N20.Current Climb Hit Result -> N21.Wall Top Result
  - N22.Wall Rotation -> N23.Rotation
  - N18.Impact Point -> N23.Location
  - N16.Wall Top Result -> N24.Next Climb Hit Result
  - N25.Traversal Action -> N26.New Traversal Action
  - N27.Climb Style -> N28.Previous Climb Style
  - N25.Traversal Action -> N29.A
  - N29.Return Value -> N30.Condition
  - N31.Previous Climb Style -> N32.New Climb Style
notes:
  - "[HOOK:HopCandidateScanned] Runs after Find Hop Location fills the destination fields."
  - "[COURSE_LITERAL] Forward or a forward diagonal with clear overhead starts a climb-up. Both other branches snapshot the current ledge and scan for a hop."
  - "[ROBUSTNESS_GUARD] Restore current ledge and prior style on a missing or unsupported destination. Change NextClimbHitResult only for an accepted hop."
```

```yaml
graph: TraversalComponent.TickGraph
purpose: "Validate ground contact each tick and reset when idle on ground or scan while in air."
evidence: frame_verified
nodes:
  N1: {"type":"Event Tick","outputs":["Delta Seconds"]}
  N2: {"type":"Sequence"}
  N3: {"type":"Validate Is in Land","member":true}
  N4: {"type":"Get","variable":"InLand"}
  N5: {"type":"Branch"}
  N6: {"type":"Get","variable":"TraversalAction"}
  N7: {"type":"Equal (Gameplay Tag)","inputs":{"B":"Traversal.Action.NoAction"}}
  N8: {"type":"Branch"}
  N9: {"type":"Reset Traversal Results","member":true}
  N11: {"type":"Get","variable":"TraversalState"}
  N12: {"type":"Equal (Gameplay Tag)","inputs":{"B":"Traversal.State.FreeRoam"}}
  N13: {"type":"Branch"}
  N14: {"type":"Trigger Traversal Action","member":true,"inputs":{"Jump Action":false}}
  N15: {type: Get, variable: IsDropping}
  N16: {type: NOT Boolean}
  N17: {type: AND Boolean}
  N18: {type: Climb Movement IK, inputs: {Target: self}}
exec:
  - N1.Then -> N2.Execute
  - N2.Then 0 -> N3.Execute
  - N3.Then -> N5.Execute
  - N5.True -> N8.Execute
  - N8.True -> N9.Execute
  - N5.False -> N13.Execute
  - N13.True -> N14.Execute
  - N2.Then 1 -> N18.Execute
data:
  - N4.In Land -> N5.Condition
  - N6.Traversal Action -> N7.A
  - N7.Return Value -> N8.Condition
  - N11.Traversal State -> N12.A
  - N12.Return Value -> N17.A
  - N15.Is Dropping -> N16.A
  - N16.Return Value -> N17.B
  - N17.Return Value -> N13.Condition
notes:
  - "[HOOK:TraversalTickAfterExistingFirstSequenceBranch] Then 0 validates ground and optionally tries an automatic catch. Then 1 refreshes climb IK."
  - "Rehome the single component Event Tick in TickGraph. A false Jump Action forbids a fallback Jump during auto-probe."
```

## VERIFY

- A. Evaluate all eight signed input directions and neutral. Neutral maps to Forward. A rejected destination leaves the current style and ledge intact.
- M. Explicitly request traversal with no wall and confirm a normal jump. Auto-probe with no wall keeps jump untouched. A new miss after a hit cannot reuse old geometry.
- M. Run grounded and airborne approaches with a blocker in the hanging capsule. Both reject before style/next-hit update. For an open airborne catch test head delta on both sides of strict >30 cm.
- M. Compare grounded wall heights below 90, on both 90-160 bounds, above 160 and at/above 250. For vault check inclusive depth 0-120, landing height 60-120 and velocity >20. Block the vault capsule and verify NoAction.
- M. Under a low ceiling, press forward to make a blocked climb-up fall through to the directional hop scan. A valid hop uses the candidate top; an empty scan preserves the prior ledge.
