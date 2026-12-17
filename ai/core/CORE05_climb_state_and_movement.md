# CORE05 Build climb poses and anchored movement

## META

```yaml
spec: UE5-SPEC/2.0
id: CORE05
required: true
domain: climb_state_and_movement
source_episodes: [59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 79, 87, 90]
target_engine: "UE 5.4+"
profile_mode: parameterized
```

## REQUIRES

- CORE01, CORE02, CORE03, CORE04, cmp.traversal, bpi.traversal_state, anim.slot.traversal_fullbody and the profile locomotion/rig binding.

## PROVIDES

- Climb and Main States integration, Control Rig gate, ClimbMovement, AddMovementInput, StopClimbMovement, ResetMovement, DropFromClimb, SetDropTime and movement interface.

## ASSETS_USED

- `core.anim.braced_idle`
- `core.anim.braced_move_left`
- `core.anim.braced_move_right`
- `core.anim.free_hang_idle`
- `core.anim.free_hang_move_left`
- `core.anim.free_hang_move_right`
- `core.resource.traversal_tags`
- `core.template.ia_jump`
- `core.template.ia_look`
- `core.template.ia_move`
- `core.template.imc_default`
- `core.template.mannequin_skeleton`
- `core.template.manny_foot_rig`
- `core.template.manny_simple`
- `core.template.thirdperson_character`
- `core.traversal.anim_interface`
- `core.traversal.animation_blueprint`
- `core.traversal.character_direction_actor`
- `core.traversal.component`

## SPEC

### 7. Bind the mannequin AnimGraph and climb state machines

[COURSE_LITERAL] ABP_Manny_TraversalSystem is the frame-observed binding of ${ABP_ASSET}. Preserve the existing player locomotion state machine and its cache. The template Control Rig remains the rig instance used by the node. The template rig processes the True pose only when TraversalState equals FreeRoam and IsFalling is false. Keep the climb pose available as a separate cache that Main States can consume. The named slot and FinalCache are the post-state, pre-rig composition point.

```yaml
graph: ${ABP_ASSET}.AnimGraph
purpose: Compose main state pose with montage playback and gate the template foot rig.
evidence: frame_verified
nodes:
  N1: {type: State Machine, name: Locomotion, existing: true}
  N2: {type: Save Cached Pose, name: Locomotion, existing: true}
  N3: {type: State Machine, name: Main States, existing: true}
  N4: {type: Slot, name: FullBody, group: DefaultGroup, existing: true}
  N5: {type: Save Cached Pose, name: FinalCache}
  N6: {type: Use Cached Pose, cache: FinalCache}
  N7: {type: Control Rig, existing: true, inputs: {Alpha: 1.0, Should Do IKTrace: true}}
  N8: {type: Use Cached Pose, cache: FinalCache}
  N9: {type: Get, variable: TraversalState, existing: true}
  N10: {type: Equal (Gameplay Tag), pure: true, inputs: {B: Traversal.State.FreeRoam}}
  N11: {type: Get, variable: IsFalling, existing: true}
  N12: {type: NOT Boolean, existing: true}
  N13: {type: AND Boolean}
  N14: {type: Blend Poses by bool, inputs: {True Blend Time: 0.2, False Blend Time: 0.1}}
  N15: {type: Output Pose, existing: true}
  N16: {type: State Machine, name: Climb}
  N17: {type: Save Cached Pose, name: Climb}
exec: []
data:
  - N1.Pose -> N2.Pose
  - N3.Pose -> N4.Source
  - N4.Pose -> N5.Pose
  - N6.Pose -> N7.Source
  - N7.Pose -> N14.True Pose
  - N8.Pose -> N14.False Pose
  - N9.Traversal State -> N10.A
  - N10.Return Value -> N13.A
  - N11.Is Falling -> N12.A
  - N12.Return Value -> N13.B
  - N13.Return Value -> N14.Active Value
  - N14.Pose -> N15.Result
  - N16.Pose -> N17.Pose
notes:
  - "[HOOK:TraversalFullBodySlot] Bind N4 and all traversal montage tracks together. Use the channel after Main States and before FinalCache."
  - "[HOOK:PostTraversalMontageBeforeFinalCache] The direct wire is the identity fallback until the climb IK layer is linked."
  - "[HOOK:GroundControlRig] Use the rig branch only for grounded FreeRoam."
  - "[HOOK:ClimbStateMachine] Save the Climb state machine pose in Climb."
  - "Remove the preexisting NOT wire from Should Do IKTrace. The NOT result now feeds the AND condition that selects the rigged pose."
```

Create the standalone Climb state machine with Entry directly connected to ClimbIdle. Entry has no blend or rule. Cache the machine output in Climb. The state has two Sequence Players, each with Loop Animation true, Start Position 0.0, Play Rate Basis 1.0, Play Rate 1.0, no sync group and Method Do Not Sync.

