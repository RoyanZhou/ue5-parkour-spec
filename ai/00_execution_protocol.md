# Execute UE5 Parkour Traversal

## Install order

1. Use a UE 5.4+ Third Person Blueprint project. Read `manifest.json`, this protocol, `contracts.json` and `assets.json` before changing the project.
2. Execute `core_default` as CORE01 through CORE08 in numerical order under `PROFILE_DEFAULT`. Resolve the profile before authoring. Create each declared asset once, then apply later patches at named anchors. Keep a direct pose passthrough until the downstream layer is installed. Compile and save each asset after wiring its references.
3. Use authorized originals if available locally. Otherwise use the asset replacement contracts. If a required asset cannot be resolved or qualified, mark the dependent work blocked. Inherit template animation logic, the ground rig and input rows from the active template branch.
4. Before marking a step built, read back the asset, graph, inputs and output connections in the editor. If the automation interface cannot create a required node, use the supported editor workflow. Record actual observations and any fitted values.
5. Enable Enhanced Input, Animation Warping and Motion Warping. Use IK Rig and Control Rig for animation preparation and the template's rig. Preserve required host plugins.
6. For `full_with_lyra`, complete and verify `core_default` first. Then migrate the traversal assets into a separate Lyra project and execute OPT01 there under `PROFILE_LYRA`.

## UE5-SPEC/2.0 graph syntax

- Each module contains META, REQUIRES, PROVIDES, ASSETS_USED, SPEC and VERIFY in that order. Asset IDs resolve through the catalog.
- A YAML graph declares `graph` and `purpose`, optional `section`, then `nodes`, `exec` and `data`. `notes`, `evidence`, `variables` or `details` supply parameters or provenance. Use an empty list when no edges are applicable.
- `graph` addresses an asset and graph. Friendly labels can contain spaces. Resolve the exact Blueprint identifier using its declared identity and match displayed pins in the editor. Unlabeled exec pins use Execute and Then. Unlabeled AnimGraph pose pins use Pose. Apply the declared struct split before wiring component pins.
- Edges use `NodeId.Pin -> NodeId.Pin`. Node IDs are local to the block. Multiple execution paths may converge at a continuation. Split outgoing execution using the specified sequence or branch. Keep internal entry/return execution inside pure functions.
- `existing: true` reuses the named node when patching. An existing member getter or function call refers to a declared member. Instantiate the call in the current graph if needed. Preserve upstream wiring outside the patched edge.
- `[COURSE_LITERAL]` marks visible source wiring and `[ROBUSTNESS_GUARD]` an integration safeguard. `frame_verified` means visible S1 evidence. `source_code` and `uasset_readback` require direct inspection of code or serialized assets. `inferred` requires a derivation. `unobserved` requires the indicated readback or fitting operation. Use ruler values as approximate timing seeds.
- Use centimeters, degrees and unscaled montage seconds unless a frame index is given. World up is +Z. Local pose links require the declared space conversions before skeletal controls.

## PROFILE_DEFAULT

Use the template Manny mesh, skeleton, controller, movement, capsule and camera basis. Asset paths are Unreal package names.

| Placeholder | Default binding |
|---|---|
| `${CHAR_NAME}` | Manny |
| `${CHAR_ROOT}` | /Game/Characters/Mannequins |
| `${SKEL_MESH}` | /Game/Characters/Mannequins/Meshes/SKM_Manny_Simple |
| `${SKELETON}` | /Game/Characters/Mannequins/Meshes/SK_Mannequin |
| `${ABP_ASSET}` | /Game/TraversalSystem/AnimationBlueprints/ABP_Manny_TraversalSystem |
| `${LOCOMOTION_ANIM_ROOT}` | /Game/Characters/Mannequins/Animations |
| `${ANIM_ROOT}` | /Game/TraversalSystem/Animations/RetargetedAnimations |
| `${RETARGET_SOURCE_SKELETON}` | /Game/TraversalSystem/Animations/MixamoRetarget/YBot_Skeleton |
| `${MONTAGE_ROOT}` | /Game/TraversalSystem/Animations/Montages |
| `${TEMPLATE_FOOT_CONTROL_RIG}` | Read the existing Control Rig Class on the duplicated template ABP_Manny |
| `${BONE_ROOT}` | root |
| `${BONE_PELVIS}` | pelvis |
| `${BONE_HEAD}` | head |
| `${BONE_UPPER_BODY}` | spine_01 (inferred host upper-body branch) |
| `${BONE_IK_FOOT_ROOT}` | ik_foot_root |
| `${BONE_IK_HAND_ROOT}` | ik_hand_root |
| `${BONE_IK_HAND_GUN}` | ik_hand_gun |
| `${BONE_WEAPON_R}` | ik_hand_gun (alias of BONE_IK_HAND_GUN) |
| `${BONE_WEAPON_L}` | unused by CORE; bind a validated left weapon socket if a host consumes it |
| `${IK_REFERENCE_MODE}` | baked |
| `${HAND_JOINT_TARGET_R}` | (-248.0, 97.0, 41.7) |
| `${HAND_JOINT_TARGET_L}` | (115.0, 95.3, 154.5) |
| `${CLIMB_KNEE_TARGET_R}` | (-32.3, 23.8, 112.0) |
| `${CLIMB_KNEE_TARGET_L}` | (38.6, 44.7, 118.1) |
| `${BONE_HAND_L}` | hand_l |
| `${BONE_HAND_R}` | hand_r |
| `${BONE_FOOT_L}` | foot_l |
| `${BONE_FOOT_R}` | foot_r |
| `${BONE_CLAVICLE_L}` | clavicle_l |
| `${BONE_CLAVICLE_R}` | clavicle_r |
| `${BONE_THIGH_L}` | thigh_l |
| `${BONE_THIGH_R}` | thigh_r |
| `${BONE_IK_HAND_L}` | ik_hand_l |
| `${BONE_IK_HAND_R}` | ik_hand_r |
| `${BONE_IK_FOOT_L}` | ik_foot_l |
| `${BONE_IK_FOOT_R}` | ik_foot_r |

