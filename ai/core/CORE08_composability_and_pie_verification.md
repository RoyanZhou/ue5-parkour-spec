# CORE08 Compose with the host and verify in PIE

## META

```yaml
spec: UE5-SPEC/2.0
id: CORE08
required: true
domain: composability_and_pie_verification
source_episodes: [34, 37, 42, 52, 59, 61, 68, 73, 78, 79, 87, 90, 91, 100, 101, 102, 103]
target_engine: "UE 5.4+"
profile_mode: parameterized
```

## REQUIRES

- CORE01, CORE02, CORE03, CORE04, CORE05, CORE06, CORE07 and all applicable component, input, animation and state hooks in contracts.json.

## PROVIDES

- Default playable input mounting, external host binding sequence, arbitration handoff, and integrated edit/readback and PIE acceptance.

## ASSETS_USED

- `core.input.ia_drop_from_climb`
- `core.input.imc_traversal`
- `core.resource.traversal_tags`
- `core.template.ia_jump`
- `core.template.ia_look`
- `core.template.ia_move`
- `core.template.imc_default`
- `core.template.mannequin_skeleton`
- `core.template.manny_simple`
- `core.template.thirdperson_character`
- `core.template.thirdperson_map`
- `core.traversal.anim_interface`
- `core.traversal.animation_blueprint`
- `core.traversal.component`
- `pk.u01.mi_grid_gray`
- `pk.u01.sm_cube`

## SPEC

### Mount the default host

1. Start from the compiled third-person project. Confirm the local controller owns the pawn, the Mesh uses the traversal Anim Instance, and InitializeReferences has cached the host references. Bind [HOOK:InitializeTraversal] if the host has a different BeginPlay path. Gate tick and input until that initialization finishes.
2. Use the template IMC_Default at priority 0 for Move, Look and Jump. Preserve the template key, ordered modifier and trigger rows from the active engine version. The course confirms Axis2D IA_Move with X = right and Y = forward, W/S = +Y/-Y, D/A = +X/-X. It uses digital IA_Jump.Started for traversal. IA_Look is unchanged in the template. Read the active context data, including the gamepad rows, before adapting it.
3. Create IA_DropFromClimb as Digital (bool), with no action triggers or modifiers. In IMC_Traversal map C with empty trigger and modifier arrays. Add IMC_Traversal to the owning player's Enhanced Input Local Player Subsystem at priority 10 alongside IMC_Default and remove it on unpossess. Bind IA_DropFromClimb.Started to TraversalComponent.DropFromClimb at [HOOK:RouteDropInput]. [COURSE_LITERAL] C Pressed was a raw event. The action and context translate that binding into an independent mapping.
4. Check [HOOK:RouteTraversalAction] and [HOOK:RouteMovementInput]. The default host routes existing Jump and Move through the component adapters. Replace the old direct Jump/StopJumping and Add Movement Input event chain so one request has one handler. Preserve Look and the template mapping. An external host routes equivalent semantic actions as described below.

### Mount on an external Locomotion Core

1. Attach one TraversalComponent to the external ACharacter and provide mesh, capsule, movement, MotionWarping and camera references to initialization. Resolve [HOOK:InitializeTraversal] on that Character's startup. Forward gameplay tag and limb messages to the instance evaluating the traversal pose graph. On an Anim Class change, reacquire the Anim Instance and republish current values before allowing input to resume.
2. Register DefaultGroup.FullBody and use [HOOK:TraversalFullBodySlot] after the final host locomotion/upper-body pose including any linked layers. Feed the host locomotion pose into the Main States equivalent in FreeRoam. Use [HOOK:ClimbStateMachine] for the anchored pose. Insert Climb_IK at [HOOK:PostTraversalMontageBeforeFinalCache] and add [HOOK:CopyIKBones] only for the runtime copy profile. Locomotion Control Rig and ground foot placement run only in grounded FreeRoam at [HOOK:GroundControlRig]. Claim only one montage slot for traversal.
3. Adapt the host's Move Triggered and release values to its existing ground logic and the traversal axis cache. During active traversal, pass X then Y to TraversalComponent.AddMovementInput and suppress host movement, rotation and root-motion writes. On release call ResetMovement while retaining any required host release bookkeeping. Add no duplicate Move handlers. Route the host's explicit jump/traversal request at [HOOK:RouteTraversalAction] and consume the host jump once. For a normal-jump fallback implement the same Character Jump semantics. Keep Drop in its own context or bind a conflict-free host action.
4. Implement [HOOK:PreTraversalAttempt] from the host's permission and exclusive state. If a higher-priority state starts mid-traversal, apply the release adapter at [HOOK:TraversalOwnershipReleased] as specified in the protocol. This anchor owns the host handoff, using the CORE02 state settings and the CORE04 montage callbacks. In ALS, pause the locomotion movement mode/rotation writer while TraversalState is active. Resume that writer only at release.

### Reproduce the PIE fixtures

- In a test map use static simple Visibility blockers and a floor. Build a supported ledge, an overhang for free hang, a shallow platform with a distinct rear edge and landing, and wall blockers at lateral and overhead clearance volumes. Adjust dimensions to exercise the CORE07 thresholds and retain both positive and negative controls. Fixture transforms outside individual S1 Details are unobserved. Use measured heights and distances from the runtime hit points to set the thresholds.
- Capture for each test the input event, exact action/state tags, capsule collision and movement mode, four hit blocking flags, selected data asset, montage slot and callbacks. Record accepted hits and warp transform locations before the player starts. For an IK case record the curve values and left/right goal values at each notify end. Disable temporary drawing after the check.


## VERIFY

- A. Check virtual paths, plugin enablement, one FullBody slot, all asset references, graph compilation, and contract consumers. Inspect both input mapping priorities and registered host bindings.
- M. Run normal move/look/jump and the full grounded grab, falling grab, drop, shimmy, hop, climb-up, mantle and vault cases. Include right and left hop variants and check the same-side hand and leg update counts.
- M. Run a failed attempt after a valid attempt and a miss during an airborne auto-check. Confirm no stale hit is consumed and no synthetic jump starts.
- M. Compose with a host movement writer. Verify the writer yields during all four active traversal states. Start ragdoll or death during a traversal montage and verify ownership is handed to the host once with no late override.
- M. Repossess and repeat an input after reinitialization. Profile bindings and input handlers must resolve once on the active pawn.