```yaml
graph: ${ABP_ASSET}.AnimGraph.Climb.ClimbIdle
purpose: Blend the style-specific loop and emit its persistent IK curve weights.
evidence: frame_verified
nodes:
  N1: {type: Sequence Player, asset: core.anim.braced_idle, inputs: {Loop Animation: true, Start Position: 0.0, Play Rate Basis: 1.0, Play Rate: 1.0}}
  N2: {type: Sequence Player, asset: core.anim.free_hang_idle, inputs: {Loop Animation: true, Start Position: 0.0, Play Rate Basis: 1.0, Play Rate: 1.0}}
  N3: {type: Modify Curve, details: {Apply Mode: Blend}, inputs: {Left Hand IK: 1.0, Right Hand IK: 1.0, Left Foot IK: 1.0, Right Foot IK: 1.0, Alpha: 1.0}}
  N4: {type: Modify Curve, details: {Apply Mode: Blend}, inputs: {Left Hand IK: 1.0, Right Hand IK: 1.0, Alpha: 1.0}}
  N5: {type: Get, variable: ClimbStyle, existing: true}
  N6: {type: Equal (Gameplay Tag), pure: true, inputs: {B: Traversal.ClimbStyle.BracedClimb}}
  N7: {type: Blend Poses by bool, inputs: {True Blend Time: 0.25, False Blend Time: 0.25}}
  N8: {type: Output Animation Pose}
exec: []
data:
  - N1.Pose -> N3.Source Pose
  - N2.Pose -> N4.Source Pose
  - N3.Pose -> N7.True Pose
  - N4.Pose -> N7.False Pose
  - N5.Climb Style -> N6.A
  - N6.Return Value -> N7.Active Value
  - N7.Pose -> N8.Result
notes:
  - "Add Curve Pin selects the registered montage curve names without spaces. Unreal displays them as Left Hand IK, Right Hand IK, Left Foot IK and Right Foot IK on these nodes."
  - "Template post-process IK is profile-owned. This unit authors traversal IK signals only. Later traversal modules consume the signals to solve hands and feet against geometry."
```

In Main States retain Entry to Locomotion and the existing Locomotion, Jump, Fall Loop and Land states plus To Falling and To Land aliases. Their pose subgraphs and rule internals are upstream dependencies. Create state alias ToClimb with Global Alias unchecked and only Locomotion checked. Create state Climb with no entered, left or fully blended event assigned. Connect the two transitions below.

| From | To | Duration (s) | Blend Logic | Mode | Automatic Rule | Rule Graph |
|---|---|---|---|---|---|---|
| Entry | ClimbIdle (Climb machine) | n/a | n/a | n/a | n/a | direct entry |
| Entry | Locomotion (Main States) | n/a | n/a | n/a | n/a | direct entry, inherited |
| To Falling | Jump | upstream | upstream | upstream | upstream | inherited |
| To Falling | Fall Loop | upstream | upstream | upstream | upstream | inherited |
| Jump | Fall Loop | upstream | upstream | upstream | upstream | inherited |
| To Land | Land | upstream | upstream | upstream | upstream | inherited |
| Land | Locomotion | upstream | upstream | upstream | upstream | two inherited rules |
| ToClimb (Locomotion only) | Climb (Main States) | unobserved | unobserved | unobserved | unobserved | ToClimb to Climb |
| Climb (Main States) | Land | unobserved | unobserved | unobserved | unobserved | Climb to Land |

Transition topology and Boolean rule wiring are frame_verified. Transition-edge Details are unobserved. Author normal new-transition settings from the target UE5.4+ profile and connect the depicted explicit Boolean rule. Keep automatic time-remaining transitions disabled for these authored tag rules and read back the edge settings after compile. Copy the rows marked upstream from the bound template ABP in the matching engine branch. Their edge Details and rules are unobserved in this unit.

```yaml
graph: ${ABP_ASSET}.AnimGraph.Main States.Climb
purpose: Output the independent Climb machine pose when the main Climb state is active.
evidence: frame_verified
nodes:
  N1: {type: Use Cached Pose, cache: Climb}
  N2: {type: Output Animation Pose}
exec: []
data:
  - N1.Pose -> N2.Result
```

```yaml
graph: ${ABP_ASSET}.AnimGraph.Main States.ToClimb to Climb
purpose: Enter Climb on the tag set by montage blend-out.
evidence: frame_verified
nodes:
  N1: {type: Get, variable: TraversalState, existing: true}
  N2: {type: Equal (Gameplay Tag), pure: true, inputs: {B: Traversal.State.Climb}}
  N3: {type: Result, inputs: {Can Enter Transition: Boolean}}
exec: []
data:
  - N1.Traversal State -> N2.A
  - N2.Return Value -> N3.Can Enter Transition
```

```yaml
graph: ${ABP_ASSET}.AnimGraph.Main States.Climb to Land
purpose: Return through Land when the component publishes FreeRoam.
evidence: frame_verified
nodes:
  N1: {type: Get, variable: TraversalState, existing: true}
  N2: {type: Equal (Gameplay Tag), pure: true, inputs: {B: Traversal.State.FreeRoam}}
  N3: {type: Result, inputs: {Can Enter Transition: Boolean}}
exec: []
data:
  - N1.Traversal State -> N2.A
  - N2.Return Value -> N3.Can Enter Transition
```

### Component declarations

[COURSE_LITERAL] Keep the owning Character's Event Graph as the template Enhanced Input adapter. Connect the existing IA_Move Axis2D event. A/D drive negative/positive X. S/W drive negative/positive Y. Preserve both calls and their order. Each call enters the component's traversal-state switch after its axis write. In Climb, this allows the two calls to evaluate Climb Movement independently during the same Triggered event. Retain the template input mapping.

| Scope | Variable | Type | Default / initialization |
|---|---|---|---|
| TraversalComponent | ForwardValue | Float | 0.0 (inferred from a newly constructed numeric member and initial set pin) |
| TraversalComponent | RightValue | Float | 0.0 |
| TraversalComponent | ClimbMoveCheckDistance | Float | 10.0 |
| Climb Movement local | LocalIndex | Integer | 0 |
| Climb Movement local | ClimbWallHitResult | Hit Result | Overwritten by wall sphere trace Out Hit each iteration |
| Climb Movement local | ClimbTopHitResult | Hit Result | Overwritten by top sphere trace Out Hit each iteration |

Distances are Unreal units. Unlabeled white exec pins use Execute and Then. Node IDs are graph-local. Reroutes and implicit numeric promotions are represented as direct edges.