Verify all FK/IK bindings. The course head query displays Head. Resolve the actual head bone or an equivalent socket with the same pose height. Copy the ground rig class binding from the existing template Control Rig node. Mixamo inputs and generated FKControlRig are authoring assets.

For a substitute profile, validate the mesh, skeleton, root displacement, IK parent hierarchy, component-space poles, world effectors and direction-arrow placement. The baked mode uses contact tracks authored on the target sequences. The runtime_copy mode inserts the CORE06 animation layer and checks the five equivalent transforms before the climb solve.

## PROFILE_LYRA

Apply OPT01 bindings only in the migrated project. Read the driving mesh from the live Shooter pawn, the locomotion assets from the active host layers and the procedural fixup from the driving AnimBP. Keep the migrated traversal animation and montage roots. Use baked IK for migrated sequences. Validate the inherited bone names on the Lyra skeleton. Use the two poles observed in OPT01. Treat the other inherited pole values as CORE06 seeds and read them back or fit them at ledge contact.

## Hook map

| Anchor | Producer | Signature and fallback |
|---|---|---|
| `[HOOK:InitializeTraversal]` | CORE02 | InitializeReferences(CharacterReference: Character, MotionWarpingComponent: Motion Warping Component, CameraComponent: Camera Component) -> void. Default Character BeginPlay before input, after Anim Instance is available. |
| `[HOOK:PreTraversalAttempt]` | CORE07 | CanStartTraversal() -> Boolean. true |
| `[HOOK:TraversalQueries]` | CORE03 | DetectWall, GridScanForHitResults, MeasureWall and ResetTraversalResults; shared hit/dimension fields. Use CORE03 synchronous Visibility queries. |
| `[HOOK:PlayTraversalAction]` | CORE04 | SetTraversalAction(NewTraversalAction: Gameplay Tag) -> void. Set NoAction for a clean reset; no montage if idle. |
| `[HOOK:TraversalFullBodySlot]` | CORE04 | DefaultGroup.FullBody; local pose in/out. Pass incoming pose when no montage plays. |
| `[HOOK:ClimbStateMachine]` | CORE05 | Cached local pose Climb; keyed by exact traversal direction and style tags. On unbound host install the core state machine and cache. |
| `[HOOK:GroundControlRig]` | CORE05 | Control Rig pose branch gated by FreeRoam AND NOT IsFalling. Pass the cached pose when disabled. |
| `[HOOK:PostTraversalMontageBeforeFinalCache]` | CORE05 | Slot output local pose -> Climb_IK(InPose) -> FinalCache. Directly cache the slot output until the layer is installed. |
| `[HOOK:CopyIKBones]` | CORE06 | CopyToIKBones(InPose_0: Pose) -> Pose. Use baked sequences and bypass the copy layer. |
| `[HOOK:ClimbIKLegPoses]` | CORE06 | Local pose outputs for right/left thigh branch inputs 2/3. Gate each branch by exact foot curve plus BracedClimb. |
| `[HOOK:AdjustIKNotifyEnd]` | CORE04 | AN_AdjustIK.ReceivedNotifyEnd(MeshComp, Animation, EventReference) -> Boolean; instance Left: Boolean. Shell returns false until CORE06 wires one hand and one leg update. |
| `[HOOK:ClimbMovementIK]` | CORE06 | ClimbMovementIK() -> void. Update only in exact Climb. |
| `[HOOK:TraversalTickAfterExistingFirstSequenceBranch]` | CORE07 | TickGraph.Sequence.Then 1 -> ClimbMovementIK.Execute. Run the supplied climb solver after the ground/automatic probe stage. |
| `[HOOK:HopCandidateScanned]` | CORE07 | FindHopLocation.Then; WallTopResult Hit Result. On miss retain the current ledge and dispatch no action. |
| `[HOOK:RouteTraversalAction]` | CORE07 | TriggerTraversalAction(JumpAction: Boolean) -> void. IA_Jump.Started on default host; airborne auto-check sends false. |
| `[HOOK:RouteMovementInput]` | CORE05 | AddMovementInput(ScaleValue: Float, Front: Boolean); ResetMovement(). Template IA_Move sends X/right then Y/front and releases axes. |
| `[HOOK:RouteDropInput]` | CORE05 | DropFromClimb() -> void. IA_DropFromClimb.Started via C on the default host. |
| `[HOOK:TraversalOwnershipReleased]` | CORE08 | Release traversal movement/collision/rotation lease, state/action and late montage callbacks. Use default-character FreeRoam restoration without a third-party owner. |

