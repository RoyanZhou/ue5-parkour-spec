# OPT01 Mount traversal on the Lyra Shooter pawn

## META

```yaml
spec: UE5-SPEC/2.0
id: OPT01
required: false
domain: lyra_integration
source_episodes: [104, 105, 106, 107, 108, 109, 110, 111, 112, 113]
target_engine: "UE 5.4+"
profile_mode: parameterized
profile: PROFILE_LYRA
```

## REQUIRES

- `CORE01` for the profile conventions and the complete `DT_GameplayTags_TraversalSystem`. Reuse the final Vault action tag from that table.
- `CORE02` for `cmp.traversal` (`TraversalComponent`), `InitializeReferences` and `SetTraversalState`. Supply one Character with capsule, movement, mesh, camera and Motion Warping.
- `CORE03` for surface detection and `ValidateIsInLand`. `CORE04` for the montage/data asset pipeline and `anim.slot.traversal_fullbody`. `CORE01` owns `bpi.traversal_state` (`I_Traversal_ABP`), which `CORE06` extends with the six limb receivers.
- `CORE05` for `Climb` and the `AddMovementInput`, `ResetMovement` and `DropFromClimb` endpoints. `CORE06` for `Climb_IK`, limb interface and notify hooks. `CORE07` for final action dispatch, hops, mantle and vault. `CORE08` for runtime arbitration and standalone verification.
- Lyra Starter Game for the selected UE branch with ShooterCore, ASC, Enhanced Input, Gameplay Tags, Gameplay Abilities and Motion Warping. The course records UE 5.3. Resolve assets and native bindings by symbol and runtime reference on the target branch.

## PROVIDES

- `PROFILE_LYRA` binding the Shooter pawn, driving mesh, skeleton, AnimBP, semantic bones and inherited traversal slot.
- `Character_Default` adapter for reference initialization, movement, jump and detach. `ABP_Mannequin_Base` receiver for ten `I_Traversal_ABP` methods, local `Climb_IK`, climb state routing and `FinalCache` output selection.
- Lyra state-driven yaw, ground probe adjustment and camera. `TraversalComponent` owns traversal state, capsule collision and movement mode. Lyra owns equipment, ability activation and the resulting movement-mode tags.
- Manual and ReadyToClimb activation of `GA_DropWeapon`. The automatic event runs before switching to Flying. Shooter relationship mapping gates other activation while Flying.

## ASSETS_USED

- `lyra.sample`, `lyra.gym`, `lyra.shooter_experience`, `lyra.bot_spawner`, `lyra.character_default`, `lyra.shooter_pawn`, `lyra.cosmetic_selector`, `lyra.driving_mesh`, `lyra.mannequin_skeleton`, `lyra.mannequin_abp`, `lyra.copy_pose`, `lyra.manny_postprocess`, `lyra.item_layers`, `lyra.item_layer_interface`, `lyra.metahumanc`.
- `lyra.shooter_abilities`, `lyra.shooter_input_data`, `lyra.shooter_imc`, `lyra.move_action`, `lyra.jump_action`, `lyra.drop_action`, `lyra.emote_action`, `lyra.drop_ability`, `lyra.emote_ability`, `lyra.hero_jump`, `lyra.shooter_tag_relationships`, `lyra.pistol`.
- `lyra.camera_mode`, `lyra.camera_curve`, `lyra.traversal_content`, `lyra.traversal_component`, `lyra.traversal_interface`, `lyra.traversal_tags`, `lyra.braced_sequences`, `lyra.freehang_sequences`, `lyra.mantle_sequence`, `lyra.vault_sequence`, `lyra.traversal_montages`, `lyra.braced_climbup_montage`, `lyra.mantle_montage`, `lyra.freehang_hop_right_montage`.

## SPEC

### Bind the Lyra profile and CORE hooks

1. Build CORE01..CORE08 first. Create the separate Lyra project below and migrate the final `/Game/TraversalSystem` dependency set into it with the same package root. Apply the following asset, project settings, native source and component edits only in that Lyra project. `PROFILE_DEFAULT` is the CORE entry point and runs in the original CORE project with its own Third Person mannequin, input, camera and AnimBP.
2. Mount `[HOOK:InitializeTraversal]` on the Lyra pawn. Pass its local Character, Camera and Motion Warping components. Bind movement, jump/traversal and direct C detach at `[HOOK:RouteMovementInput]`, `[HOOK:RouteTraversalAction]` and `[HOOK:RouteDropInput]` through the existing component APIs. Lyra owns its Shooter input config and active contexts. The traversal component runs its existing action selection, collision and montage callbacks.
3. Bind `[HOOK:TraversalFullBodySlot]` to `DefaultGroup.FullBody` in the Lyra profile. Register it on the Lyra skeleton as needed. Bind the playback slot, every migrated traversal montage track and its linked sections/notifies consistently. Preserve existing Lyra item-layer slots. Set the driving AnimBP to Root Motion from Montages Only. Bind `[HOOK:PostTraversalMontageBeforeFinalCache]` to the copied `Climb_IK` layer. Use CORE06's baked IK profile for the migrated sequences. Evidence `inferred` for the composed slot name from CORE's contract. `[COURSE_LITERAL]` Lyra uses `DefaultGroup.DefaultSlot` in the observed montage tracks and post-root-rotation slot.
4. Apply the Lyra yaw and ground-probe policies on the copied component. The Lyra gameplay-event adapter occupies the existing `SetTraversalState` ReadyToClimb edge after state storage and AnimBP notification, before state settings switch movement mode. Keep CORE's recovery and detach callbacks. Use Lyra's native movement-mode tag update to produce `Movement.Mode.Flying`. [ROBUSTNESS_GUARD] For host-exclusive state such as death, gate traversal starts via `[HOOK:PreTraversalAttempt]` and release an existing traversal claim via `[HOOK:TraversalOwnershipReleased]`. Follow CORE08's ordering so a late montage callback cannot overwrite the host's exclusive movement or collision.