```yaml
graph: BP_ThirdPersonCharacter.EventGraph
purpose: Route the standard movement input to the component and reset on action completion.
evidence: frame_verified
nodes:
  N1: {type: EnhancedInputAction IA_Move, asset: core.template.ia_move, existing: true, split_output: Action Value}
  N2: {type: Get, variable: TraversalComponent, existing: true}
  N3: {type: Add Movement Input, target_class: TraversalComponent, inputs: {Front: false}}
  N4: {type: Add Movement Input, target_class: TraversalComponent, inputs: {Front: true}}
  N5: {type: Reset Movement, target_class: TraversalComponent}
exec:
  - N1.Triggered -> N3.Execute
  - N3.Then -> N4.Execute
  - N1.Completed -> N5.Execute
data:
  - N1.Action Value X -> N3.Scale Value
  - N1.Action Value Y -> N4.Scale Value
  - N2.Traversal Component -> N3.Target
  - N2.Traversal Component -> N4.Target
  - N2.Traversal Component -> N5.Target
notes:
  - "Disconnect the original pawn movement chain from this action. The disabled chain in the course graph has no runtime role."
  - "[HOOK:RouteMovementInput] Default template movement adapter."
```

```yaml
graph: TraversalComponent.AddMovementInput
purpose: Store the supplied axis and dispatch by traversal state.
evidence: frame_verified
nodes:
  N1: {type: Function Entry, outputs: [Scale Value, Front]}
  N2: {type: Branch}
  N3: {type: Set, variable: ForwardValue}
  N4: {type: Set, variable: RightValue}
  N5: {type: Get, variable: TraversalState, existing: true}
  N6: {type: Switch on Gameplay Tag, has_default_pin: false, pin_tags: [Traversal.State.FreeRoam, Traversal.State.Climb]}
  N7: {type: Branch}
  N8: {type: Get, variable: Character, existing: true}
  N9: {type: Get Control Rotation, target_class: Pawn, split_output: Return Value}
  N10: {type: Get Forward Vector, split_input: In Rot, inputs: {In Rot X (Roll): 0.0, In Rot Y (Pitch): 0.0}}
  N11: {type: Add Movement Input, target_class: Pawn, inputs: {Force: false}}
  N12: {type: Get Control Rotation, target_class: Pawn, split_output: Return Value}
  N13: {type: Get Right Vector, split_input: In Rot, inputs: {In Rot Y (Pitch): 0.0}}
  N14: {type: Add Movement Input, target_class: Pawn, inputs: {Force: false}}
  N15: {type: Get, variable: AnimInstance, existing: true}
  N16: {type: Is Any Montage Playing}
  N17: {type: Branch}
  N18: {type: Stop Climb Movement, inputs: {Target: self}}
  N19: {type: Climb Movement, inputs: {Target: self}}
exec:
  - N1.Then -> N2.Execute
  - N2.True -> N3.Execute
  - N2.False -> N4.Execute
  - N3.Then -> N6.Execute
  - N4.Then -> N6.Execute
  - N6.Traversal.State.FreeRoam -> N7.Execute
  - N7.True -> N11.Execute
  - N7.False -> N14.Execute
  - N6.Traversal.State.Climb -> N17.Execute
  - N17.True -> N18.Execute
  - N17.False -> N19.Execute
data:
  - N1.Front -> N2.Condition
  - N1.Scale Value -> N3.Forward Value
  - N1.Scale Value -> N4.Right Value
  - N5.Traversal State -> N6.Selection
  - N1.Front -> N7.Condition
  - N8.Character -> N9.Target
  - N8.Character -> N11.Target
  - N8.Character -> N12.Target
  - N8.Character -> N14.Target
  - N9.Return Value Z (Yaw) -> N10.In Rot Z (Yaw)
  - N10.Return Value -> N11.World Direction
  - N1.Scale Value -> N11.Scale Value
  - N12.Return Value X (Roll) -> N13.In Rot X (Roll)
  - N12.Return Value Z (Yaw) -> N13.In Rot Z (Yaw)
  - N13.Return Value -> N14.World Direction
  - N1.Scale Value -> N14.Scale Value
  - N15.Anim Instance -> N16.Target
  - N16.Return Value -> N17.Condition
notes:
  - "Function-input getters for Front and Scale Value refer to the entry's values."
```

```yaml
graph: TraversalComponent.StopClimbMovement
purpose: Stop the movement component and publish the idle direction.
evidence: frame_verified
nodes:
  N1: {type: Function Entry}
  N2: {type: Get, variable: CharacterMovement, existing: true}
  N3: {type: Stop Movement Immediately}
  N4: {type: Set Climb Direction, existing: true, inputs: {Target: self, New Climb Direction: Traversal.Direction.NoDirection}}
exec:
  - N1.Then -> N3.Execute
  - N3.Then -> N4.Execute
data:
  - N2.Character Movement -> N3.Target
```

```yaml
graph: TraversalComponent.ResetMovement
purpose: Clear both stored input axes and return the climb direction to idle.
evidence: frame_verified
nodes:
  N1: {type: Function Entry}
  N2: {type: Set, variable: ForwardValue, inputs: {Forward Value: 0.0}}
  N3: {type: Set, variable: RightValue, inputs: {Right Value: 0.0}}
  N4: {type: Set Climb Direction, existing: true, inputs: {Target: self, New Climb Direction: Traversal.Direction.NoDirection}}
exec:
  - N1.Then -> N2.Execute
  - N2.Then -> N3.Execute
  - N3.Then -> N4.Execute
data: []
```

### Climb Movement

[COURSE_LITERAL] Keep the nested loops and Sequence nodes in one function. The outer and inner break targets belong to their own For Loop with Break macro instances. The top probe tests progressively higher starts. A successful top hit breaks both scans before the clearance checks. The last wall-miss comparison has its Stop call on False, as drawn in the course. Preserve that behavior for reproduction, including the possibility of subsequent loop iterations after a Stop call. The first wall probe's Initial Overlap True pin is unused. CornerMove suppresses this shimmy path.

