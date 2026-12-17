# CORE02 Initialize references and own traversal state

## META

```yaml
spec: UE5-SPEC/2.0
id: CORE02
required: true
domain: component_state_and_helpers
source_episodes: [7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 37, 38, 39, 40, 58]
target_engine: "UE 5.4+"
profile_mode: parameterized
```

## REQUIRES

- CORE01, cmp.traversal, bpi.traversal_state, host movement, capsule, camera and animation instance.

## PROVIDES

- InitializeReferences, TraversalStateSettings, SetTraversalState, SetClimbStyle, SetClimbDirection, ClimbStyleValues, DecideClimbStyle, six vector moves, AddRotator, ReverseNormal and DrawDebug.

## ASSETS_USED

- `core.resource.traversal_tags`
- `core.template.thirdperson_character`
- `core.traversal.anim_interface`
- `core.traversal.animation_blueprint`
- `core.traversal.character_direction_actor`
- `core.traversal.component`

## SPEC

### 4. Initialize the traversal component

Create `/Game/TraversalSystem/Actors/CharacterDirectionActor` (Actor). Add `Arrow` (Arrow Component) as child of `DefaultSceneRoot`. In Arrow Details set rotation Z (Yaw) to `90.0` degrees and clear `Hidden in Game`. Observed values are location XYZ `0,0,0`, rotation X/Y `0,0`, unit scale, Parent Socket None, red swatch, Arrow Size `1.0`, Arrow Length `80.0`, Screen Size `0.0025`, Is Screen Size Scaled false, Treat as ASprite false, Use in Editor Scaling true, Include Component in HLOD true, Visible true. Keep the actor's starter Event Graph without hooked-up events (ep037 01:20-01:31).

On `TraversalComponent`, create these cached object references. The spaces below follow displayed pin labels. The My Blueprint list shows `AnimInstance` and `CharacterDirectionActor` as identifiers with no internal spaces.

| Variable | Object Reference type |
|---|---|
| `Character` | Character |
| `Character Movement` | Character Movement Component |
| `Mesh` | Skeletal Mesh Component |
| `Capsule Component` | Capsule Component (Capsule Collision in picker) |
| `AnimInstance` | Anim Instance |
| `Motion Warping Component` | Motion Warping Component |
| `Camera Component` | Camera Component |
| `CharacterDirectionActor` | CharacterDirectionActor |

Author public, impure `InitializeReferences(CharacterReference: Character, MotionWarpingComponent: Motion Warping Component, CameraComponent: Camera Component)` with object-reference inputs and no outputs. Reroute knots are represented as direct links in the graph blocks (ep037 02:00-09:21).

