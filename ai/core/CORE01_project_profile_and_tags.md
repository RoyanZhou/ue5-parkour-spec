# CORE01 Bind the template profile and register tags

## META

```yaml
spec: UE5-SPEC/2.0
id: CORE01
required: true
domain: project_profile_and_tags
source_episodes: [34, 35, 36, 100]
target_engine: "UE 5.4+"
profile_mode: parameterized
```

## REQUIRES

- UE 5.4+ Third Person Blueprint template and PROFILE_DEFAULT from the execution protocol.

## PROVIDES

- Manny target mesh and skeleton, TraversalComponent shell, MotionWarping host component, DT_GameplayTags_TraversalSystem and the four base I_Traversal_ABP message receivers.

## ASSETS_USED

- `core.resource.traversal_tags`
- `core.template.abp_manny`
- `core.template.mannequin_skeleton`
- `core.template.manny_simple`
- `core.template.thirdperson_character`
- `core.traversal.anim_interface`
- `core.traversal.animation_blueprint`
- `core.traversal.component`

## SPEC

### 1. Project and profile

1. Create `TraversalSystem` from Games > Third Person with Blueprint, Desktop and Maximum selected, Starter Content and Raytracing unchecked (ep034 00:26, `frame_verified`). On a newer template use the standard variant if the wizard offers variants.
2. Create `/Game/TraversalSystem/AnimationBlueprints` and `/Game/TraversalSystem/Components`. Duplicate the template `ABP_Manny`, rename the duplicate `ABP_Manny_TraversalSystem` and move it to the first directory. Use the duplicate as `${ABP_ASSET}`. Set Preview Mesh to `${SKEL_MESH}` in Preview Scene Settings and apply it to the asset. Preserve the duplicate's native mannequin locomotion and target skeleton (ep034 02:27-03:01, `frame_verified`).
3. In `BP_ThirdPersonCharacter` set Mesh Animation Mode to `Use Animation Blueprint`, Anim Class to the generated class of `${ABP_ASSET}` and Skeletal Mesh Asset to `${SKEL_MESH}`. The template mesh relative location is `(0,0,-89)`, Roll/Pitch/Yaw `(0,0,270)`, scale `(1,1,1)`. The Manny mesh supplies `MI_Manny_01` and `MI_Manny_02` (ep034 03:14-03:43, `frame_verified`).
4. Enable Animation Warping and Motion Warping and restart the editor if requested. Add the Motion Warping component named `MotionWarping` to `BP_ThirdPersonCharacter`. Create `/Game/TraversalSystem/Components/TraversalComponent` with parent Actor Component and add it to the Character as `TraversalComponent` (ep034 04:08-05:44, `frame_verified`). Both are actor-level components. The template capsule remains the scene root, with Mesh, Arrow Component and CameraBoom under it and FollowCamera under CameraBoom.

### Register the traversal namespace

Create /Game/TraversalSystem/DataTables/DT_GameplayTags_TraversalSystem with the GameplayTagTableRow row structure. Leave Dev Comment empty on each row. Add the table to Project Settings > Gameplay Tags > Gameplay Tag Table List so the editor persists the setting in Config/DefaultGameplayTags.ini.

| Row Name | Tag |
|---|---|
| `NewRow` | `Traversal.State.FreeRoam` |
| `NewRow_0` | `Traversal.State.ReadyToClimb` |
| `NewRow_1` | `Traversal.State.Climb` |
| `NewRow_2` | `Traversal.State.Mantle` |
| `NewRow_3` | `Traversal.State.Vault` |
| `NewRow_4` | `Traversal.Action.NoAction` |
| `NewRow_5` | `Traversal.Action.BracedClimb` |
| `NewRow_6` | `Traversal.Action.BracedClimb.FallingClimb` |
| `NewRow_7` | `Traversal.Action.BracedClimb.ClimbUp` |
| `NewRow_8` | `Traversal.Action.BracedClimb.HopUp` |
| `NewRow_9` | `Traversal.Action.BracedClimb.HopLeft` |
| `NewRow_10` | `Traversal.Action.BracedClimb.HopRight` |
| `NewRow_11` | `Traversal.Action.BracedClimb.HopLeftUp` |
| `NewRow_12` | `Traversal.Action.BracedClimb.HopRightUp` |
| `NewRow_13` | `Traversal.Action.BracedClimb.HopDown` |
| `NewRow_14` | `Traversal.Action.FreeHang` |
| `NewRow_15` | `Traversal.Action.FreeHang.FallingClimb` |
| `NewRow_16` | `Traversal.Action.FreeHang.ClimbUp` |
| `NewRow_17` | `Traversal.Action.FreeHang.HopLeft` |
| `NewRow_18` | `Traversal.Action.FreeHang.HopRight` |
| `NewRow_19` | `Traversal.Action.FreeHang.HopDown` |
| `NewRow_20` | `Traversal.Action.CornerMove` |
| `NewRow_21` | `Traversal.Action.Mantle` |
| `NewRow_22` | `Traversal.Action.Vault` |
| `NewRow_23` | `Traversal.Direction.NoDirection` |
| `NewRow_24` | `Traversal.Direction.Left` |
| `NewRow_25` | `Traversal.Direction.Right` |
| `NewRow_26` | `Traversal.Direction.Forward` |
| `NewRow_27` | `Traversal.Direction.Backward` |
| `NewRow_28` | `Traversal.Direction.ForwardLeft` |
| `NewRow_29` | `Traversal.Direction.ForwardRight` |
| `NewRow_30` | `Traversal.Direction.BackwardLeft` |
| `NewRow_31` | `Traversal.Direction.BackwardRight` |
| `NewRow_32` | `Traversal.ClimbStyle.BracedClimb` |
| `NewRow_33` | `Traversal.ClimbStyle.FreeHang` |