The side caller advances on Obstacle Hit False. Side check itself stops and returns True only if every probe blocks up through index 5. A clear probe terminates that scan and returns False. On clearance success, set the position and then update climb style for the next evaluation.

```yaml
graph: TraversalComponent.ClimbMovement
purpose: Probe the neighboring wall and ledge, validate clearance, and apply the slide along the ledge.
evidence: frame_verified
nodes:
  N1: {type: Function Entry}
  N2: {type: Get, variable: TraversalAction, existing: true}
  N3: {type: Not Equal (Gameplay Tag), inputs: {B: Traversal.Action.CornerMove}}
  N4: {type: Branch}
  N5: {type: Get, variable: RightValue}
  N6: {type: Abs}
  N7: {type: Greater, inputs: {B: 0.7}}
  N8: {type: Branch}
  N9: {type: Stop Climb Movement, inputs: {Target: self}}
  N10: {type: Greater, inputs: {B: 0.0}}
  N11: {type: Select, inputs: {"False": Traversal.Direction.Left, "True": Traversal.Direction.Right}}
  N12: {type: Set Climb Direction, existing: true, inputs: {Target: self}}
  N13: {type: For Loop with Break, inputs: {First Index: 0, Last Index: 2}}
  N14: {type: Set, variable: LocalIndex}
  N15: {type: Get, variable: CharacterDirectionActor, existing: true}
  N16: {type: Get, variable: Arrow, existing: true}
  N17: {type: Get World Location}
  N18: {type: Get World Rotation}
  N19: {type: Get, variable: ClimbMoveCheckDistance}
  N20: {type: Multiply}
  N21: {type: Vector Move Right, existing: true}
  N22: {type: Multiply, inputs: {B: 10}}
  N23: {type: Vector Move Down, existing: true}
  N24: {type: Vector Move Forward, existing: true, inputs: {Move Value: 60.0}}
  N25: {type: Sphere Trace By Channel, inputs: {Radius: 5.0, Trace Channel: Visibility, Trace Complex: false, Actors to Ignore: [], Draw Debug Type: None, Ignore Self: true}}
  N26: {type: Set, variable: ClimbWallHitResult}
  N27: {type: Break Hit Result}
  N28: {type: Branch}
  N29: {type: Branch}
  N30: {type: Reverse Normal, existing: true}
  N31: {type: Set, variable: WallRotation, existing: true}
  N32: {type: Get, variable: LocalIndex}
  N33: {type: Equal (Integer), inputs: {B: 2}}
  N34: {type: Branch}
  N35: {type: Stop Climb Movement, inputs: {Target: self}}
  N36: {type: For Loop with Break, inputs: {First Index: 0, Last Index: 6}}
  N37: {type: Get, variable: ClimbWallHitResult}
  N38: {type: Break Hit Result}
  N39: {type: Get, variable: WallRotation, existing: true}
  N40: {type: Vector Move Forward, existing: true, inputs: {Move Value: 2.0}}
  N41: {type: Vector Move Up, existing: true, inputs: {Move Value: 5.0}}
  N42: {type: Multiply, inputs: {B: 5}}
  N43: {type: Vector Move Up, existing: true}
  N44: {type: Vector Move Down, existing: true, inputs: {Move Value: 100.0}}
  N45: {type: Sphere Trace By Channel, inputs: {Radius: 2.5, Trace Channel: Visibility, Trace Complex: false, Actors to Ignore: [], Draw Debug Type: None, Ignore Self: true}}
  N46: {type: Set, variable: ClimbTopHitResult}
  N47: {type: Break Hit Result}
  N48: {type: Branch}
  N49: {type: Equal (Integer), inputs: {B: 2}}
  N50: {type: Equal (Integer), inputs: {B: 6}}
  N51: {type: AND Boolean}
  N52: {type: Branch}
  N53: {type: Stop Climb Movement, inputs: {Target: self}}
  N54: {type: Sequence}
  N55: {type: Branch}
  N56: {type: Stop Climb Movement, inputs: {Target: self}}
  N57: {type: Sequence}
  N58: {type: Get, variable: ClimbTopHitResult}
  N59: {type: Break Hit Result}
  N60: {type: Climb Check for Sides, inputs: {Target: self}}
  N61: {type: Branch}
  N62: {type: Validate Climb Movement Surface, pure: true}
  N63: {type: Branch}
  N64: {type: Stop Climb Movement, inputs: {Target: self}}
  N65: {type: Get, variable: ClimbStyle, existing: true}
  N66: {type: Climb Style Values, existing: true, inputs: {Braced: 35.0, Free Hang: 7.0}}
  N67: {type: Vector Move Backward, existing: true, split_output: Destination}
  N68: {type: Break Vector}
  N69: {type: Set New Climb Position, split_input: New Location, inputs: {Target: self}}
  N70: {type: Decide Climb Style, existing: true, inputs: {Target: self}}
exec:
  - N1.Then -> N4.Execute
  - N4.True -> N8.Execute
  - N8.False -> N9.Execute
  - N8.True -> N12.Execute
  - N12.Then -> N13.Execute
  - N13.Loop Body -> N14.Execute
  - N14.Then -> N25.Execute
  - N25.Then -> N26.Execute
  - N26.Then -> N28.Execute
  - N28.False -> N29.Execute
  - N29.True -> N31.Execute
  - N29.False -> N34.Execute
  - N34.False -> N35.Execute
  - N31.Then -> N36.Execute
  - N36.Loop Body -> N45.Execute
  - N45.Then -> N46.Execute
  - N46.Then -> N48.Execute
  - N48.True -> N52.Execute
  - N52.True -> N53.Execute
  - N48.False -> N54.Execute
  - N54.Then 0 -> N36.Break
  - N54.Then 1 -> N55.Execute
  - N55.False -> N56.Execute
  - N55.True -> N57.Execute
  - N57.Then 0 -> N13.Break
  - N57.Then 1 -> N60.Execute
  - N60.Then -> N61.Execute
  - N61.False -> N63.Execute
  - N63.False -> N64.Execute
  - N63.True -> N69.Execute
  - N69.Then -> N70.Execute
data:
  - N2.Traversal Action -> N3.A
  - N3.Return Value -> N4.Condition
  - N5.Right Value -> N6.A
  - N6.Return Value -> N7.A
  - N7.Return Value -> N8.Condition
  - N5.Right Value -> N10.A
  - N10.Return Value -> N11.Index
  - N11.Return Value -> N12.New Climb Direction
  - N13.Index -> N14.Local Index
  - N15.Character Direction Actor -> N16.Target
  - N16.Arrow -> N17.Target
  - N16.Arrow -> N18.Target
  - N19.Climb Move Check Distance -> N20.A
  - N5.Right Value -> N20.B
  - N20.Return Value -> N21.Move Value
  - N17.Return Value -> N21.Source
  - N18.Return Value -> N21.Rotator
  - N13.Index -> N22.A
  - N22.Return Value -> N23.Move Value
  - N21.Destination -> N23.Source
  - N23.Destination -> N24.Source
  - N18.Return Value -> N24.Rotation
  - N23.Destination -> N25.Start
  - N24.Destination -> N25.End
  - N25.Out Hit -> N26.Climb Wall Hit Result
  - N26.Climb Wall Hit Result -> N27.Hit
  - N27.Initial Overlap -> N28.Condition
  - N27.Blocking Hit -> N29.Condition
  - N27.Impact Normal -> N30.Normal
  - N30.Reversed Normal -> N31.Wall Rotation
  - N32.Local Index -> N33.A
  - N33.Return Value -> N34.Condition
  - N37.Climb Wall Hit Result -> N38.Hit
  - N38.Impact Point -> N40.Source
  - N39.Wall Rotation -> N40.Rotation
  - N40.Destination -> N41.Source
  - N36.Index -> N42.A
  - N42.Return Value -> N43.Move Value
  - N41.Destination -> N43.Source
  - N43.Destination -> N44.Source
  - N43.Destination -> N45.Start
  - N44.Destination -> N45.End
  - N45.Out Hit -> N46.Climb Top Hit Result
  - N46.Climb Top Hit Result -> N47.Hit
  - N47.Initial Overlap -> N48.Condition
  - N32.Local Index -> N49.A
  - N36.Index -> N50.A
  - N49.Return Value -> N51.A
  - N50.Return Value -> N51.B
  - N51.Return Value -> N52.Condition
  - N47.Blocking Hit -> N55.Condition
  - N58.Climb Top Hit Result -> N59.Hit
  - N59.Impact Point -> N60.Impact Point
  - N60.Obstacle Hit -> N61.Condition
  - N38.Impact Point -> N62.Movement Impact Location
  - N62.Can Climb Move -> N63.Condition
  - N65.Climb Style -> N66.Climb Style
  - N66.Return Value -> N67.Move Value
  - N38.Impact Point -> N67.Source
  - N39.Wall Rotation -> N67.Rotation
  - N67.Destination X -> N69.New Location X
  - N67.Destination Y -> N69.New Location Y
  - N59.Impact Point -> N68.In Vec
  - N68.Z -> N69.New Location Z
  - N39.Wall Rotation -> N69.New Rotation
  - N59.Impact Point -> N70.Location
  - N39.Wall Rotation -> N70.Rotation
notes:
  - "Duplicate variable getters or Break Hit Result nodes for the same stored value may be represented once in this graph."
  - "The style-specific backward offset is the UE 5.4+ course revision. The top impact supplies height and the next climb style check."
  - "Leave Advanced trace colors and draw time at the newly placed node defaults. Evidence for their exact values is unobserved."
```