```yaml
graph: TraversalComponent.InitializeReferences
purpose: "Cache Character dependencies and attach the direction reference actor."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","name":"Initialize References","outputs":["Character Reference","Motion Warping Component","Camera Component"]}
  N2: {"type":"Set","variable":"Character"}
  N3: {"type":"Get","variable":"Character Movement","target_type":"Character"}
  N4: {"type":"Set","variable":"Character Movement"}
  N5: {"type":"Get","variable":"Mesh","target_type":"Character"}
  N6: {"type":"Set","variable":"Mesh"}
  N7: {"type":"Get","variable":"Capsule Component","target_type":"Character"}
  N8: {"type":"Set","variable":"Capsule Component"}
  N9: {"type":"Get Anim Instance"}
  N10: {"type":"Set","variable":"AnimInstance"}
  N11: {"type":"Set","variable":"Motion Warping Component"}
  N12: {"type":"Set","variable":"Camera Component"}
  N13: {"type":"Get","variable":"Character"}
  N14: {"type":"Get Actor Transform"}
  N15: {"type":"Spawn Actor from Class","inputs":{"Class":"CharacterDirectionActor","Collision Handling Override":"Default","Transform Scale Method":"Multiply Scale With Root Component Scale","Instigator":null}}
  N16: {"type":"Set","variable":"CharacterDirectionActor"}
  N17: {"type":"Get","variable":"CharacterDirectionActor"}
  N18: {"type":"Get","variable":"Mesh"}
  N19: {"type":"Attach Actor To Component","inputs":{"Socket Name":"None","Location Rule":"Snap to Target","Rotation Rule":"Snap to Target","Scale Rule":"Snap to Target","Weld Simulated Bodies":true}}
  N20: {"type":"Set Actor Relative Location","inputs":{"New Relative Location":{"X":0,"Y":0,"Z":195},"Sweep":false,"Teleport":false}}
exec:
  - N1.Then -> N2.Execute
  - N2.Then -> N4.Execute
  - N4.Then -> N6.Execute
  - N6.Then -> N8.Execute
  - N8.Then -> N10.Execute
  - N10.Then -> N11.Execute
  - N11.Then -> N12.Execute
  - N12.Then -> N15.Execute
  - N15.Then -> N16.Execute
  - N16.Then -> N19.Execute
  - N19.Then -> N20.Execute
data:
  - N1.Character Reference -> N2.Character
  - N2.Character -> N3.Target
  - N3.Character Movement -> N4.Character Movement
  - N2.Character -> N5.Target
  - N5.Mesh -> N6.Mesh
  - N2.Character -> N7.Target
  - N7.Capsule Component -> N8.Capsule Component
  - N6.Mesh -> N9.Target
  - N9.Return Value -> N10.Anim Instance
  - N1.Motion Warping Component -> N11.Motion Warping Component
  - N1.Camera Component -> N12.Camera Component
  - N13.Character -> N14.Target
  - N13.Character -> N15.Owner
  - N14.Return Value -> N15.Spawn Transform
  - N15.Return Value -> N16.Character Direction Actor
  - N17.Character Direction Actor -> N19.Target
  - N18.Mesh -> N19.Parent
  - N17.Character Direction Actor -> N20.Target
notes:
  - "[COURSE_LITERAL] The attachment Return Value and final Sweep Hit Result are unused. The location is mesh-relative. The caller supplies valid references and runs the initializer once per character."
```

```yaml
graph: BP_ThirdPersonCharacter.EventGraph
section: Add Input Mapping
purpose: "Insert the traversal initializer ahead of the template's input setup."
evidence: frame_verified
nodes:
  N1: {"type":"Event BeginPlay","existing":true}
  N2: {"type":"Get","variable":"TraversalComponent"}
  N3: {"type":"Self"}
  N4: {"type":"Get","variable":"MotionWarping"}
  N5: {"type":"Get","variable":"FollowCamera"}
  N6: {"type":"Initialize References","target_type":"TraversalComponent"}
  N7: {"type":"Cast To PlayerController","existing":true}
exec:
  - N1.Then -> N6.Execute
  - N6.Then -> N7.Execute
data:
  - N2.Traversal Component -> N6.Target
  - N3.Self -> N6.Character Reference
  - N4.Motion Warping -> N6.Motion Warping Component
  - N5.Follow Camera -> N6.Camera Component
notes:
  - "Replace the original BeginPlay.Then to Cast To PlayerController.Execute link with the two links above. Preserve the controller Object input and all continuation wiring through Enhanced Input Local Player Subsystem, Is Valid and Add Mapping Context."
  - "[HOOK:InitializeTraversal] Default host BeginPlay adapter."
```

### 5. State arbitration and climb style selection

`TraversalComponent` has three Gameplay Tag variables. Set `TraversalState` to `Traversal.State.FreeRoam`, `ClimbStyle` to `Traversal.ClimbStyle.BracedClimb` and `ClimbDirection` to `Traversal.Direction.NoDirection`. They are authored on the component and mirrored by interface messages to the mesh's `AnimInstance`. Neither the cached animation class nor a skeleton-specific bone appears in the setters. Call state setters only after initialization. Callers coordinate with other systems that write capsule collision and movement mode. The component takes control of those properties when entering a supported active traversal state and sets Query and Physics plus Walking when explicitly transitioned back to FreeRoam.

`TraversalStateSettings` is public and impure with inputs `CollisionType` (`ECollisionEnabled`), `NewMovementMode` (`EMovementMode`) and `StopMovementImmediately` (Boolean). It has no outputs. The small Boolean getter in the function refers to the input parameter in the function scope. It is represented below as the entry output.