Evidence frame_verified in 035 and 100. Use exact tag comparisons for state, action, style and direction.

### 3. Interface and animation receiver

Create `/Game/TraversalSystem/Interfaces/I_Traversal_ABP` as a Blueprint Interface. Define four signatures in ep036 order. Each input is a Gameplay Tag. Each output is `ReturnValue` (displayed `Return Value`), Boolean. Add the interface to `${ABP_ASSET}` via Class Settings > Interfaces > Implemented Interfaces. Implement each as a function graph.

| Signature | Input identifier | Variable and default on the Anim Instance |
|---|---|---|
| `SetTraversalState` | `NewTraversalState` | `TraversalState = Traversal.State.FreeRoam` |
| `SetTraversalAction` | `NewTraversalAction` | `TraversalAction = Traversal.Action.NoAction` |
| `SetClimbStyle` | `NewClimbStyle` | `ClimbStyle = Traversal.ClimbStyle.BracedClimb` |
| `SetClimbDirection` | `NewClimbDirection` | `ClimbDirection = Traversal.Direction.NoDirection` |

All four variables are Gameplay Tag, default category, replication None. The Boolean is unchecked in all four Return Nodes. Setters have no animation transition side effects at this unit boundary. Evidence `frame_verified` (ep036 01:57, 04:21-07:45).

```yaml
graph: ${ABP_ASSET}.SetClimbDirection
purpose: "Publish Climb Direction to the Anim Instance."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","name":"Set Climb Direction","outputs":["New Climb Direction"]}
  N2: {"type":"Set","variable":"ClimbDirection"}
  N3: {"type":"Return Node","inputs":{"Return Value":false}}
exec:
  - N1.Then -> N2.Execute
  - N2.Then -> N3.Execute
data:
  - N1.New Climb Direction -> N2.Climb Direction
notes:
  - "[COURSE_LITERAL] The Boolean pin is deliberately left at its shown checkbox value."
```

```yaml
graph: ${ABP_ASSET}.SetClimbStyle
purpose: "Publish Climb Style to the Anim Instance."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","name":"Set Climb Style","outputs":["New Climb Style"]}
  N2: {"type":"Set","variable":"ClimbStyle"}
  N3: {"type":"Return Node","inputs":{"Return Value":false}}
exec:
  - N1.Then -> N2.Execute
  - N2.Then -> N3.Execute
data:
  - N1.New Climb Style -> N2.Climb Style
notes:
  - "[COURSE_LITERAL] The Boolean pin is deliberately left at its shown checkbox value."
```

```yaml
graph: ${ABP_ASSET}.SetTraversalAction
purpose: "Publish Traversal Action to the Anim Instance."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","name":"Set Traversal Action","outputs":["New Traversal Action"]}
  N2: {"type":"Set","variable":"TraversalAction"}
  N3: {"type":"Return Node","inputs":{"Return Value":false}}
exec:
  - N1.Then -> N2.Execute
  - N2.Then -> N3.Execute
data:
  - N1.New Traversal Action -> N2.Traversal Action
notes:
  - "[COURSE_LITERAL] The Boolean pin is deliberately left at its shown checkbox value."
```

```yaml
graph: ${ABP_ASSET}.SetTraversalState
purpose: "Publish Traversal State to the Anim Instance."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","name":"Set Traversal State","outputs":["New Traversal State"]}
  N2: {"type":"Set","variable":"TraversalState"}
  N3: {"type":"Return Node","inputs":{"Return Value":false}}
exec:
  - N1.Then -> N2.Execute
  - N2.Then -> N3.Execute
data:
  - N1.New Traversal State -> N2.Traversal State
notes:
  - "[COURSE_LITERAL] The Boolean pin is deliberately left at its shown checkbox value."
```

## VERIFY

- A. Compile Character and ABP. Confirm the Anim Class points to the duplicate and the Character owns one TraversalComponent and one MotionWarping component.
- A. Request each registered tag by exact name, and check the Vault state and action independently.
- A. Call each message with a different supported tag. Its backing field changes and the Boolean is unused.