```yaml
graph: TraversalComponent.ClimbCheckForSides
purpose: Check for lateral clearance above the accepted ledge top.
evidence: frame_verified
nodes:
  N1: {type: Function Entry, outputs: [Impact Point]}
  N2: {type: For Loop with Break, inputs: {First Index: 0, Last Index: 5}}
  N3: {type: Vector Move Up, existing: true, inputs: {Move Value: 2.0}}
  N4: {type: Multiply, inputs: {B: 5}}
  N5: {type: Vector Move Up, existing: true}
  N6: {type: Get, variable: RightValue}
  N7: {type: Multiply, inputs: {B: 15.0}}
  N8: {type: Get, variable: WallRotation, existing: true}
  N9: {type: Vector Move Right, existing: true}
  N10: {type: Line Trace By Channel, inputs: {Trace Channel: Visibility, Trace Complex: false, Actors to Ignore: [], Draw Debug Type: None, Ignore Self: true}}
  N11: {type: Branch}
  N12: {type: Equal (Integer), inputs: {B: 5}}
  N13: {type: Branch}
  N14: {type: Stop Climb Movement, inputs: {Target: self}}
  N15: {type: Return Node, inputs: {Obstacle Hit: true}}
  N16: {type: Sequence}
  N17: {type: Return Node, inputs: {Obstacle Hit: false}}
exec:
  - N1.Then -> N2.Execute
  - N2.Loop Body -> N10.Execute
  - N10.Then -> N11.Execute
  - N11.True -> N13.Execute
  - N13.True -> N14.Execute
  - N14.Then -> N15.Execute
  - N11.False -> N16.Execute
  - N16.Then 0 -> N2.Break
  - N16.Then 1 -> N17.Execute
data:
  - N1.Impact Point -> N3.Source
  - N2.Index -> N4.A
  - N3.Destination -> N5.Source
  - N4.Return Value -> N5.Move Value
  - N5.Destination -> N9.Source
  - N6.Right Value -> N7.A
  - N7.Return Value -> N9.Move Value
  - N8.Wall Rotation -> N9.Rotator
  - N5.Destination -> N10.Start
  - N9.Destination -> N10.End
  - N10.Return Value -> N11.Condition
  - N2.Index -> N12.A
  - N12.Return Value -> N13.Condition
```