```yaml
graph: TraversalComponent.TraversalStateSettings
purpose: "Apply collision, movement mode, and optionally zero movement."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","outputs":["Collision Type","New Movement Mode","Stop Movement Immediately"]}
  N2: {"type":"Get","variable":"Capsule Component"}
  N3: {"type":"Set Collision Enabled"}
  N4: {"type":"Get","variable":"Character Movement"}
  N5: {"type":"Set Movement Mode","inputs":{"New Custom Mode":0}}
  N6: {"type":"Branch"}
  N7: {"type":"Stop Movement Immediately"}
exec:
  - N1.Then -> N3.Execute
  - N3.Then -> N5.Execute
  - N5.Then -> N6.Execute
  - N6.True -> N7.Execute
data:
  - N2.Capsule Component -> N3.Target
  - N1.Collision Type -> N3.New Type
  - N4.Character Movement -> N5.Target
  - N1.New Movement Mode -> N5.New Movement Mode
  - N1.Stop Movement Immediately -> N6.Condition
  - N4.Character Movement -> N7.Target
notes:
  - "Branch False is open."
```

```yaml
graph: TraversalComponent.SetTraversalState
purpose: "Write Traversal State when the incoming tag differs and notify the Anim Instance."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","outputs":["New Traversal State"]}
  N2: {"type":"Get","variable":"TraversalState"}
  N3: {"type":"Not Equal (Gameplay Tag)","display":"!="}
  N4: {"type":"Branch"}
  N5: {"type":"Set","variable":"TraversalState"}
  N6: {"type":"Get","variable":"AnimInstance"}
  N7: {"type":"Set Traversal State (Message)","interface":"I_Traversal_ABP"}
  N8: {"type":"Switch on Gameplay Tag","pin_tags":["Traversal.State.FreeRoam","Traversal.State.ReadyToClimb","Traversal.State.Climb","Traversal.State.Mantle","Traversal.State.Vault"],"has_default_pin":false}
  N9: {"type":"Traversal State Settings","inputs":{"Target":"self","Collision Type":"Collision Enabled (Query and Physics)","New Movement Mode":"Walking","Stop Movement Immediately":false}}
  N10: {"type":"Traversal State Settings","inputs":{"Target":"self","Collision Type":"No Collision","New Movement Mode":"Flying","Stop Movement Immediately":false}}
  N11: {"type":"Traversal State Settings","inputs":{"Target":"self","Collision Type":"No Collision","New Movement Mode":"Flying","Stop Movement Immediately":true}}
  N12: {"type":"Traversal State Settings","inputs":{"Target":"self","Collision Type":"No Collision","New Movement Mode":"Flying","Stop Movement Immediately":false}}
  N13: {"type":"Traversal State Settings","inputs":{"Target":"self","Collision Type":"No Collision","New Movement Mode":"Flying","Stop Movement Immediately":false}}
exec:
  - N1.Then -> N4.Execute
  - N4.True -> N5.Execute
  - N5.Then -> N7.Execute
  - N7.Then -> N8.Execute
  - N8.Traversal. State. Free Roam -> N9.Execute
  - N8.Traversal. State. Ready to Climb -> N10.Execute
  - N8.Traversal. State. Climb -> N11.Execute
  - N8.Traversal. State. Mantle -> N12.Execute
  - N8.Traversal. State. Vault -> N13.Execute
data:
  - N2.Traversal State -> N3.A
  - N1.New Traversal State -> N3.B
  - N3.Return Value -> N4.Condition
  - N1.New Traversal State -> N5.Traversal State
  - N6.Anim Instance -> N7.Target
  - N5.Traversal State -> N7.New Traversal State
  - N5.Traversal State -> N8.Selection
notes:
  - "False is open. The interface message Return Value is unused."
  - "For an unmatched tag, the graph has already updated the local and animation tag but applies no collision or movement settings. Use the five supported state tags at callers."
```