| Profile binding | Value and readback |
| --- | --- |
| `${CHAR_NAME}`, `${CHAR_ROOT}` | `Character_Default` and `/Game/Characters`. Confirm the Shooter runtime pawn inherits the adapted class. |
| `${SKEL_MESH}` | Exact package path `unobserved`. Read the mesh on the runtime pawn's Character Mesh component acquired by `InitializeReferences`. Use that mesh to drive traversal. The cosmetic actor follows through Lyra's pose/retarget chain. |
| `${SKELETON}`, `${ABP_ASSET}` | `/Game/Characters/Heroes/Mannequin/Meshes/SK_Mannequin` and `/Game/Characters/Heroes/Mannequin/Animations/ABP_Mannequin_Base`. Resolve the active class and skeleton in PIE. Preserve existing item layers and post-process. |
| `${ANIM_ROOT}`, `${MONTAGE_ROOT}` | `/Game/TraversalSystem/Animations/RetargetedAnimations` and `/Game/TraversalSystem/Animations/Montages`. |
| `${BONE_ROOT}` and limb bindings | Resolve `root` as the foot-plane reference and use `hand_r`, `hand_l`, `foot_r` and `foot_l` as limb endpoints. Validate CORE06's clavicle, thigh and animated IK bones on the driving skeleton. The pictured hands and left foot are `frame_verified`. Other mappings are `inferred` from the copied CORE layer, pending skeleton readback. |
| `${HAND_JOINT_TARGET_R}`, `${CLIMB_KNEE_TARGET_L}` | Component-space XYZ `[-248.0, 97.0, 41.7]` and `[38.6, 44.7, 118.1]`. Evidence `frame_verified`, ep108 00:31-01:31. Other Lyra pole defaults are `unobserved`. Seed from final CORE06 and read back after copying. If the skeleton differs, fit poles to the reference elbow and knee bend at ledge contact. |
| Cosmetic class | `BP_MetaHumanC`, with `ABP_Mannequin_CopyPose` as the retarget source. Exact cosmetic package path `unobserved`. Read back the imported class from the cosmetic selector. |

### Create the Lyra project and cosmetic part (104)

1. Create `LyraStarterGame` from Lyra Starter Game for the selected engine branch. Open `L_ShooterGym` from Common Maps and use it as the single-player test map. In `B_ShooterBotSpawner` set `Teams > Num Bots to Create` to `0`. Compile and save. Evidence `frame_verified`, ep104 01:30-02:32.
2. Import `MetaHumanC` at `Medium Quality`. Use the target branch's MetaHuman importer. The recording uses Quixel Bridge > My MetaHumans. Enable the dependencies prompted by the importer and restart. Dependency popup names are `unobserved`. Reopen the imported Blueprint and resolve dependencies from the import dialog and asset reference graph for the selected profile.
3. In `BP_MetaHumanC` Class Defaults > Live Retarget set `Retarget Orig Body Anim Mode` to `Use Animation Blueprint` and `Retarget Orig Anim Class` to `ABP_Mannequin_CopyPose`. Compile and save. Evidence `frame_verified`, ep104 03:19-04:09.
4. In `B_PickRandomCharacter` disconnect the existing `Select.Return Value` from `New Part Part Class`. Bind the class to the imported cosmetic actor. Leave the former random selection disconnected. Evidence `frame_verified`, ep104 04:15-04:34.

```yaml
graph: B_PickRandomCharacter.EventGraph
purpose: Select the MetaHuman cosmetic actor for the player.
evidence: frame_verified
nodes:
  N1: {type: Event BeginPlay, existing: true}
  N2: {type: Add Character Part, existing: true, inputs: {Target: self, New Part Part Class: BP_MetaHumanC, New Part Socket Name: None, New Part Collision Mode: No Collision}}
exec:
  - N1.Then -> N2.Execute
data: []
```

### Validate migrated animations and register Gameplay Tags (106)

1. Migrate the final CORE project's `Content/TraversalSystem` subtree to Lyra's `Content/TraversalSystem`. Preserve the Unreal package root and the references within it. Open each copied retargeted animation in `Braced`, `FreeHang`, `Mantle` and `Vault`, then each montage under `Animations/Montages`. Resolve missing skeleton prompts by choosing Lyra's `SK_Mannequin` at `/Game/Characters/Heroes/Mannequin/Meshes/SK_Mannequin`. Apply compression where prompted and save repaired packages. Reopen to check the missing-skeleton error clears. Evidence `frame_verified` for package, prompt, target skeleton and representative previews, ep106 00:24-04:20.
2. Keep the copied segments, sections, blend parameters, root motion, animation curves, Motion Warping windows and notify payloads from the upstream assets. In the Lyra demo `AM_Braced_ClimbUp` shows `RA_Braced_ClimbUp`, `DefaultGroup.DefaultSlot`, start section `Default`, and a `MotionWarping` interval on track 1 from roughly frame 12 to the clip end. `AM_Mantle` shows `RA_Mantle`, `DefaultGroup.DefaultSlot`, and sections `Default` and `End`. `AM_FreeHang_Hop_Right` reports sequence length `1.500000` s. Exact notify timing, segment properties, blend values and payloads are `unobserved` in this unit. Copy them from the upstream montage assets and read back the copied asset after assigning the Lyra skeleton. For the composed profile, bind the migrated tracks to `DefaultGroup.FullBody` and verify the post-root-rotation slot reaches `Climb_IK`.
3. In Project Settings > GameplayTags > Gameplay Tag Table List append `/Game/TraversalSystem/DataTables/DT_GameplayTags_TraversalSystem`. The settings panel identifies `Config/DefaultGameplayTags.ini`. Manage Gameplay Tags confirms the copied table supplies the `Traversal` subtree. Evidence `frame_verified`, ep106 04:38-04:56.