```yaml
graph: TraversalComponent.ValidateClimbMovementSurface
purpose: Return true when the candidate surface has body clearance.
evidence: frame_verified
nodes:
  N1: {type: Function Entry, outputs: [Movement Impact Location]}
  N2: {type: Get, variable: RightValue}
  N3: {type: Multiply, inputs: {B: 13.0}}
  N4: {type: Get, variable: CharacterDirectionActor, existing: true}
  N5: {type: Get, variable: Arrow, existing: true}
  N6: {type: Get World Rotation}
  N7: {type: Vector Move Right, existing: true}
  N8: {type: Vector Move Down, existing: true, inputs: {Move Value: 90.0}}
  N9: {type: Vector Move Backward, existing: true, inputs: {Move Value: 40.0}}
  N10: {type: Vector Move Backward, existing: true, inputs: {Move Value: 25.0}}
  N11: {type: Capsule Trace By Channel, inputs: {Radius: 5.0, Half Height: 82.0, Trace Channel: Visibility, Trace Complex: false, Actors to Ignore: [], Draw Debug Type: None, Ignore Self: true}}
  N12: {type: NOT Boolean}
  N13: {type: Return Node}
exec:
  - N1.Then -> N11.Execute
  - N11.Then -> N13.Execute
data:
  - N1.Movement Impact Location -> N7.Source
  - N2.Right Value -> N3.A
  - N3.Return Value -> N7.Move Value
  - N4.Character Direction Actor -> N5.Target
  - N5.Arrow -> N6.Target
  - N6.Return Value -> N7.Rotator
  - N6.Return Value -> N9.Rotation
  - N6.Return Value -> N10.Rotation
  - N7.Destination -> N8.Source
  - N8.Destination -> N9.Source
  - N8.Destination -> N10.Source
  - N9.Destination -> N11.Start
  - N10.Destination -> N11.End
  - N11.Return Value -> N12.A
  - N12.Return Value -> N13.Can Climb Move
notes:
  - "Enable Pure on the public function. The entry, trace and return retain their internal execution pins. The caller sees only Movement Impact Location and Can Climb Move."
```

```yaml
graph: TraversalComponent.SetNewClimbPosition
purpose: Interpolate position on three axes and apply the supplied wall rotation.
evidence: frame_verified
nodes:
  N1: {type: Function Entry, outputs: [New Location, New Rotation], split_output: New Location}
  N2: {type: Get, variable: Character, existing: true}
  N3: {type: Get Actor Location, split_output: Return Value}
  N4: {type: Get World Delta Seconds}
  N5: {type: Get, variable: ClimbStyle, existing: true}
  N6: {type: Climb Style Values, existing: true, inputs: {Braced: 107.0, Free Hang: 115.0}}
  N7: {type: Climb Style Values, existing: true, inputs: {Braced: 2.7, Free Hang: 1.8}}
  N8: {type: Subtract}
  N9: {type: FInterp To, inputs: {Interp Speed: 2.0}}
  N10: {type: FInterp To, inputs: {Interp Speed: 2.0}}
  N11: {type: FInterp To}
  N12: {type: Make Vector}
  N13: {type: Set Actor Location And Rotation, inputs: {Sweep: false, Teleport: false}}
  N14: {type: Return Node}
exec:
  - N1.Then -> N13.Execute
  - N13.Then -> N14.Execute
data:
  - N2.Character -> N3.Target
  - N3.Return Value X -> N9.Current
  - N3.Return Value Y -> N10.Current
  - N3.Return Value Z -> N11.Current
  - N4.Return Value -> N9.Delta Time
  - N4.Return Value -> N10.Delta Time
  - N4.Return Value -> N11.Delta Time
  - N1.New Location X -> N9.Target
  - N1.New Location Y -> N10.Target
  - N1.New Location Z -> N8.A
  - N5.Climb Style -> N6.Climb Style
  - N5.Climb Style -> N7.Climb Style
  - N6.Return Value -> N8.B
  - N8.Return Value -> N11.Target
  - N7.Return Value -> N11.Interp Speed
  - N9.Return Value -> N12.X
  - N10.Return Value -> N12.Y
  - N11.Return Value -> N12.Z
  - N2.Character -> N13.Target
  - N12.Return Value -> N13.New Location
  - N1.New Rotation -> N13.New Rotation
notes:
  - "The course uses three equivalent Get World Delta Seconds getters, represented once."
  - "The Z interpolation follows ledge height changes during horizontal travel. Vertical traversal input is not a shimmy action in this unit."
```

### Climb state machine

Extend the existing machine named Climb. Entry points to ClimbIdle. ClimbIdle uses the braced/free-hang idle pose graph above. Both move states select pose by ClimbStyle and can transition directly to the opposite move state. Use the rule tables below with the existing ClimbDirection tag, whose ABP default is Traversal.Direction.NoDirection.

Duration, blend logic, blend mode, and Automatic Rule Based on Sequence Player in State are unobserved on the six transition arrows. Leave all four properties at new transition defaults of the target engine, then record their values from the transition Details panel. The observed 0.25-second values apply to the pose blend inside the states.