```yaml
graph: TraversalComponent.SetClimbStyle
purpose: "Write Climb Style when the incoming tag differs and notify the Anim Instance."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","outputs":["New Climb Style"]}
  N2: {"type":"Get","variable":"ClimbStyle"}
  N3: {"type":"Not Equal (Gameplay Tag)","display":"!="}
  N4: {"type":"Branch"}
  N5: {"type":"Set","variable":"ClimbStyle"}
  N6: {"type":"Get","variable":"AnimInstance"}
  N7: {"type":"Set Climb Style (Message)","interface":"I_Traversal_ABP"}
exec:
  - N1.Then -> N4.Execute
  - N4.True -> N5.Execute
  - N5.Then -> N7.Execute
data:
  - N2.Climb Style -> N3.A
  - N1.New Climb Style -> N3.B
  - N3.Return Value -> N4.Condition
  - N1.New Climb Style -> N5.Climb Style
  - N6.Anim Instance -> N7.Target
  - N5.Climb Style -> N7.New Climb Style
notes:
  - "False is open. The interface message Return Value is unused."
```

```yaml
graph: TraversalComponent.SetClimbDirection
purpose: "Write Climb Direction when the incoming tag differs and notify the Anim Instance."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","outputs":["New Climb Direction"]}
  N2: {"type":"Get","variable":"ClimbDirection"}
  N3: {"type":"Not Equal (Gameplay Tag)","display":"!="}
  N4: {"type":"Branch"}
  N5: {"type":"Set","variable":"ClimbDirection"}
  N6: {"type":"Get","variable":"AnimInstance"}
  N7: {"type":"Set Climb Direction (Message)","interface":"I_Traversal_ABP"}
exec:
  - N1.Then -> N4.Execute
  - N4.True -> N5.Execute
  - N5.Then -> N7.Execute
data:
  - N2.Climb Direction -> N3.A
  - N1.New Climb Direction -> N3.B
  - N3.Return Value -> N4.Condition
  - N1.New Climb Direction -> N5.Climb Direction
  - N6.Anim Instance -> N7.Target
  - N5.Climb Direction -> N7.New Climb Direction
notes:
  - "False is open. The interface message Return Value is unused."
```

```yaml
graph: TraversalComponent.ClimbStyleValues
purpose: "Return the caller-supplied value for the current climb style."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","name":"Climb Style Values","pure":true,"outputs":["Climb Style","Braced","Free Hang"]}
  N2: {"type":"Switch on Gameplay Tag","pin_tags":["Traversal.ClimbStyle.BracedClimb","Traversal.ClimbStyle.FreeHang"],"has_default_pin":false}
  N3: {"type":"Return Node"}
  N4: {"type":"Return Node"}
exec:
  - N1.Then -> N2.Execute
  - N2.Traversal. Climb Style. Braced Climb -> N3.Execute
  - N2.Traversal. Climb Style. Free Hang -> N4.Execute
data:
  - N1.Climb Style -> N2.Selection
  - N1.Braced -> N3.Return Value
  - N1.Free Hang -> N4.Return Value
notes:
  - "Public Pure function. Inputs are ClimbStyle (Gameplay Tag), Braced (Float) and FreeHang (Float), with Return Value (Float). Purity removes caller exec pins while internal exec links remain. Only pass the two listed tags. A meaningful fallback for unmatched tags is unobserved."
```

### 6. Install the reusable helpers on the component

Author the following component functions as seen individually in ep040 00:18-01:10. These are the component versions of the earlier sandbox helpers. All retain exec pins. Pins with hidden labels on arithmetic nodes are listed by position as A, B and C from top to bottom. Use the shown operand types when creating the promotable operator. For each of the six `VectorMove*` functions `Source` and `Destination` are Vector and `MoveValue` is Float. `Rotator` on right/left and `Rotation` on forward/backward are Rotator. The vertical helpers use world Z.

```yaml
graph: TraversalComponent.VectorMoveUp
purpose: "Offset Source up along world Z."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","outputs":["Source","Move Value"]}
  N2: {"type":"Add (Vector)","split_input":"B","inputs":{"B.X":0,"B.Y":0}}
  N3: {"type":"Return Node"}
exec:
  - N1.Then -> N3.Execute
data:
  - N1.Source -> N2.A
  - N1.Move Value -> N2.B.Z
  - N2.Return Value -> N3.Destination
```

```yaml
graph: TraversalComponent.VectorMoveDown
purpose: "Offset Source down along world Z."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","outputs":["Source","Move Value"]}
  N2: {"type":"Subtract (Vector)","split_input":"B","inputs":{"B.X":0,"B.Y":0}}
  N3: {"type":"Return Node"}
exec:
  - N1.Then -> N3.Execute
data:
  - N1.Source -> N2.A
  - N1.Move Value -> N2.B.Z
  - N2.Return Value -> N3.Destination
```