Verify the `Traversal.State`, `Traversal.Action`, `Traversal.ClimbStyle` and `Traversal.Direction` branches against CORE01. Preserve the original row names, descendants and comments. Read individual DataTable metadata from the migrated table. Verify the Vault state and action separately.

### Implement the Lyra AnimBP interface (107)

In `ABP_Mannequin_Base` (Lyra Anim Instance), Class Settings > Implemented Interfaces adds the imported `I_Traversal_ABP` (display `I Traversal ABP`) beside `ALI Item Anim Layers`. Create the instance variables below. Evidence `frame_verified`, ep107 01:28-04:43.

| Type | Members | Class default |
| --- | --- | --- |
| Gameplay Tag | `TraversalState` | `Traversal.State.FreeRoam` |
| Gameplay Tag | `TraversalAction` | `Traversal.Action.NoAction` |
| Gameplay Tag | `ClimbStyle` | `Traversal.ClimbStyle.BracedClimb` |
| Gameplay Tag | `ClimbDirection` | `Traversal.Direction.NoDirection` |
| Vector | `LeftHandClimbLocation`, `RightHandClimbLocation`, `LeftFootClimbLocation`, `RightFootClimbLocation` | Zero initialization, retain or read back compiled member defaults |
| Rotator | `LeftHandClimbRotation`, `RightHandClimbRotation` | Zero initialization, retain or read back compiled member defaults |


```yaml
graph: ABP_Mannequin_Base.Set Right Foot Location
purpose: Smooth and store the right foot climb location target.
evidence: frame_verified
nodes:
  N1: {type: Function Entry, outputs: [New Right Foot Location]}
  N2: {type: Get Right Foot Climb Location, pure: true}
  N3: {type: Get World Delta Seconds, pure: true}
  N4: {type: Get Traversal State, pure: true}
  N5: {type: Equal Gameplay Tag, inputs: {B: Traversal.State.Climb}}
  N6: {type: Select Float, inputs: {A: 15.0, B: 500.0}}
  N7: {type: VInterp To, pure: true}
  N8: {type: Set Right Foot Climb Location}
  N9: {type: Return Node, inputs: {Return: false}}
exec:
  - N1.Then -> N8.Execute
  - N8.Then -> N9.Execute
data:
  - N1.New Right Foot Location -> N7.Target
  - N2.Right Foot Climb Location -> N7.Current
  - N3.Return Value -> N7.Delta Time
  - N4.Traversal State -> N5.A
  - N5.Return Value -> N6.Pick A
  - N6.Return Value -> N7.Interp Speed
  - N7.Return Value -> N8.Right Foot Climb Location
notes:
  - "Ep107 05:29-05:36. Use the inherited interface signature."
```

```yaml
graph: ABP_Mannequin_Base.Set Left Foot Location
purpose: Smooth and store the left foot climb location target.
evidence: frame_verified
nodes:
  N1: {type: Function Entry, outputs: [New Left Foot Location]}
  N2: {type: Get Left Foot Climb Location, pure: true}
  N3: {type: Get World Delta Seconds, pure: true}
  N4: {type: Get Traversal State, pure: true}
  N5: {type: Equal Gameplay Tag, inputs: {B: Traversal.State.Climb}}
  N6: {type: Select Float, inputs: {A: 15.0, B: 500.0}}
  N7: {type: VInterp To, pure: true}
  N8: {type: Set Left Foot Climb Location}
  N9: {type: Return Node, inputs: {Return: false}}
exec:
  - N1.Then -> N8.Execute
  - N8.Then -> N9.Execute
data:
  - N1.New Left Foot Location -> N7.Target
  - N2.Left Foot Climb Location -> N7.Current
  - N3.Return Value -> N7.Delta Time
  - N4.Traversal State -> N5.A
  - N5.Return Value -> N6.Pick A
  - N6.Return Value -> N7.Interp Speed
  - N7.Return Value -> N8.Left Foot Climb Location
notes:
  - "Ep107 06:16. Use the inherited interface signature."
```

```yaml
graph: ABP_Mannequin_Base.Set Right Hand Climb Rotation
purpose: Smooth and store the right hand climb rotation target.
evidence: frame_verified
nodes:
  N1: {type: Function Entry, outputs: [New Right Hand Climb Rotation]}
  N2: {type: Get Right Hand Climb Rotation, pure: true}
  N3: {type: Get World Delta Seconds, pure: true}
  N4: {type: Get Traversal State, pure: true}
  N5: {type: Equal Gameplay Tag, inputs: {B: Traversal.State.Climb}}
  N6: {type: Select Float, inputs: {A: 15.0, B: 500.0}}
  N7: {type: RInterp To, pure: true}
  N8: {type: Set Right Hand Climb Rotation}
  N9: {type: Return Node, inputs: {Return: false}}
exec:
  - N1.Then -> N8.Execute
  - N8.Then -> N9.Execute
data:
  - N1.New Right Hand Climb Rotation -> N7.Target
  - N2.Right Hand Climb Rotation -> N7.Current
  - N3.Return Value -> N7.Delta Time
  - N4.Traversal State -> N5.A
  - N5.Return Value -> N6.Pick A
  - N6.Return Value -> N7.Interp Speed
  - N7.Return Value -> N8.Right Hand Climb Rotation
notes:
  - "Ep107 07:04-07:05. Use the inherited interface signature."
```