| From | To | Duration (s) | Blend Logic | Mode | Automatic Rule | Rule Graph |
|---|---|---|---|---|---|---|
| Entry | ClimbIdle | n/a | n/a | n/a | n/a | Direct entry |
| ClimbIdle | ClimbMoveRight | unobserved | unobserved | unobserved | unobserved | ClimbIdleToClimbMoveRight |
| ClimbMoveRight | ClimbIdle | unobserved | unobserved | unobserved | unobserved | ClimbMoveRightToClimbIdle |
| ClimbIdle | ClimbMoveLeft | unobserved | unobserved | unobserved | unobserved | ClimbIdleToClimbMoveLeft |
| ClimbMoveLeft | ClimbIdle | unobserved | unobserved | unobserved | unobserved | ClimbMoveLeftToClimbIdle |
| ClimbMoveLeft | ClimbMoveRight | unobserved | unobserved | unobserved | unobserved | ClimbMoveLeftToClimbMoveRight |
| ClimbMoveRight | ClimbMoveLeft | unobserved | unobserved | unobserved | unobserved | ClimbMoveRightToClimbMoveLeft |

```yaml
graph: ${ABP_ASSET}.AnimGraph.Climb.ClimbIdleToClimbMoveRight
purpose: Permit the transition on exact direction tag equality.
evidence: frame_verified
nodes:
  N1: {type: Get, variable: ClimbDirection, existing: true}
  N2: {type: Equal (Gameplay Tag), inputs: {B: Traversal.Direction.Right}}
  N3: {type: Result}
exec: []
data:
  - N1.Climb Direction -> N2.A
  - N2.Return Value -> N3.Can Enter Transition
```

```yaml
graph: ${ABP_ASSET}.AnimGraph.Climb.ClimbMoveRightToClimbIdle
purpose: Permit the transition on exact direction tag equality.
evidence: frame_verified
nodes:
  N1: {type: Get, variable: ClimbDirection, existing: true}
  N2: {type: Equal (Gameplay Tag), inputs: {B: Traversal.Direction.NoDirection}}
  N3: {type: Result}
exec: []
data:
  - N1.Climb Direction -> N2.A
  - N2.Return Value -> N3.Can Enter Transition
```

```yaml
graph: ${ABP_ASSET}.AnimGraph.Climb.ClimbIdleToClimbMoveLeft
purpose: Permit the transition on exact direction tag equality.
evidence: frame_verified
nodes:
  N1: {type: Get, variable: ClimbDirection, existing: true}
  N2: {type: Equal (Gameplay Tag), inputs: {B: Traversal.Direction.Left}}
  N3: {type: Result}
exec: []
data:
  - N1.Climb Direction -> N2.A
  - N2.Return Value -> N3.Can Enter Transition
```

```yaml
graph: ${ABP_ASSET}.AnimGraph.Climb.ClimbMoveLeftToClimbIdle
purpose: Permit the transition on exact direction tag equality.
evidence: frame_verified
nodes:
  N1: {type: Get, variable: ClimbDirection, existing: true}
  N2: {type: Equal (Gameplay Tag), inputs: {B: Traversal.Direction.NoDirection}}
  N3: {type: Result}
exec: []
data:
  - N1.Climb Direction -> N2.A
  - N2.Return Value -> N3.Can Enter Transition
```

```yaml
graph: ${ABP_ASSET}.AnimGraph.Climb.ClimbMoveLeftToClimbMoveRight
purpose: Permit the transition on exact direction tag equality.
evidence: frame_verified
nodes:
  N1: {type: Get, variable: ClimbDirection, existing: true}
  N2: {type: Equal (Gameplay Tag), inputs: {B: Traversal.Direction.Right}}
  N3: {type: Result}
exec: []
data:
  - N1.Climb Direction -> N2.A
  - N2.Return Value -> N3.Can Enter Transition
```

```yaml
graph: ${ABP_ASSET}.AnimGraph.Climb.ClimbMoveRightToClimbMoveLeft
purpose: Permit the transition on exact direction tag equality.
evidence: frame_verified
nodes:
  N1: {type: Get, variable: ClimbDirection, existing: true}
  N2: {type: Equal (Gameplay Tag), inputs: {B: Traversal.Direction.Left}}
  N3: {type: Result}
exec: []
data:
  - N1.Climb Direction -> N2.A
  - N2.Return Value -> N3.Can Enter Transition
```

All four new Sequence Players loop, start at 0.0 and use Play Rate Basis 1.0 and Play Rate 1.0. Group Name is None, Group Role is Can be Leader, Method is Do Not Sync. Use the registered curve IDs LeftHandIK, RightHandIK, LeftFootIK and RightFootIK, which UE displays with spaces on Modify Curve. Copy the two Modify Curve nodes from ClimbIdle to retain their settings. The free-hang node authors the hand curves only.



```yaml
graph: ${ABP_ASSET}.AnimGraph.Climb.ClimbMoveLeft
purpose: Select a braced or free-hang pose and supply the matching IK weights.
evidence: frame_verified
nodes:
  N1: {type: Sequence Player, asset: core.anim.braced_move_left, inputs: {Loop Animation: true, Start Position: 0.0, Play Rate Basis: 1.0, Play Rate: 1.0}}
  N2: {type: Sequence Player, asset: core.anim.free_hang_move_left, inputs: {Loop Animation: true, Start Position: 0.0, Play Rate Basis: 1.0, Play Rate: 1.0}}
  N3: {type: Modify Curve, details: {Apply Mode: Blend}, inputs: {Left Hand IK: 1.0, Right Hand IK: 1.0, Left Foot IK: 1.0, Right Foot IK: 1.0, Alpha: 1.0}}
  N4: {type: Modify Curve, details: {Apply Mode: Blend}, inputs: {Left Hand IK: 1.0, Right Hand IK: 1.0, Alpha: 1.0}}
  N5: {type: Get, variable: ClimbStyle, existing: true}
  N6: {type: Equal (Gameplay Tag), inputs: {B: Traversal.ClimbStyle.BracedClimb}}
  N7: {type: Blend Poses by bool, details: {Transition Type: Standard Blend, Mode: Linear, Custom Blend Curve: None, Blend Profile: None}, inputs: {True Blend Time: 0.25, False Blend Time: 0.25}}
  N8: {type: Output Animation Pose}
exec: []
data:
  - N1.Pose -> N3.Source Pose
  - N2.Pose -> N4.Source Pose
  - N3.Pose -> N7.True Pose
  - N4.Pose -> N7.False Pose
  - N5.Climb Style -> N6.A
  - N6.Return Value -> N7.Active Value
  - N7.Pose -> N8.Result
```