```yaml
graph: TraversalComponent.VectorMoveRight
purpose: "Offset Source along the right direction of the supplied rotation."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","outputs":["Source","Move Value","Rotator"]}
  N2: {"type":"Get Right Vector"}
  N3: {"type":"Multiply","operand_types":["Float","Vector"]}
  N4: {"type":"Add (Vector)"}
  N5: {"type":"Return Node"}
exec:
  - N1.Then -> N5.Execute
data:
  - N1.Rotator -> N2.In Rot
  - N1.Move Value -> N3.A
  - N2.Return Value -> N3.B
  - N1.Source -> N4.A
  - N3.Return Value -> N4.B
  - N4.Return Value -> N5.Destination
```

```yaml
graph: TraversalComponent.VectorMoveLeft
purpose: "Offset Source along the left direction of the supplied rotation."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","outputs":["Source","Move Value","Rotator"]}
  N2: {"type":"Get Right Vector"}
  N3: {"type":"Multiply","operand_types":["Float","Vector","Float"],"inputs":{"C":-1}}
  N4: {"type":"Add (Vector)"}
  N5: {"type":"Return Node"}
exec:
  - N1.Then -> N5.Execute
data:
  - N1.Rotator -> N2.In Rot
  - N1.Move Value -> N3.A
  - N2.Return Value -> N3.B
  - N1.Source -> N4.A
  - N3.Return Value -> N4.B
  - N4.Return Value -> N5.Destination
```

```yaml
graph: TraversalComponent.VectorMoveForward
purpose: "Offset Source along the forward direction of the supplied rotation."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","outputs":["Source","Move Value","Rotation"]}
  N2: {"type":"Get Forward Vector"}
  N3: {"type":"Multiply","operand_types":["Float","Vector"]}
  N4: {"type":"Add (Vector)"}
  N5: {"type":"Return Node"}
exec:
  - N1.Then -> N5.Execute
data:
  - N1.Rotation -> N2.In Rot
  - N1.Move Value -> N3.A
  - N2.Return Value -> N3.B
  - N1.Source -> N4.A
  - N3.Return Value -> N4.B
  - N4.Return Value -> N5.Destination
```

```yaml
graph: TraversalComponent.VectorMoveBackward
purpose: "Offset Source along the backward direction of the supplied rotation."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","outputs":["Source","Move Value","Rotation"]}
  N2: {"type":"Get Forward Vector"}
  N3: {"type":"Multiply","operand_types":["Float","Vector","Float"],"inputs":{"C":-1}}
  N4: {"type":"Add (Vector)"}
  N5: {"type":"Return Node"}
exec:
  - N1.Then -> N5.Execute
data:
  - N1.Rotation -> N2.In Rot
  - N1.Move Value -> N3.A
  - N2.Return Value -> N3.B
  - N1.Source -> N4.A
  - N3.Return Value -> N4.B
  - N4.Return Value -> N5.Destination
```

```yaml
graph: TraversalComponent.DrawDebug
purpose: "Draw a development sphere when requested."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","outputs":["Draw","Location","Radius","Color","Duration"]}
  N2: {"type":"Branch"}
  N3: {"type":"Draw Debug Sphere","inputs":{"Segments":12,"Thickness":0},"development_only":true}
exec:
  - N1.Then -> N2.Execute
  - N2.True -> N3.Execute
data:
  - N1.Draw -> N2.Condition
  - N1.Location -> N3.Center
  - N1.Radius -> N3.Radius
  - N1.Color -> N3.Line Color
  - N1.Duration -> N3.Duration
notes:
  - "Draw is Boolean, Location is Vector, Radius and Duration are Float, Color is Linear Color. False is open. There are no outputs."
```