```yaml
graph: ABP_Mannequin_Base.Set Left Hand Climb Rotation
purpose: Smooth and store the left hand climb rotation target.
evidence: frame_verified
nodes:
  N1: {type: Function Entry, outputs: [New Left Hand Climb Rotation]}
  N2: {type: Get Left Hand Climb Rotation, pure: true}
  N3: {type: Get World Delta Seconds, pure: true}
  N4: {type: Get Traversal State, pure: true}
  N5: {type: Equal Gameplay Tag, inputs: {B: Traversal.State.Climb}}
  N6: {type: Select Float, inputs: {A: 15.0, B: 500.0}}
  N7: {type: RInterp To, pure: true}
  N8: {type: Set Left Hand Climb Rotation}
  N9: {type: Return Node, inputs: {Return: false}}
exec:
  - N1.Then -> N8.Execute
  - N8.Then -> N9.Execute
data:
  - N1.New Left Hand Climb Rotation -> N7.Target
  - N2.Left Hand Climb Rotation -> N7.Current
  - N3.Return Value -> N7.Delta Time
  - N4.Traversal State -> N5.A
  - N5.Return Value -> N6.Pick A
  - N6.Return Value -> N7.Interp Speed
  - N7.Return Value -> N8.Left Hand Climb Rotation
notes:
  - "Ep107 07:48-07:55. Use the inherited interface signature."
```

```yaml
graph: ABP_Mannequin_Base.Set Right Hand Climb Location
purpose: Smooth and store the right hand climb location target.
evidence: frame_verified
nodes:
  N1: {type: Function Entry, outputs: [New Right Hand Climb Location]}
  N2: {type: Get Right Hand Climb Location, pure: true}
  N3: {type: Get World Delta Seconds, pure: true}
  N4: {type: Get Traversal State, pure: true}
  N5: {type: Equal Gameplay Tag, inputs: {B: Traversal.State.Climb}}
  N6: {type: Select Float, inputs: {A: 15.0, B: 500.0}}
  N7: {type: VInterp To, pure: true}
  N8: {type: Set Right Hand Climb Location}
  N9: {type: Return Node, inputs: {Return: false}}
exec:
  - N1.Then -> N8.Execute
  - N8.Then -> N9.Execute
data:
  - N1.New Right Hand Climb Location -> N7.Target
  - N2.Right Hand Climb Location -> N7.Current
  - N3.Return Value -> N7.Delta Time
  - N4.Traversal State -> N5.A
  - N5.Return Value -> N6.Pick A
  - N6.Return Value -> N7.Interp Speed
  - N7.Return Value -> N8.Right Hand Climb Location
notes:
  - "Ep107 08:32-08:34. Use the inherited interface signature."
```

```yaml
graph: ABP_Mannequin_Base.Set Left Hand Climb Location
purpose: Smooth and store the left hand climb location target.
evidence: frame_verified
nodes:
  N1: {type: Function Entry, outputs: [New Left Hand Climb Location]}
  N2: {type: Get Left Hand Climb Location, pure: true}
  N3: {type: Get World Delta Seconds, pure: true}
  N4: {type: Get Traversal State, pure: true}
  N5: {type: Equal Gameplay Tag, inputs: {B: Traversal.State.Climb}}
  N6: {type: Select Float, inputs: {A: 15.0, B: 500.0}}
  N7: {type: VInterp To, pure: true}
  N8: {type: Set Left Hand Climb Location}
  N9: {type: Return Node, inputs: {Return: false}}
exec:
  - N1.Then -> N8.Execute
  - N8.Then -> N9.Execute
data:
  - N1.New Left Hand Climb Location -> N7.Target
  - N2.Left Hand Climb Location -> N7.Current
  - N3.Return Value -> N7.Delta Time
  - N4.Traversal State -> N5.A
  - N5.Return Value -> N6.Pick A
  - N6.Return Value -> N7.Interp Speed
  - N7.Return Value -> N8.Left Hand Climb Location
notes:
  - "Ep107 11:28-11:36. Use the inherited interface signature."
```

```yaml
graph: ABP_Mannequin_Base.Set Climb Direction
purpose: Assign the incoming climb direction Gameplay Tag.
evidence: frame_verified
nodes:
  N1: {type: Function Entry, outputs: [New Climb Direction]}
  N2: {type: Set Climb Direction}
  N3: {type: Return Node, inputs: {Return Value: false}}
exec:
  - N1.Then -> N2.Execute
  - N2.Then -> N3.Execute
data:
  - N1.New Climb Direction -> N2.Climb Direction
notes:
  - "Ep107 09:46. Use the inherited interface signature."
```

```yaml
graph: ABP_Mannequin_Base.Set Climb Style
purpose: Assign the incoming climb style Gameplay Tag.
evidence: frame_verified
nodes:
  N1: {type: Function Entry, outputs: [New Climb Style]}
  N2: {type: Set Climb Style}
  N3: {type: Return Node, inputs: {Return Value: false}}
exec:
  - N1.Then -> N2.Execute
  - N2.Then -> N3.Execute
data:
  - N1.New Climb Style -> N2.Climb Style
notes:
  - "Ep107 10:06. Use the inherited interface signature."
```