```yaml
graph: ${ABP_ASSET}.AnimGraph.Climb.ClimbMoveRight
purpose: Select a braced or free-hang pose and supply the matching IK weights.
evidence: frame_verified
nodes:
  N1: {type: Sequence Player, asset: core.anim.braced_move_right, inputs: {Loop Animation: true, Start Position: 0.0, Play Rate Basis: 1.0, Play Rate: 1.0}}
  N2: {type: Sequence Player, asset: core.anim.free_hang_move_right, inputs: {Loop Animation: true, Start Position: 0.0, Play Rate Basis: 1.0, Play Rate: 1.0}}
  N3: {type: Modify Curve, details: {Apply Mode: Blend}, inputs: {Left Hand IK: 1.0, Right Hand IK: 1.0, Left Foot IK: 1.0, Right Foot IK: 1.0, Alpha: 1.0}}
  N4: {type: Modify Curve, details: {Apply Mode: Blend}, inputs: {Left Hand IK: 1.0, Right Hand IK: 1.0, Alpha: 1.0}}
  N5: {type: Get, variable: ClimbStyle, existing: true}
  N6: {type: Equal (Gameplay Tag), inputs: {B: Traversal.ClimbStyle.BracedClimb}}
  N7: {type: Blend Poses by bool, details: {Transition Type: Standard Blend, Mode: Linear, Custom Blend Curve: None, Blend Profile: None}, inputs: {True Blend Time: 0.25, False Blend Time: 0.25}}
  N8: {type: Output Animation Pose}
exec: []
data:
  - N1.Pose -> N3.Source Pose
  - N2.Pose -> N4.Source Pose
  - N3.Pose -> N7.True Pose
  - N4.Pose -> N7.False Pose
  - N5.Climb Style -> N6.A
  - N6.Return Value -> N7.Active Value
  - N7.Pose -> N8.Result
```

### Release from climb and suspend automatic wall reacquisition

Create component Boolean `IsDropping` (display `Is Dropping`). Initialize it to false (evidence: inferred from the new Boolean and the requirement that Tick may trigger before the first drop). Keep the drop entry public for the character adapter. 079 00:30-02:35.

```yaml
graph: TraversalComponent.DropFromClimb
purpose: Release a hanging character and suppress automatic reattachment until the timer fires.
evidence: frame_verified
nodes:
  N1: {type: Function Entry}
  N2: {type: Get InLand, existing: true}
  N3: {type: Branch}
  N4: {type: Get TraversalState, existing: true}
  N5: {type: Equal (Gameplay Tag), inputs: {B: Traversal.State.Climb}}
  N6: {type: Branch}
  N7: {type: Set Traversal State, inputs: {Target: self, New Traversal State: Traversal.State.FreeRoam}}
  N8: {type: Set IsDropping, inputs: {Is Dropping: true}}
  N9: {type: Set Timer by Function Name, inputs: {Object: self, Function Name: SetDropTime, Time: 0.5, Looping: false, Initial Start Delay: 0.0, Initial Start Delay Variance: 0.0}}
exec:
  - N1.Then -> N3.Execute
  - N3.False -> N6.Execute
  - N6.True -> N7.Execute
  - N7.Then -> N8.Execute
  - N8.Then -> N9.Execute
data:
  - N2.In Land -> N3.Condition
  - N4.Traversal State -> N5.A
  - N5.Return Value -> N6.Condition
notes:
  - "N3.True and N6.False end without side effects. The existing state setter owns release from climb."
```

```yaml
graph: TraversalComponent.SetDropTime
purpose: Clear the drop lock when the one-shot timer completes.
evidence: frame_verified
nodes:
  N1: {type: Function Entry}
  N2: {type: Set IsDropping, inputs: {Is Dropping: false}}
exec:
  - N1.Then -> N2.Execute
data: []
```

Drop is exposed to the Enhanced Input host through [HOOK:RouteDropInput]. Preserve the one-shot 0.5-second automatic reacquisition lock.

### Adjust the template camera anchor

In `BP_ThirdPersonCharacter`, select `CameraBoom` beneath Capsule Component. In Details > Transform > Location, set relative Z to 150.0 cm (087 00:29.7, `frame_verified`). X and Y are 0.0. The boom retains arm length 400, socket and target offset (0,0,0), collision test checked, Probe Size 12.0, Probe Channel Camera, and Use Pawn Control Rotation checked. For composition mount the camera adapter on the owner character and keep the component's gameplay API independent of this camera presentation setting.

Set runtime wall and top movement sweeps and the movement clearance capsule to Draw Debug Type None. The Braced pushback in ClimbMovement is 35 cm on UE 5.4+ [067].

## VERIFY

- A. Check Entry and all six directional transitions, the two Main States traversal rules, the one FullBody slot, and the grounded FreeRoam AND gate.
- A. Read back ClimbMovement Braced and Free Hang horizontal clearances at 35 and 7 cm. Verify CameraBoom relative Z 150 on the template host.
- M. While hanging, shimmy both ways and reverse without stopping. Release input and confirm direction and movement reset. A side blocker or missing top must stop movement safely.
- M. Drop while hanging. Confirm FreeRoam and no automatic catch in the ensuing 0.5-second window.