## State ownership

| Priority | Owner | Condition | Policy |
|---|---|---|---|
| 100 | Host exclusive state | Ragdoll, death or unpossess | Host claims movement, collision, root motion and animation. Reject new traversal. |
| 20 | TraversalComponent | ReadyToClimb, Climb, Mantle or Vault | Flying and No Collision. Montage or anchored shimmy controls root placement. Only Climb entry stops movement immediately. |
| 0 | Host locomotion | FreeRoam with permission open | Normal host movement. The default Character restores Walking and Query and Physics. Evaluate the template ground rig when grounded. |

Default playback enters the asset InState, updates the warp targets and plays. On Blend Out apply that asset's OutState and set NoAction. On Drop enter FreeRoam and lock automatic reacquisition for 0.5 seconds. Airborne scans require FreeRoam, permission, no drop lock and NoAction. Component tags are authoritative. The animation instance receives copies through I_Traversal_ABP.

[ROBUSTNESS_GUARD] External integration keeps one active traversal claim and associates callbacks with that claim and the selected data asset. A current callback may release once. For external preemption, close permission and invalidate the claim before interrupting the montage. Clear traversal state/action, stop shimmy, then let the exclusive host write movement and collision. Discard late callbacks tied to the released claim. During exclusive ownership, publish FreeRoam and NoAction without applying the default Walking or collision setters. On ordinary external exit use the host's current valid locomotion policy.

## Reconciliation decisions

- Episode 053 supplies the final relocated runtime paths. Use the UE 5.4+ exported animations and the later left-hop package spelling consumed by the montage picker.
- Episodes 056, 067, 082 and 096 establish the Braced offsets. Jump Warp 1 X = -42. Shimmy backward = 35. Falling Warp 2 X = -42. Down/Left/Right hop Warp 1 X = -30/-42/-42.
- Episode 100 edits NewRow_22 in place from `Traversal.Action.Vaule` to `Traversal.Action.Vault`. `Traversal.State.Vault` is the separate state. The composed build binds playback, asset tracks and notify links to DefaultGroup.FullBody. Recorded course assets used DefaultGroup.DefaultSlot.
- Preserve BalanceWarp alongside the final Top/Depth/Vault targets. Inherited free-hang and falling montages consume BalanceWarp at the top hit plus Warp 2 offset.
- Episode 101 shares the hanging clearance gate between grounded and airborne routes. Episode 102 gives each adjustment instance a side. Episode 103 provides runtime IK copying for profiles that require it.
- The composed host routes Drop through a dedicated Enhanced Input action. The final integration guards clear scan outputs, check blocking hits before consuming them, and preserve the prior ledge/style on a rejected hop. These guards supplement the course wiring.
- Sandbox level replays, replaced diagnostic actions, the temporary IK preview and older manual retargeting are evidence context.

## Verification conventions

- A marks an automation-capable assertion. Compile and read back exact assets, parameters, connections, tag cases and hooks. Resolve evidence grades and record fitting decisions.
- M marks a PIE test. Capture input, state/action changes, hit blocking flags, target transforms, montage callbacks and final movement/collision ownership. Include success, blocked geometry and a clean exit.
- Completion of this specification requires passing text validation. In-engine acceptance requires running the module checks in the reconstructed project.