```yaml
graph: ABP_Mannequin_Base.Set Traversal Action
purpose: Assign the incoming traversal action Gameplay Tag.
evidence: frame_verified
nodes:
  N1: {type: Function Entry, outputs: [New Traversal Action]}
  N2: {type: Set Traversal Action}
  N3: {type: Return Node, inputs: {Return Value: false}}
exec:
  - N1.Then -> N2.Execute
  - N2.Then -> N3.Execute
data:
  - N1.New Traversal Action -> N2.Traversal Action
notes:
  - "Ep107 10:28. Use the inherited interface signature."
```

```yaml
graph: ABP_Mannequin_Base.Set Traversal State
purpose: Assign the incoming traversal state Gameplay Tag.
evidence: frame_verified
nodes:
  N1: {type: Function Entry, outputs: [New Traversal State]}
  N2: {type: Set Traversal State}
  N3: {type: Return Node, inputs: {Return Value: false}}
exec:
  - N1.Then -> N2.Execute
  - N2.Then -> N3.Execute
data:
  - N1.New Traversal State -> N2.Traversal State
notes:
  - "Ep107 10:48. Use the inherited interface signature."
```

### Patch the Lyra AnimGraph (108)

Create the local `Climb_IK` layer. Set pose input `InPose` (display `In Pose`), Group `Default`, Blend In and Out `-1.0` and both blend profiles `None`. Copy the final CORE06 layer. Feed `InPose` into `ClimbIKBasePose` and wire the four solver branches into the Layered Blend per Bone, index 0 right hand, 1 left hand, 2 right foot, 3 left foot. Use weight `1.0` and the corresponding clavicle or thigh filter at depth `0`. Route the layered blend to the layer output. Preserve pose conversions, world-space effectors, component-space joint targets, hand rotations and the curve/style gates. The pictured right hand enables at `RightHandIK == 1.0` with `0.1` s blends. The pictured left foot uses the inherited BracedClimb style gate. Evidence `frame_verified` in ep108 00:31-01:31 for the Lyra layer shell and representative limb nodes. Read remaining branch settings from final CORE06.

```yaml
graph: ABP_Mannequin_Base.AnimGraph
section: Final pose selection
purpose: Apply traversal IK after montage evaluation and select the existing Lyra procedural fixup only on grounded free roam.
evidence: frame_verified
nodes:
  N1: {type: Rotate Root Bone, existing: true}
  N2: {type: Slot, name: FullBody, group: DefaultGroup}
  N3: {type: Anim Layer (self), layer: Climb_IK}
  N4: {type: Save Cached Pose, name: FinalCache}
  N5: {type: Use Cached Pose, name: FinalCache}
  N6: {type: FullBody_SkeletalControls, existing: true}
  N7: {type: Control Rig, existing: true}
  N8: {type: Use Cached Pose, name: FinalCache}
  N9: {type: Get Traversal State}
  N10: {type: Equal Gameplay Tag, inputs: {B: Traversal.State.FreeRoam}}
  N11: {type: Get Is Falling, existing: true}
  N12: {type: NOT Boolean}
  N13: {type: AND Boolean}
  N14: {type: Blend Poses by bool, inputs: {True Blend Time: 0.1, False Blend Time: 0.1}}
  N15: {type: Output Pose, existing: true}
  N16: {type: ShouldEnableControlRig, existing: true}
  N17: {type: Get Is Crouching, existing: true}
  N18: {type: Get Has Velocity, existing: true}
  N19: {type: State Machine, name: Climb, copied_from: core traversal AnimGraph}
  N20: {type: Save Cached Pose, name: Climb}
exec: []
data:
  - N1.Pose -> N2.Source
  - N2.Pose -> N3.In Pose
  - N3.Pose -> N4.Pose
  - N5.Pose -> N6.In Pose
  - N6.Pose -> N7.Source
  - N16.Return Value -> N7.Enabled
  - N17.Is Crouching -> N7.Is Crouching
  - N18.Has Velocity -> N7.Is Moving 2D
  - N7.Pose -> N14.True Pose
  - N8.Pose -> N14.False Pose
  - N9.Traversal State -> N10.A
  - N11.Is Falling -> N12.A
  - N10.Return Value -> N13.A
  - N12.Return Value -> N13.B
  - N13.Return Value -> N14.Active Value
  - N14.Pose -> N15.Result
  - N19.Pose -> N20.Pose
notes:
  - "[HOOK:TraversalFullBodySlot] N2 is the composed slot. [COURSE_LITERAL] ep108 uses DefaultSlot here."
  - "[HOOK:PostTraversalMontageBeforeFinalCache] Apply the IK layer after Slot evaluation."
  - "[HOOK:GroundControlRig] Select Lyra procedural fixup on FreeRoam and NOT Is Falling."
  - "Ep108 02:06-05:44. The original Rotate Root Bone to Procedural Fixup and Control Rig to Output Pose links are replaced by this patch."
  - "Preserve the upstream Lyra montage, aim, additive, initialization and item-layer pipeline. Keep the existing procedural layer and Control Rig class."
```

At `[HOOK:ClimbStateMachine]`, copy the final CORE05 `Climb` state machine into the top-level AnimGraph and cache its pose as `Climb`. Its complete internal states, entry and transition Details are `unobserved` here. Copy the graph with its internal rules and verify both braced and free-hang paths using the already defined core assets.