```yaml
graph: TraversalComponent.ReverseNormal
purpose: "Compute the yaw-only rotation opposite to the normal's horizontal heading."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","outputs":["Normal"]}
  N2: {"type":"Make Rot from X"}
  N3: {"type":"Delta (Rotator)","inputs":{"B":{"X (Roll)":0,"Y (Pitch)":0,"Z (Yaw)":180}},"split_output":"Return Value"}
  N4: {"type":"Return Node","split_input":"Reversed Normal","inputs":{"Reversed Normal X (Roll)":0,"Reversed Normal Y (Pitch)":0}}
exec:
  - N1.Then -> N4.Execute
data:
  - N1.Normal -> N2.X
  - N2.Return Value -> N3.A
  - N3.Return Value Z (Yaw) -> N4.Reversed Normal Z (Yaw)
notes:
  - "Normal is Vector. Reversed Normal is Rotator. N3.B shows an unsplit rotator with inline XYZ component boxes. For a horizontal nonzero wall normal the yaw points into the wall."
```

```yaml
graph: TraversalComponent.AddRotator
purpose: "Add independent roll, pitch and yaw offsets to a rotator."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","split_output":"Initial Rotation","outputs":["Initial Rotation X (Roll)","Initial Rotation Y (Pitch)","Initial Rotation Z (Yaw)","Roll Value","Pitch Value","Yaw Value"]}
  N2: {"type":"Add (Float)"}
  N3: {"type":"Add (Float)"}
  N4: {"type":"Add (Float)"}
  N5: {"type":"Return Node","split_input":"Final Rotation"}
exec:
  - N1.Then -> N5.Execute
data:
  - N1.Initial Rotation X (Roll) -> N2.A
  - N1.Roll Value -> N2.B
  - N2.Return Value -> N5.Final Rotation X (Roll)
  - N1.Initial Rotation Y (Pitch) -> N3.A
  - N1.Pitch Value -> N3.B
  - N3.Return Value -> N5.Final Rotation Y (Pitch)
  - N1.Initial Rotation Z (Yaw) -> N4.A
  - N1.Yaw Value -> N4.B
  - N4.Return Value -> N5.Final Rotation Z (Yaw)
notes:
  - "Initial Rotation and Final Rotation are Rotator. Roll Value, Pitch Value and Yaw Value are Float. Use independent scalar operators."
```

### Select the style from foot support

```yaml
graph: TraversalComponent.DecideClimbStyle
purpose: Probe for foot support below the ledge and publish a style.
evidence: frame_verified
nodes:
  N1: {type: Function Entry, outputs: [Location, Rotation]}
  N2: {type: Vector Move Down, existing: true, pure: true, inputs: {Move Value: 125.0}}
  N3: {type: Vector Move Backward, existing: true, pure: true, inputs: {Move Value: 10.0}}
  N4: {type: Vector Move Forward, existing: true, pure: true, inputs: {Move Value: 25.0}}
  N5: {type: Sphere Trace By Channel, inputs: {Radius: 10.0, Trace Channel: Visibility, Trace Complex: false, Actors to Ignore: [], Draw Debug Type: None, Ignore Self: true}}
  N6: {type: Branch}
  N7: {type: Set Climb Style, existing: true, inputs: {Target: self, New Climb Style: Traversal.ClimbStyle.BracedClimb}}
  N8: {type: Set Climb Style, existing: true, inputs: {Target: self, New Climb Style: Traversal.ClimbStyle.FreeHang}}
exec:
  - N1.Then -> N5.Execute
  - N5.Then -> N6.Execute
  - N6.True -> N7.Execute
  - N6.False -> N8.Execute
data:
  - N1.Location -> N2.Source
  - N2.Destination -> N3.Source
  - N2.Destination -> N4.Source
  - N1.Rotation -> N3.Rotation
  - N1.Rotation -> N4.Rotation
  - N3.Destination -> N5.Start
  - N4.Destination -> N5.End
  - N5.Return Value -> N6.Condition
notes:
  - "Location is Vector and Rotation is Rotator. No outputs."
  - "[COURSE_LITERAL] Use the trace Boolean. Out Hit is unused. Both forward and backward helpers start from the same point 125 cm below the ledge."
```

## VERIFY

- A. Read back dependency identity and mesh-relative direction arrow placement after BeginPlay.
- A. Exercise all five state entries. Read back ABP values, collision and movement mode. Confirm only Climb zeroes movement on entry.
- A. Compare vector helpers with signed axis arithmetic and check ReverseNormal against a wall normal.
- M. Compare equivalent ledges with and without foot support 125 cm below the ledge top.