Inside `LocomotionSM` add non-global alias `ToClimb` with sources `Idle`, `Start`, `Cycle`, `Stop` and `Pivot`. Add state `Climb`. Preserve the template's original Entry and state graph. The new state has no entered, left or fully blended custom event set. Its pose is `Use cached pose 'Climb'` into `Output Animation Pose.Result`. The visibly added transitions follow this table. Evidence `frame_verified`, ep108 05:53-07:41.

| From | To | Duration | Blend logic and mode | Automatic rule | Explicit rule |
| --- | --- | --- | --- | --- | --- |
| `ToClimb` | `Climb` | unobserved | unobserved | unobserved | `TraversalState == Traversal.State.Climb` |
| `Climb` | `FallLoop` | unobserved | unobserved | unobserved | `TraversalState == Traversal.State.FreeRoam` |

Use the selected branch's new-transition defaults for the unobserved timing and blend details. Turn `Automatic Rule Based on Sequence Player in State` off so the explicit tag rules drive the transitions. Evidence `inferred` from the explicit rule graphs.

```yaml
graph: ABP_Mannequin_Base.LocomotionSM.Climb
purpose: Resolve the climb state pose from the copied state machine cache.
evidence: frame_verified
nodes:
  N1: {type: Use Cached Pose, name: Climb}
  N2: {type: Output Animation Pose}
exec: []
data:
  - N1.Pose -> N2.Result
```

```yaml
graph: ABP_Mannequin_Base.LocomotionSM.ToClimbToClimb.Rule
purpose: Evaluate the traversal tag for the named locomotion transition.
evidence: frame_verified
nodes:
  N1: {type: Get Traversal State}
  N2: {type: Equal Gameplay Tag, inputs: {B: Traversal.State.Climb}}
  N3: {type: Result}
exec: []
data:
  - N1.Traversal State -> N2.A
  - N2.Return Value -> N3.Can Enter Transition
```

```yaml
graph: ABP_Mannequin_Base.LocomotionSM.ClimbToFallLoop.Rule
purpose: Evaluate the traversal tag for the named locomotion transition.
evidence: frame_verified
nodes:
  N1: {type: Get Traversal State}
  N2: {type: Equal Gameplay Tag, inputs: {B: Traversal.State.FreeRoam}}
  N3: {type: Result}
exec: []
data:
  - N1.Traversal State -> N2.A
  - N2.Return Value -> N3.Can Enter Transition
```

### Bind the Lyra Character and inputs (109)

1. [COURSE_LITERAL] Close the editor, generate Visual Studio project files for `LyraStarterGame.uproject`, and open the solution. In `Source/LyraGame/Character/LyraHeroComponent.cpp`, in `ULyraHeroComponent::InitializePlayerInput`, disable the `BindNativeAction` call for `LyraGameplayTags::InputTag_Move` at `ETriggerEvent::Triggered`. In the recorded branch the course also comments out the definition of `void ULyraHeroComponent::Input_Move(const FInputActionValue& InputActionValue)` after removing the binding. On the target branch, check remaining call sites before removing a definition. Preserve existing input mappings, ability input bindings, other native input actions and the host's existing BeginPlay continuation. Build the Lyra project and reopen the editor. The disabled native move path previously also stopped auto-run on manual movement. The course adapter covers manual movement. Auto-run cancellation is outside its observed Blueprint wiring. Evidence `frame_verified` from the editor recording, ep109 02:00-03:00.
2. Add `MotionWarping` and `TraversalComponent` to `Character_Default` (parent Lyra Character). Pass the existing camera and the new components at BeginPlay. Route `IA_Move` and `IA_Jump` as below. The `IA_Move` split is the existing 2D input action, the `IA_Jump` value is Boolean, and the Lyra action/context assets supply their original bindings. Exact stock trigger and modifier lists are `unobserved`. Resolve them from the installed sample without remapping its base context. Ep109 03:30-07:21.
3. Remove the grant of `GA_Hero_Jump` from `AbilitySet_ShooterHero.Granted Gameplay Abilities`. Retain the asset itself and the `GA_DropWeapon` grant at level `1`. The final grant array count is `10`, with drop at index 6 in the recorded sample. Identify grants by class when applying to another sample version.

```yaml
graph: Character_Default.EventGraph
purpose: Initialize traversal and forward movement, climb detach and jump input.
evidence: frame_verified
nodes:
  N1: {type: Event BeginPlay}
  N2: {type: Initialize References, class: TraversalComponent}
  N3: {type: Self}
  N4: {type: Get Traversal Component}
  N5: {type: Get Motion Warping}
  N6: {type: Get Camera Component}
  N7: {type: EnhancedInputAction IA_Move, split_output: Action Value}
  N8: {type: Add Movement Input, class: TraversalComponent, inputs: {Front: false}}
  N9: {type: Add Movement Input, class: TraversalComponent, inputs: {Front: true}}
  N10: {type: Reset Movement, class: TraversalComponent}
  N11: {type: Keyboard C}
  N12: {type: Drop from Climb, class: TraversalComponent}
  N13: {type: EnhancedInputAction IA_Jump}
  N14: {type: Trigger Traversal Action, class: TraversalComponent, inputs: {Jump Action: true}}
exec:
  - N1.Then -> N2.Execute
  - N7.Triggered -> N8.Execute
  - N8.Then -> N9.Execute
  - N7.Completed -> N10.Execute
  - N11.Pressed -> N12.Execute
  - N13.Triggered -> N14.Execute
data:
  - N3.Self -> N2.Character Reference
  - N4.Traversal Component -> N2.Target
  - N5.Motion Warping -> N2.Motion Warping Component
  - N6.Camera Component -> N2.Camera Component
  - N4.Traversal Component -> N8.Target
  - N4.Traversal Component -> N9.Target
  - N4.Traversal Component -> N10.Target
  - N4.Traversal Component -> N12.Target
  - N4.Traversal Component -> N14.Target
  - N7.Action Value X -> N8.Scale Value
  - N7.Action Value Y -> N9.Scale Value
```

### Apply traversal state and ground policy (110)

On the Lyra copy, add `OrientRotationtoMovement` and `SetControllerRotationYaw` as Boolean inputs to `TraversalStateSettings`. The first is displayed in the call node as `Orient Rotationto Movement`. Apply both after setting movement mode and before the existing immediate-stop branch. Evidence `frame_verified`, ep110 00:44-03:05.

```yaml
graph: TraversalComponent.TraversalStateSettings
purpose: Apply collision, movement mode, Lyra yaw policy and optional stopping.
evidence: frame_verified
nodes:
  N1: {type: Function Entry, existing: true, outputs: [Collision Type, New Movement Mode, Stop Movement Immediately, Orient Rotationto Movement, Set Controller Rotation Yaw]}
  N2: {type: Get Capsule Component, existing: true}
  N3: {type: Set Collision Enabled, existing: true}
  N4: {type: Get Character Movement, existing: true}
  N5: {type: Set Movement Mode, existing: true, inputs: {New Custom Mode: 0}}
  N6: {type: Get Character, existing: true}
  N7: {type: Set Use Controller Rotation Yaw}
  N8: {type: Set Orient Rotation to Movement}
  N9: {type: Branch, existing: true}
  N10: {type: Stop Movement Immediately, existing: true}
exec:
  - N1.Then -> N3.Execute
  - N3.Then -> N5.Execute
  - N5.Then -> N7.Execute
  - N7.Then -> N8.Execute
  - N8.Then -> N9.Execute
  - N9.True -> N10.Execute
data:
  - N1.Collision Type -> N3.New Type
  - N2.Capsule Component -> N3.Target
  - N4.Character Movement -> N5.Target
  - N1.New Movement Mode -> N5.New Movement Mode
  - N6.Character -> N7.Target
  - N1.Set Controller Rotation Yaw -> N7.Use Controller Rotation Yaw
  - N4.Character Movement -> N8.Target
  - N1.Orient Rotationto Movement -> N8.Orient Rotation to Movement
  - N1.Stop Movement Immediately -> N9.Condition
  - N4.Character Movement -> N10.Target
```

Set the existing calls from the state switch to these literals. The wiring is a patch on the copied component. Preserve its state assignment and interface notification upstream of the switch.

| State tag | Collision Type | New Movement Mode | Stop Movement Immediately | Orient Rotationto Movement | Set Controller Rotation Yaw |
| --- | --- | --- | --- | --- | --- |
| `Traversal.State.FreeRoam` | Collision Enabled (Query and Physics) | Walking | false | false | true |
| `Traversal.State.ReadyToClimb` | No Collision | Flying | false | true | false |
| `Traversal.State.Climb` | No Collision | Flying | true | true | false |
| `Traversal.State.Mantle` | No Collision | Flying | false | false | true |
| `Traversal.State.Vault` | No Collision | Flying | false | false | true |

Evidence ep110 03:36-04:18 and ep113 01:30-01:58. The `Climb` settings are read after the orient checkbox is checked. Mantle and Vault alignment follows the third and fourth flying-target call sites after ReadyToClimb, with the lower two state wires in the switch. Check the two call sites by following exec wires in the imported component.

At the CORE03 `ValidateIsInLand` box trace, change `Half Size.Z` from `4.0` to `5.0`. Keep X and Y at `10.0`, zero orientation, Visibility, Trace Complex off, Ignore Self on and the world location of `${BONE_ROOT}` as both endpoints. Use the trace Boolean to set `InLand`. Preserve the existing Climb path that forces `InLand` false. Evidence `frame_verified` in ep110 05:09-05:12 for the size and settings. The inherited Climb guard is `inferred` from CORE03. `[COURSE_LITERAL]` Lyra shows debug `For One Frame`. Use it for fitting and use CORE's quiet runtime setting for play.

### Tune the third-person camera (111)

In `/Game/Characters/Cameras/ThirdPersonOffsetCurve` lower all three X keys together so the offset is more negative. Edit the external Vector Curve referenced by `CM_ThirdPerson.Target Offset Curve`. `Use Runtime Float Curves` is unchecked. On the saved course asset, exact final key values, times and tangents are `unobserved`. The adjusted X keys at ep111 00:48 are approximately `-650`, `-600` and `-550`. Evidence `inferred` from the visible grid. Start with the sample curve. Keep Y and Z, lower all three existing X keys together and fit the common shift to frame the whole character at a hanging ledge. Save the curve and retest. In `CM_ThirdPerson` set `Prevent Penetration` to `false`, compile and save outside PIE. Evidence `frame_verified`, ep111 00:30-01:03.

### Bind weapon drop and arbitrate Gameplay Abilities (105, 112-113)

1. `IMC_ShooterGame` maps keyboard `U` to `IA_DropWeapon` with zero mapping-level Triggers and Modifiers. `InputData_ShooterGame_AddOns` maps this input action to `InputTag.Ability.Quickslot.Drop`. `AbilitySet_ShooterHero` grants `GA_DropWeapon` using the same input tag at level 1. Asset-level action settings are `unobserved`. Use the existing ShooterCore InputAction. Evidence `frame_verified`, ep105 00:45-02:37 and ep113 00:27-00:38.
2. In ShooterCore > Game > `TagRelationships_ShooterHero` set `Activation Blocked Tags` as in the table. This is start gating against Lyra's native movement-mode tag. Resolve the active mapping from Shooter pawn data and apply edits by the full ability tag. Evidence `frame_verified`, ep112 01:03-02:17.

| Index | Ability Tag | Activation Blocked Tags |
| --- | --- | --- |
| 0 | `Ability.Type.Action` | `Status.Death.Dead`, `Status.Death.Dying` |
| 1 | `Ability.Type.Action.WeaponFire` | `Movement.Mode.Flying` |
| 2 | `Ability.Type.Action.ADS` | `Movement.Mode.Flying` |
| 3 | `Ability.Type.Action.Melee` | `Movement.Mode.Flying` |
| 4 | `Ability.Type.Action.Dash` | `Movement.Mode.Flying` |
| 5 | `Ability.Type.Action.Drop` | Empty |
| 6 | `Ability.Type.Action.Grenade` | `Movement.Mode.Flying` |
| 7 | `Ability.Type.Action.Reload` | `Movement.Mode.Flying` |
| 8 | `Ability.Type.Action.Emote` | `Movement.Mode.Falling`, `Movement.Mode.Flying` |

Preserve the existing block and cancel lists in this asset. In particular, the Drop row blocks Emote, Reload and WeaponFire and cancels Emote and Reload. Activation gating and the inherited cancellation lists are separate settings.

3. In `GA_DropWeapon` Class Defaults > Triggers > Ability Triggers add one entry with `Trigger Tag = InputTag.Ability.Quickslot.Drop` and `Trigger Source = Gameplay Event`. The original ability graph remains the Lyra sample implementation. The displayed policy is `Instanced Per Actor`, `Local Predicted`, `Client Or Server` and `Do Not Replicate`. Evidence `frame_verified`, ep113 00:45-01:08.
4. In the copied `TraversalComponent.SetTraversalState` run the Lyra adapter's `Send Gameplay Event to Actor` call on just the switch output for `Traversal.State.ReadyToClimb` before `Traversal State Settings` switches the pawn to Flying. Pass the stored `Character` and the same drop tag. `Payload` is unconnected, retaining the node's default. Evidence `frame_verified`, ep113 01:30-02:03.

```yaml
graph: TraversalComponent.SetTraversalState
section: Ready-to-climb Lyra event adapter
purpose: Ask the Lyra gameplay ability system to drop the active weapon before applying climb entry settings.
evidence: frame_verified
nodes:
  N1: {type: Switch on Gameplay Tag, existing: true}
  N2: {type: Get Character, existing: true}
  N3: {type: Send Gameplay Event to Actor, inputs: {Event Tag: InputTag.Ability.Quickslot.Drop}}
  N4: {type: Traversal State Settings, existing: true, inputs: {Target: self, Collision Type: No Collision, New Movement Mode: Flying, Stop Movement Immediately: false, Orient Rotationto Movement: true, Set Controller Rotation Yaw: false}}
exec:
  - N1.Traversal. State. Ready to Climb -> N3.Execute
  - N3.Then -> N4.Execute
data:
  - N2.Character -> N3.Actor
notes:
  - "N1 output key is Traversal.State.ReadyToClimb. The edge uses the editor's friendly pin label."
  - "Keep the changed-tag guard and AnimBP notification upstream of N1. The event runs once per ReadyToClimb entry. Continue to N4 even when the pawn has no equipment."
```

## VERIFY

- A. Compile the pawn and AnimBP. Read back the active component mesh and Anim Instance. Compare all ten receiver signatures and verify the left-hand location setter writes `LeftHandClimbLocation`. Verify the climb alias/rules, limb filters and both `FinalCache` routes.
- A. Read back migrated skeleton dependencies, root motion, curves, sections and notify payloads. Check every traversal montage track and the Lyra traversal slot resolve to `DefaultGroup.FullBody` and the slot evaluates before `Climb_IK`.
- A. Build Lyra's editor target. Verify a single move and jump consumer, reset on Completed, the C detach binding, U mapping, drop grant, drop event and every changed relationship row. Verify state change and AnimBP notification precede the event. Check the event precedes movement settings and the same-tag guard skips repeat requests.
- M. In single-player `L_ShooterGym`, confirm zero bots and the live-retargeted cosmetic. Test both move axes and release, ordinary jump when traversal misses, braced and free-hang catch, shimmy, hop, mantle, vault and C detach. Check the ground probe at rest and airborne, hanging camera framing, and Walking, collision and free-roam yaw on exit.
- M. Equip a weapon and press U. Equip again and start a climb without pressing U. Verify the drop and unarmed pose at ReadyToClimb. Repeat with an empty quickbar and verify traversal continues. Try WeaponFire, ADS, Melee, Dash, Grenade, Reload and Emote in Flying, plus Emote in Falling. Confirm ability activation resumes on the ground when ordinary prerequisites are met. If the host claims exclusive movement during traversal, verify the CORE recovery hooks yield that ownership and discard late montage callbacks.
- M. In the standalone `PROFILE_DEFAULT` CORE project, run climb, detach and mantle/vault through its own input and `DefaultGroup.FullBody` route with no Lyra project dependencies.
