# CORE06 Solve side-specific climb contacts

## META

```yaml
spec: UE5-SPEC/2.0
id: CORE06
required: true
domain: climb_hand_and_leg_ik
source_episodes: [69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 90, 102, 103]
target_engine: "UE 5.4+"
profile_mode: parameterized
```

## REQUIRES

- CORE01, CORE02, CORE03, CORE04, CORE05, bpi.traversal_state, [HOOK:PostTraversalMontageBeforeFinalCache], the profile bone bindings and matching montage/loop curves.

## PROVIDES

- Climb_IK arm and leg layer, six IK setters, hand and leg contact functions, AN_AdjustIK side callback, ClimbMovementIK and the profile-selectable CopyToIKBones layer.

## ASSETS_USED

- `core.anim.braced_idle`
- `core.anim.braced_jump_to_climb`
- `core.anim.free_hang_jump_to_climb`
- `core.montage.braced_climb_hop_down`
- `core.montage.braced_climb_hop_left`
- `core.montage.braced_climb_hop_left_up`
- `core.montage.braced_climb_hop_right`
- `core.montage.braced_climb_hop_right_up`
- `core.montage.braced_climb_hop_up`
- `core.montage.braced_falling_climb`
- `core.montage.braced_jump_to_climb`
- `core.montage.free_hang_hop_down`
- `core.montage.free_hang_hop_left`
- `core.montage.free_hang_hop_right`
- `core.montage.free_hang_jump_to_climb`
- `core.montage.freehang_falling_climb`
- `core.notify.adjust_ik`
- `core.resource.traversal_tags`
- `core.template.mannequin_skeleton`
- `core.template.manny_simple`
- `core.traversal.anim_interface`
- `core.traversal.animation_blueprint`
- `core.traversal.component`

## SPEC

### 1. Bind the mannequin profile and hand interface

Resolve all arm bones and elbow targets through PROFILE_DEFAULT. Fit replacement elbow targets in component space. Apply the measured wrist rotation offsets from the hand solvers below.

Ep069. Add these members in `I_Traversal_ABP` and implement in `${ABP_ASSET}`. Each interface definition has a single specified input and an output `Return` (Boolean). Implementation leaves the return literal false. Callers ignore the returned Boolean.

| Function | Input (internal name) | Type | AnimBP variable | Interpolation |
|---|---|---|---|---|
| SetLeftHandClimbLocation | NewLeftHandClimbLocation | Vector | LeftHandClimbLocation | VInterp To |
| SetRightHandClimbLocation | NewRightHandClimbLocation | Vector | RightHandClimbLocation | VInterp To |
| SetLeftHandClimbRotation | NewLeftHandClimbRotation | Rotator | LeftHandClimbRotation | RInterp To |
| SetRightHandClimbRotation | NewRightHandClimbRotation | Rotator | RightHandClimbRotation | RInterp To |

Create the four AnimBP member variables with default zero vector or zero rotator (frame_verified in the variable Details panels). The interpolators read the stored value and live world delta on each setter call.

```yaml
graph: "${ABP_ASSET}.SetLeftHandClimbLocation"
purpose: "Interpolate and store the left hand climb location."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","outputs":["New Left Hand Climb Location"]}
  N2: {"type":"Get Left Hand Climb Location"}
  N3: {"type":"Get Traversal State"}
  N4: {"type":"Equal (Gameplay Tag)","inputs":{"B":"Traversal.State.Climb"}}
  N5: {"type":"Select Float","inputs":{"A":15,"B":500}}
  N6: {"type":"Get World Delta Seconds"}
  N7: {"type":"VInterp To"}
  N8: {"type":"Set Left Hand Climb Location"}
  N9: {"type":"Return Node","inputs":{"Return":false}}
exec:
  - "N1.Then -> N8.Execute"
  - "N8.Then -> N9.Execute"
data:
  - "N1.New Left Hand Climb Location -> N7.Target"
  - "N2.Left Hand Climb Location -> N7.Current"
  - "N3.Traversal State -> N4.A"
  - "N4.Return Value -> N5.Pick A"
  - "N5.Return Value -> N7.Interp Speed"
  - "N6.Return Value -> N7.Delta Time"
  - "N7.Return Value -> N8.Left Hand Climb Location"
```

```yaml
graph: "${ABP_ASSET}.SetLeftHandClimbRotation"
purpose: "Interpolate and store the left hand climb rotation."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","outputs":["New Left Hand Climb Rotation"]}
  N2: {"type":"Get Left Hand Climb Rotation"}
  N3: {"type":"Get Traversal State"}
  N4: {"type":"Equal (Gameplay Tag)","inputs":{"B":"Traversal.State.Climb"}}
  N5: {"type":"Select Float","inputs":{"A":15,"B":500}}
  N6: {"type":"Get World Delta Seconds"}
  N7: {"type":"RInterp To"}
  N8: {"type":"Set Left Hand Climb Rotation"}
  N9: {"type":"Return Node","inputs":{"Return":false}}
exec:
  - "N1.Then -> N8.Execute"
  - "N8.Then -> N9.Execute"
data:
  - "N1.New Left Hand Climb Rotation -> N7.Target"
  - "N2.Left Hand Climb Rotation -> N7.Current"
  - "N3.Traversal State -> N4.A"
  - "N4.Return Value -> N5.Pick A"
  - "N5.Return Value -> N7.Interp Speed"
  - "N6.Return Value -> N7.Delta Time"
  - "N7.Return Value -> N8.Left Hand Climb Rotation"
```

```yaml
graph: "${ABP_ASSET}.SetRightHandClimbLocation"
purpose: "Interpolate and store the right hand climb location."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","outputs":["New Right Hand Climb Location"]}
  N2: {"type":"Get Right Hand Climb Location"}
  N3: {"type":"Get Traversal State"}
  N4: {"type":"Equal (Gameplay Tag)","inputs":{"B":"Traversal.State.Climb"}}
  N5: {"type":"Select Float","inputs":{"A":15,"B":500}}
  N6: {"type":"Get World Delta Seconds"}
  N7: {"type":"VInterp To"}
  N8: {"type":"Set Right Hand Climb Location"}
  N9: {"type":"Return Node","inputs":{"Return":false}}
exec:
  - "N1.Then -> N8.Execute"
  - "N8.Then -> N9.Execute"
data:
  - "N1.New Right Hand Climb Location -> N7.Target"
  - "N2.Right Hand Climb Location -> N7.Current"
  - "N3.Traversal State -> N4.A"
  - "N4.Return Value -> N5.Pick A"
  - "N5.Return Value -> N7.Interp Speed"
  - "N6.Return Value -> N7.Delta Time"
  - "N7.Return Value -> N8.Right Hand Climb Location"
```

```yaml
graph: "${ABP_ASSET}.SetRightHandClimbRotation"
purpose: "Interpolate and store the right hand climb rotation."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry","outputs":["New Right Hand Climb Rotation"]}
  N2: {"type":"Get Right Hand Climb Rotation"}
  N3: {"type":"Get Traversal State"}
  N4: {"type":"Equal (Gameplay Tag)","inputs":{"B":"Traversal.State.Climb"}}
  N5: {"type":"Select Float","inputs":{"A":15,"B":500}}
  N6: {"type":"Get World Delta Seconds"}
  N7: {"type":"RInterp To"}
  N8: {"type":"Set Right Hand Climb Rotation"}
  N9: {"type":"Return Node","inputs":{"Return":false}}
exec:
  - "N1.Then -> N8.Execute"
  - "N8.Then -> N9.Execute"
data:
  - "N1.New Right Hand Climb Rotation -> N7.Target"
  - "N2.Right Hand Climb Rotation -> N7.Current"
  - "N3.Traversal State -> N4.A"
  - "N4.Return Value -> N5.Pick A"
  - "N5.Return Value -> N7.Interp Speed"
  - "N6.Return Value -> N7.Delta Time"
  - "N7.Return Value -> N8.Right Hand Climb Rotation"
notes:
  - "evidence: inferred for the offscreen Select Float inputs, from the duplicated left rotation speed subgraph and the visible wire into Interp Speed."
```

### Foot-location interface and storage

Add non-pure functions to `I_Traversal_ABP` with one Vector input and one Boolean output named `Return`. The pins `New Left Foot Location` and `New Right Foot Location` have serialized names `NewLeftFootLocation` and `NewRightFootLocation`. Implement both as functions in `${ABP_ASSET}`. Add Vector member variables `LeftFootClimbLocation` and `RightFootClimbLocation`. Their observed default preview values are (0, 0, 0). Keep each Boolean result as a literal, with no Vector data edge into that pin. The left unchecked value is visible during authoring. The right output is unchecked in the interface and has no visible wire in the implementation. Preserve the Boolean default on the right, with `evidence: inferred` for its literal in the implementation. Callers in this unit leave both Boolean results unused.

Strands that access one function input through a local getter are represented by the entry pin. Reroute nodes are elided.

```yaml
graph: "${ABP_ASSET}.SetRightFootLocation"
purpose: "Interpolate and store the right world-space foot target."
evidence: frame_verified
nodes:
  Entry: {"type":"Set Right Foot Location","outputs":{"New Right Foot Location":"Vector"}}
  Current: {"type":"Get Right Foot Climb Location","pure":true}
  Delta: {"type":"Get World Delta Seconds","pure":true}
  State: {"type":"Get Traversal State","pure":true}
  IsClimb: {"type":"Equal (Gameplay Tag)","pure":true,"inputs":{"B":"Traversal.State.Climb"}}
  Speed: {"type":"Select Float","pure":true,"inputs":{"A":15,"B":500}}
  Interp: {"type":"VInterp To","pure":true}
  Store: {"type":"Set Right Foot Climb Location"}
  Return: {"type":"Return Node","inputs":{"Return":false},"evidence":"inferred"}
exec:
  - "Entry.Then -> Store.Execute"
  - "Store.Then -> Return.Execute"
data:
  - "Entry.New Right Foot Location -> Interp.Target"
  - "Current.Right Foot Climb Location -> Interp.Current"
  - "Delta.Return Value -> Interp.Delta Time"
  - "State.Traversal State -> IsClimb.A"
  - "IsClimb.Return Value -> Speed.Pick A"
  - "Speed.Return Value -> Interp.Interp Speed"
  - "Interp.Return Value -> Store.Right Foot Climb Location"
notes:
  - "The interpolated Vector terminates at the member setter. Pick A is true only in Traversal.State.Climb."
```

```yaml
graph: "${ABP_ASSET}.SetLeftFootLocation"
purpose: "Interpolate and store the left world-space foot target."
evidence: frame_verified
nodes:
  Entry: {"type":"Set Left Foot Location","outputs":{"New Left Foot Location":"Vector"}}
  Current: {"type":"Get Left Foot Climb Location","pure":true}
  Delta: {"type":"Get World Delta Seconds","pure":true}
  State: {"type":"Get Traversal State","pure":true}
  IsClimb: {"type":"Equal (Gameplay Tag)","pure":true,"inputs":{"B":"Traversal.State.Climb"}}
  Speed: {"type":"Select Float","pure":true,"inputs":{"A":15,"B":500}}
  Interp: {"type":"VInterp To","pure":true}
  Store: {"type":"Set Left Foot Climb Location"}
  Return: {"type":"Return Node","inputs":{"Return":false}}
exec:
  - "Entry.Then -> Store.Execute"
  - "Store.Then -> Return.Execute"
data:
  - "Entry.New Left Foot Location -> Interp.Target"
  - "Current.Left Foot Climb Location -> Interp.Current"
  - "Delta.Return Value -> Interp.Delta Time"
  - "State.Traversal State -> IsClimb.A"
  - "IsClimb.Return Value -> Speed.Pick A"
  - "Speed.Return Value -> Interp.Interp Speed"
  - "Interp.Return Value -> Store.Left Foot Climb Location"
notes:
  - "The interpolated Vector terminates at the member setter. Pick A is true only in Traversal.State.Climb."
```

### Compose the final four-limb layer

```yaml
graph: "${ABP_ASSET}.AnimGraph"
purpose: "Insert hand IK at the montage output."
evidence: frame_verified
nodes:
  N1: {"type":"State Machine","name":"Main States","existing":true}
  N2: {"type":"Slot","existing":true,"settings":{"group":"DefaultGroup","slot":"FullBody"}}
  N3: {"type":"Linked Anim Layer","layer":"Climb_IK","binding":"self"}
  N4: {"type":"Save Cached Pose","cache":"FinalCache","existing":true}
exec: []
data:
  - "N1.Pose -> N2.Source"
  - "N2.Pose -> N3.In Pose"
  - "N3.Pose -> N4.Pose"
notes:
  - "[HOOK:PostTraversalMontageBeforeFinalCache]"
  - "Other state machine internals and downstream consumers are outside this patch."
  - "Replace the identity Slot-to-FinalCache connection at [HOOK:PostTraversalMontageBeforeFinalCache]."
```

```yaml
graph: "${ABP_ASSET}.Climb_IK"
purpose: "Apply independent IK pose chains under each clavicle and thigh."
evidence: frame_verified
nodes:
  N1: {"type":"Input Pose","name":"InPose"}
  N2: {"type":"Save Cached Pose","cache":"ClimbIKBasePose"}
  N3: {"type":"Use Cached Pose","cache":"ClimbIKBasePose"}
  N4: {"type":"Layered blend per bone","inputs":{"Blend Weights 0":1,"Blend Weights 1":1,"Blend Weights 2":1,"Blend Weights 3":1},"settings":{"Blend Mode":"Branch Filter","Layer Setup":[{"Bone Name":"${BONE_CLAVICLE_R}","Blend Depth":0},{"Bone Name":"${BONE_CLAVICLE_L}","Blend Depth":0},{"Bone Name":"${BONE_THIGH_R}","Blend Depth":0},{"Bone Name":"${BONE_THIGH_L}","Blend Depth":0}],"Mesh Space Rotation Blend":false,"Mesh Space Scale Blend":false,"Curve Blend Option":"Override","Blend Root Motion Based on Root Bone":true}}
  N5: {"type":"Output Pose","name":"Climb_IK"}
  N6: {"type":"Use Cached Pose","cache":"ClimbIKBasePose"}
  N7: {"type":"Local To Component"}
  N8: {"type":"Transform (Modify) Bone","inputs":{"Alpha":1},"settings":{"Bone to Modify":"${BONE_HAND_R}","Translation Mode":"Ignore","Scale Mode":"Ignore","Rotation Mode":"Replace Existing","Rotation Space":"World Space"}}
  N9: {"type":"Two Bone IK","inputs":{"Alpha":1,"Joint Target Location":"${HAND_JOINT_TARGET_R}"},"settings":{"IKBone":"${BONE_HAND_R}","Start Stretch Ratio":1,"Max Stretch Scale":1.4,"Allow Stretching":true,"Maintain Effector Rel Rot":false,"Allow Twist":true,"Effector Location Space":"World Space","Joint Target Location Space":"Component Space","Enable Debug Draw":false}}
  N10: {"type":"Component To Local"}
  N11: {"type":"Use Cached Pose","cache":"ClimbIKBasePose"}
  N12: {"type":"Blend Poses by bool","inputs":{"True Blend Time":0.1,"False Blend Time":0.1}}
  N13: {"type":"Get Curve Value","inputs":{"Target":"self","Curve Name":"RightHandIK"}}
  N14: {"type":"Equal (Float)","inputs":{"B":1}}
  N15: {"type":"Get Right Hand Climb Rotation"}
  N30: {"type":"Get Right Hand Climb Location"}
  N16: {"type":"Use Cached Pose","cache":"ClimbIKBasePose"}
  N17: {"type":"Local To Component"}
  N18: {"type":"Transform (Modify) Bone","inputs":{"Alpha":1},"settings":{"Bone to Modify":"${BONE_HAND_L}","Translation Mode":"Ignore","Scale Mode":"Ignore","Rotation Mode":"Replace Existing","Rotation Space":"World Space"}}
  N19: {"type":"Two Bone IK","inputs":{"Alpha":1,"Joint Target Location":"${HAND_JOINT_TARGET_L}"},"settings":{"IKBone":"${BONE_HAND_L}","Start Stretch Ratio":1,"Max Stretch Scale":1.4,"Allow Stretching":true,"Maintain Effector Rel Rot":false,"Allow Twist":true,"Effector Location Space":"World Space","Joint Target Location Space":"Component Space","Enable Debug Draw":false}}
  N20: {"type":"Component To Local"}
  N21: {"type":"Use Cached Pose","cache":"ClimbIKBasePose"}
  N22: {"type":"Blend Poses by bool","inputs":{"True Blend Time":0.1,"False Blend Time":0.1}}
  N23: {"type":"Get Curve Value","inputs":{"Target":"self","Curve Name":"LeftHandIK"}}
  N24: {"type":"Equal (Float)","inputs":{"B":1}}
  N25: {"type":"Get Left Hand Climb Rotation"}
  N31: {"type":"Get Left Hand Climb Location"}
  RTrueBase: {"type":"Use Cached Pose","name":"ClimbIKBasePose"}
  RFalseBase: {"type":"Use Cached Pose","name":"ClimbIKBasePose"}
  RToComponent: {"type":"Local To Component"}
  RLocation: {"type":"Get Right Foot Climb Location","pure":true}
  RIK: {"type":"Two Bone IK","inputs":{"Alpha":1,"Joint Target Location":"${CLIMB_KNEE_TARGET_R}"},"details":{"IKBone":"${BONE_FOOT_R}","Enable Debug Draw":false,"Allow Stretching":true,"Start Stretch Ratio":1,"Max Stretch Scale":1.4,"Maintain Effector Rel Rot":false,"Allow Twist":true,"Effector Location Space":"World Space","Joint Target Location Space":"Component Space","Alpha Input Type":"Float Value","LOD Threshold":-1,"On Initial Update":"None","On Become Relevant":"None","On Update":"None"}}
  RToLocal: {"type":"Component To Local"}
  RCurve: {"type":"Get Curve Value","pure":true,"inputs":{"Target":"self","Curve Name":"RightFootIK"}}
  RCurveOn: {"type":"Equal (Float)","pure":true,"inputs":{"B":1}}
  RStyle: {"type":"Get Climb Style","pure":true}
  RBraced: {"type":"Equal (Gameplay Tag)","pure":true,"inputs":{"B":"Traversal.ClimbStyle.BracedClimb"}}
  RAnd: {"type":"AND Boolean","pure":true}
  RBlend: {"type":"Blend Poses by bool","inputs":{"True Blend Time":0.1,"False Blend Time":0.1},"details":{"Transition Type":"Standard Blend"}}
  LTrueBase: {"type":"Use Cached Pose","name":"ClimbIKBasePose"}
  LFalseBase: {"type":"Use Cached Pose","name":"ClimbIKBasePose"}
  LToComponent: {"type":"Local To Component"}
  LLocation: {"type":"Get Left Foot Climb Location","pure":true}
  LIK: {"type":"Two Bone IK","inputs":{"Alpha":1,"Joint Target Location":"${CLIMB_KNEE_TARGET_L}"},"details":{"IKBone":"${BONE_FOOT_L}","Enable Debug Draw":false,"Allow Stretching":true,"Start Stretch Ratio":1,"Max Stretch Scale":1.4,"Maintain Effector Rel Rot":false,"Allow Twist":true,"Effector Location Space":"World Space","Joint Target Location Space":"Component Space","Alpha Input Type":"Float Value","LOD Threshold":-1,"On Initial Update":"None","On Become Relevant":"None","On Update":"None"}}
  LToLocal: {"type":"Component To Local"}
  LCurve: {"type":"Get Curve Value","pure":true,"inputs":{"Target":"self","Curve Name":"LeftFootIK"}}
  LCurveOn: {"type":"Equal (Float)","pure":true,"inputs":{"B":1}}
  LStyle: {"type":"Get Climb Style","pure":true}
  LBraced: {"type":"Equal (Gameplay Tag)","pure":true,"inputs":{"B":"Traversal.ClimbStyle.BracedClimb"}}
  LAnd: {"type":"AND Boolean","pure":true}
  LBlend: {"type":"Blend Poses by bool","inputs":{"True Blend Time":0.1,"False Blend Time":0.1},"details":{"Transition Type":"Standard Blend"}}
exec: []
data:
  - "N1.Pose -> N2.Pose"
  - "N3.Pose -> N4.Base Pose"
  - "N4.Pose -> N5.Result"
  - "N6.Pose -> N7.Pose"
  - "N7.Component Pose -> N8.Component Pose"
  - "N15.Right Hand Climb Rotation -> N8.Rotation"
  - "N8.Component Pose -> N9.Component Pose"
  - "N30.Right Hand Climb Location -> N9.Effector Location"
  - "N9.Component Pose -> N10.Component Pose"
  - "N10.Pose -> N12.True Pose"
  - "N11.Pose -> N12.False Pose"
  - "N13.Return Value -> N14.A"
  - "N14.Return Value -> N12.Active Value"
  - "N12.Pose -> N4.Blend Poses 0"
  - "N16.Pose -> N17.Pose"
  - "N17.Component Pose -> N18.Component Pose"
  - "N25.Left Hand Climb Rotation -> N18.Rotation"
  - "N18.Component Pose -> N19.Component Pose"
  - "N31.Left Hand Climb Location -> N19.Effector Location"
  - "N19.Component Pose -> N20.Component Pose"
  - "N20.Pose -> N22.True Pose"
  - "N21.Pose -> N22.False Pose"
  - "N23.Return Value -> N24.A"
  - "N24.Return Value -> N22.Active Value"
  - "N22.Pose -> N4.Blend Poses 1"
  - "RTrueBase.Pose -> RToComponent.Pose"
  - "RToComponent.Pose -> RIK.Component Pose"
  - "RLocation.Right Foot Climb Location -> RIK.Effector Location"
  - "RIK.Pose -> RToLocal.Pose"
  - "RToLocal.Pose -> RBlend.True Pose"
  - "RFalseBase.Pose -> RBlend.False Pose"
  - "RCurve.Return Value -> RCurveOn.A"
  - "RStyle.Climb Style -> RBraced.A"
  - "RCurveOn.Return Value -> RAnd.A"
  - "RBraced.Return Value -> RAnd.B"
  - "RAnd.Return Value -> RBlend.Active Value"
  - "RBlend.Pose -> N4.Blend Poses 2"
  - "LTrueBase.Pose -> LToComponent.Pose"
  - "LToComponent.Pose -> LIK.Component Pose"
  - "LLocation.Left Foot Climb Location -> LIK.Effector Location"
  - "LIK.Pose -> LToLocal.Pose"
  - "LToLocal.Pose -> LBlend.True Pose"
  - "LFalseBase.Pose -> LBlend.False Pose"
  - "LCurve.Return Value -> LCurveOn.A"
  - "LStyle.Climb Style -> LBraced.A"
  - "LCurveOn.Return Value -> LAnd.A"
  - "LBraced.Return Value -> LAnd.B"
  - "LAnd.Return Value -> LBlend.Active Value"
  - "LBlend.Pose -> N4.Blend Poses 3"
notes:
  - "The cache is shared by name. Each use node pulls the same input pose."
  - "The left modify-bone mode and space are evidence: inferred from the duplicated right node. Its bone and rotation wire were observed."
  - "[HOOK:ClimbIKLegPoses] Right and left thigh filters own blend inputs 2 and 3. Retain both wrist rotation transforms and the world-space hand effectors."
  - "Leg gates require FootIK curve == 1.0 and exact BracedClimb. Leg gates and hand effector routes are active in the final graph."
```

### 3. Calculate one hand on the traversal component

Ep071 and Ep073. Both public calls accept `LeftHand` (Boolean) and return no value. Each function owns its own locals `ClimbWallHitResult` and `ClimbTopHitResult` (Hit Result), `ClimbHandRotation` (Rotator), and `ClimbHandLocation` (Vector). They both write the pre-existing component member `WallRotation` after a successful wall probe. The zero-initialized hand rotation/location locals hold the result for the setter messages.

The drawings below collapse wire reroutes and may show one logical getter/break for repeated reads of the same variable. `Arg.Left Hand` also denotes the value of the local function-input getter. Arithmetic and comparison nodes use A/B for their corresponding compact pins. The hand-specific roll/pitch/yaw literals are the Manny profile values. For another profile, fit each offset from the grab pose's wrist world rotation relative to the frame established by `ReverseNormal` and verify contact with the wall.

`NextClimbHandIK` searches laterally from the existing ledge candidate and can try a new wall sample if the top sweep finds nothing. `UpdateHandIK` searches laterally from one animated IK bone, then tries the top search on the first valid moving-wall hit. If a search fails to find a usable top hit, no interface setters run for that hand.

```yaml
graph: "TraversalComponent.NextClimbHandIK"
purpose: "Resolve the grab position for one hand while preparing to climb."
evidence: frame_verified
nodes:
  Arg: {"type":"Function Entry","outputs":["Left Hand"]}
  State: {"type":"Get Traversal State"}
  IsState: {"type":"Equal (Gameplay Tag)","inputs":{"B":"Traversal.State.ReadyToClimb"}}
  Gate: {"type":"Branch"}
  WallLoop: {"type":"For Loop with Break","inputs":{"First Index":0,"Last Index":4}}
  IndexTimesTwo: {"type":"Multiply","inputs":{"B":2}}
  Next: {"type":"Get Next Climb Hit Result"}
  NextHit: {"type":"Break Hit Result"}
  HasNext: {"type":"Branch"}
  Lateral: {"type":"Subtract","inputs":{"A":8}}
  Sign: {"type":"Select Float","inputs":{"A":-1,"B":1}}
  Distance: {"type":"Multiply"}
  MoveRight: {"type":"Vector Move Right"}
  Backward: {"type":"Vector Move Backward","inputs":{"Move Value":20}}
  Forward: {"type":"Vector Move Forward","inputs":{"Move Value":20}}
  WallTrace: {"type":"Sphere Trace By Channel","inputs":{"Radius":5,"Trace Channel":"Visibility","Trace Complex":false,"Actors to Ignore":[],"Draw Debug Type":"None","Ignore Self":true}}
  SaveWall: {"type":"Set Climb Wall Hit Result"}
  WallHit: {"type":"Break Hit Result"}
  WallBlocking: {"type":"Branch"}
  Reverse: {"type":"Reverse Normal"}
  SetWallRotation: {"type":"Set Wall Rotation"}
  WallRotation: {"type":"Get Wall Rotation"}
  AddRight: {"type":"Add Rotator","inputs":{"Roll Value":270,"Pitch Value":270,"Yaw Value":0}}
  AddLeft: {"type":"Add Rotator","inputs":{"Roll Value":280,"Pitch Value":90,"Yaw Value":0}}
  SelectRot: {"type":"Select (Rotator)"}
  SaveRot: {"type":"Set Climb Hand Rotation"}
  TopLoop: {"type":"For Loop with Break","inputs":{"First Index":0,"Last Index":5}}
  Inside: {"type":"Vector Move Forward","inputs":{"Move Value":2}}
  IndexTimesFive: {"type":"Multiply","inputs":{"B":5}}
  Up: {"type":"Vector Move Up"}
  Down: {"type":"Vector Move Down","inputs":{"Move Value":75}}
  TopTrace: {"type":"Sphere Trace By Channel","inputs":{"Radius":2.5,"Trace Channel":"Visibility","Trace Complex":false,"Actors to Ignore":[],"Draw Debug Type":"None","Ignore Self":true}}
  TestTop: {"type":"Break Hit Result"}
  NotTopOverlap: {"type":"NOT Boolean"}
  AcceptTop: {"type":"AND Boolean"}
  TopBranch: {"type":"Branch"}
  TopSequence: {"type":"Sequence"}
  SaveTop: {"type":"Set Climb Top Hit Result"}
  TopHit: {"type":"Break Hit Result"}
  WristZ: {"type":"Vector Move Down","inputs":{"Move Value":9},"split_output":"Destination"}
  WallXY: {"type":"Break Vector"}
  MakeHand: {"type":"Make Vector"}
  SaveHand: {"type":"Set Climb Hand Location"}
  Left: {"type":"Branch"}
  Anim: {"type":"Get Anim Instance"}
  HandLocation: {"type":"Get Climb Hand Location"}
  HandRotation: {"type":"Get Climb Hand Rotation"}
  LeftLoc: {"type":"Set Left Hand Climb Location (Message)"}
  LeftRot: {"type":"Set Left Hand Climb Rotation (Message)"}
  RightLoc: {"type":"Set Right Hand Climb Location (Message)"}
  RightRot: {"type":"Set Right Hand Climb Rotation (Message)"}
exec:
  - "Arg.Then -> Gate.Execute"
  - "Gate.True -> HasNext.Execute"
  - "HasNext.True -> WallLoop.Execute"
  - "WallLoop.Loop Body -> WallTrace.Execute"
  - "WallTrace.Then -> SaveWall.Execute"
  - "SaveWall.Then -> WallBlocking.Execute"
  - "WallBlocking.True -> SetWallRotation.Execute"
  - "SetWallRotation.Then -> SaveRot.Execute"
  - "SaveRot.Then -> TopLoop.Execute"
  - "TopLoop.Loop Body -> TopTrace.Execute"
  - "TopTrace.Then -> TopBranch.Execute"
  - "TopBranch.True -> TopSequence.Execute"
  - "TopSequence.Then 0 -> TopLoop.Break"
  - "TopSequence.Then 1 -> WallLoop.Break"
  - "TopSequence.Then 2 -> SaveTop.Execute"
  - "SaveTop.Then -> SaveHand.Execute"
  - "SaveHand.Then -> Left.Execute"
  - "Left.True -> LeftLoc.Execute"
  - "LeftLoc.Then -> LeftRot.Execute"
  - "Left.False -> RightLoc.Execute"
  - "RightLoc.Then -> RightRot.Execute"
data:
  - "State.Traversal State -> IsState.A"
  - "IsState.Return Value -> Gate.Condition"
  - "WallLoop.Index -> IndexTimesTwo.A"
  - "Next.Next Climb Hit Result -> NextHit.Hit"
  - "NextHit.Blocking Hit -> HasNext.Condition"
  - "IndexTimesTwo.Return Value -> Lateral.B"
  - "Lateral.Return Value -> Distance.A"
  - "Arg.Left Hand -> Sign.Pick A"
  - "Sign.Return Value -> Distance.B"
  - "Distance.Return Value -> MoveRight.Move Value"
  - "NextHit.Impact Point -> MoveRight.Source"
  - "WallRotation.Wall Rotation -> MoveRight.Rotator"
  - "WallRotation.Wall Rotation -> Backward.Rotation"
  - "WallRotation.Wall Rotation -> Forward.Rotation"
  - "MoveRight.Destination -> Backward.Source"
  - "MoveRight.Destination -> Forward.Source"
  - "WallTrace.Out Hit -> SaveWall.Climb Wall Hit Result"
  - "Backward.Destination -> WallTrace.Start"
  - "Forward.Destination -> WallTrace.End"
  - "SaveWall.Climb Wall Hit Result -> WallHit.Hit"
  - "WallHit.Blocking Hit -> WallBlocking.Condition"
  - "WallHit.Impact Normal -> Reverse.Normal"
  - "Reverse.Reversed Normal -> SetWallRotation.Wall Rotation"
  - "WallRotation.Wall Rotation -> AddRight.Initial Rotation"
  - "WallRotation.Wall Rotation -> AddLeft.Initial Rotation"
  - "WallRotation.Wall Rotation -> Inside.Rotation"
  - "AddRight.Final Rotation -> SelectRot.False"
  - "AddLeft.Final Rotation -> SelectRot.True"
  - "Arg.Left Hand -> SelectRot.Index"
  - "Arg.Left Hand -> Left.Condition"
  - "SelectRot.Return Value -> SaveRot.Climb Hand Rotation"
  - "WallHit.Impact Point -> Inside.Source"
  - "WallHit.Impact Point -> WallXY.In Vec"
  - "Inside.Destination -> Up.Source"
  - "TopLoop.Index -> IndexTimesFive.A"
  - "IndexTimesFive.Return Value -> Up.Move Value"
  - "Up.Destination -> Down.Source"
  - "Up.Destination -> TopTrace.Start"
  - "Down.Destination -> TopTrace.End"
  - "TopTrace.Out Hit -> TestTop.Hit"
  - "TopTrace.Out Hit -> SaveTop.Climb Top Hit Result"
  - "TestTop.Blocking Hit -> AcceptTop.A"
  - "TestTop.Initial Overlap -> NotTopOverlap.A"
  - "NotTopOverlap.Return Value -> AcceptTop.B"
  - "AcceptTop.Return Value -> TopBranch.Condition"
  - "SaveTop.Climb Top Hit Result -> TopHit.Hit"
  - "TopHit.Impact Point -> WristZ.Source"
  - "WristZ.Destination Z -> MakeHand.Z"
  - "WallXY.X -> MakeHand.X"
  - "WallXY.Y -> MakeHand.Y"
  - "MakeHand.Return Value -> SaveHand.Climb Hand Location"
  - "Anim.Anim Instance -> LeftLoc.Target"
  - "Anim.Anim Instance -> LeftRot.Target"
  - "Anim.Anim Instance -> RightLoc.Target"
  - "Anim.Anim Instance -> RightRot.Target"
  - "HandLocation.Climb Hand Location -> LeftLoc.New Left Hand Climb Location"
  - "HandLocation.Climb Hand Location -> RightLoc.New Right Hand Climb Location"
  - "HandRotation.Climb Hand Rotation -> LeftRot.New Left Hand Climb Rotation"
  - "HandRotation.Climb Hand Rotation -> RightRot.New Right Hand Climb Rotation"
notes:
  - "The first wall sweep accepts a Blocking Hit. The top sweep rejects Initial Overlap."
  - "Both Break pins precede storing the successful top hit. Completed is unused on both loops."
```

```yaml
graph: "TraversalComponent.UpdateHandIK"
purpose: "Refresh a hand during climb movement using its animated IK bone."
evidence: frame_verified
nodes:
  Arg: {"type":"Function Entry","outputs":["Left Hand"]}
  State: {"type":"Get Traversal State"}
  IsState: {"type":"Equal (Gameplay Tag)","inputs":{"B":"Traversal.State.Climb"}}
  Gate: {"type":"Branch"}
  WallLoop: {"type":"For Loop with Break","inputs":{"First Index":0,"Last Index":4}}
  IndexTimesTwo: {"type":"Multiply","inputs":{"B":2}}
  Mesh: {"type":"Get Mesh"}
  Character: {"type":"Get Character"}
  ActorRotation: {"type":"Get Actor Rotation"}
  BoneName: {"type":"Select (Name)","inputs":{"False":"${BONE_IK_HAND_R}","True":"${BONE_IK_HAND_L}"}}
  Socket: {"type":"Get Socket Location"}
  Space: {"type":"Get Climb Hand Space"}
  Distance: {"type":"Add"}
  MoveLeft: {"type":"Vector Move Left"}
  MoveRight: {"type":"Vector Move Right"}
  SelectSide: {"type":"Select (Vector)"}
  Backward: {"type":"Vector Move Backward","inputs":{"Move Value":50}}
  Forward: {"type":"Vector Move Forward","inputs":{"Move Value":70}}
  WallTrace: {"type":"Sphere Trace By Channel","inputs":{"Radius":15,"Trace Channel":"Visibility","Trace Complex":false,"Actors to Ignore":[],"Draw Debug Type":"None","Ignore Self":true}}
  RawWallHit: {"type":"Break Hit Result"}
  NotWallOverlap: {"type":"NOT Boolean"}
  AcceptWall: {"type":"AND Boolean"}
  WallCandidate: {"type":"Branch"}
  SaveWall: {"type":"Set Climb Wall Hit Result"}
  WallSequence: {"type":"Sequence"}
  WallHit: {"type":"Break Hit Result"}
  WallBlocking: {"type":"Branch"}
  Reverse: {"type":"Reverse Normal"}
  SetWallRotation: {"type":"Set Wall Rotation"}
  WallRotation: {"type":"Get Wall Rotation"}
  AddRight: {"type":"Add Rotator","inputs":{"Roll Value":270,"Pitch Value":270,"Yaw Value":0}}
  AddLeft: {"type":"Add Rotator","inputs":{"Roll Value":280,"Pitch Value":90,"Yaw Value":0}}
  SelectRot: {"type":"Select (Rotator)"}
  SaveRot: {"type":"Set Climb Hand Rotation"}
  TopLoop: {"type":"For Loop with Break","inputs":{"First Index":0,"Last Index":5}}
  Inside: {"type":"Vector Move Forward","inputs":{"Move Value":2}}
  IndexTimesFive: {"type":"Multiply","inputs":{"B":5}}
  Up: {"type":"Vector Move Up"}
  Down: {"type":"Vector Move Down","inputs":{"Move Value":75}}
  TopTrace: {"type":"Sphere Trace By Channel","inputs":{"Radius":2.5,"Trace Channel":"Visibility","Trace Complex":false,"Actors to Ignore":[],"Draw Debug Type":"None","Ignore Self":true}}
  TestTop: {"type":"Break Hit Result"}
  NotTopOverlap: {"type":"NOT Boolean"}
  AcceptTop: {"type":"AND Boolean"}
  TopBranch: {"type":"Branch"}
  TopSequence: {"type":"Sequence"}
  SaveTop: {"type":"Set Climb Top Hit Result"}
  TopHit: {"type":"Break Hit Result"}
  WristZ: {"type":"Vector Move Down","inputs":{"Move Value":9},"split_output":"Destination"}
  WallXY: {"type":"Break Vector"}
  MakeHand: {"type":"Make Vector"}
  SaveHand: {"type":"Set Climb Hand Location"}
  Left: {"type":"Branch"}
  Anim: {"type":"Get Anim Instance"}
  HandLocation: {"type":"Get Climb Hand Location"}
  HandRotation: {"type":"Get Climb Hand Rotation"}
  LeftLoc: {"type":"Set Left Hand Climb Location (Message)"}
  LeftRot: {"type":"Set Left Hand Climb Rotation (Message)"}
  RightLoc: {"type":"Set Right Hand Climb Location (Message)"}
  RightRot: {"type":"Set Right Hand Climb Rotation (Message)"}
exec:
  - "Arg.Then -> Gate.Execute"
  - "Gate.True -> WallLoop.Execute"
  - "WallLoop.Loop Body -> WallTrace.Execute"
  - "WallTrace.Then -> WallCandidate.Execute"
  - "WallCandidate.True -> SaveWall.Execute"
  - "SaveWall.Then -> WallSequence.Execute"
  - "WallSequence.Then 0 -> WallLoop.Break"
  - "WallSequence.Then 1 -> WallBlocking.Execute"
  - "WallBlocking.True -> SetWallRotation.Execute"
  - "SetWallRotation.Then -> SaveRot.Execute"
  - "SaveRot.Then -> TopLoop.Execute"
  - "TopLoop.Loop Body -> TopTrace.Execute"
  - "TopTrace.Then -> TopBranch.Execute"
  - "TopBranch.True -> TopSequence.Execute"
  - "TopSequence.Then 0 -> TopLoop.Break"
  - "TopSequence.Then 1 -> SaveTop.Execute"
  - "SaveTop.Then -> SaveHand.Execute"
  - "SaveHand.Then -> Left.Execute"
  - "Left.True -> LeftLoc.Execute"
  - "LeftLoc.Then -> LeftRot.Execute"
  - "Left.False -> RightLoc.Execute"
  - "RightLoc.Then -> RightRot.Execute"
data:
  - "State.Traversal State -> IsState.A"
  - "IsState.Return Value -> Gate.Condition"
  - "WallLoop.Index -> IndexTimesTwo.A"
  - "Arg.Left Hand -> BoneName.Index"
  - "Arg.Left Hand -> SelectSide.Index"
  - "BoneName.Return Value -> Socket.In Socket Name"
  - "Mesh.Mesh -> Socket.Target"
  - "Character.Character -> ActorRotation.Target"
  - "IndexTimesTwo.Return Value -> Distance.A"
  - "Space.Climb Hand Space -> Distance.B"
  - "Distance.Return Value -> MoveLeft.Move Value"
  - "Distance.Return Value -> MoveRight.Move Value"
  - "Socket.Return Value -> MoveLeft.Source"
  - "Socket.Return Value -> MoveRight.Source"
  - "ActorRotation.Return Value -> MoveLeft.Rotator"
  - "ActorRotation.Return Value -> MoveRight.Rotator"
  - "ActorRotation.Return Value -> Backward.Rotation"
  - "ActorRotation.Return Value -> Forward.Rotation"
  - "MoveLeft.Destination -> SelectSide.False"
  - "MoveRight.Destination -> SelectSide.True"
  - "SelectSide.Return Value -> Backward.Source"
  - "SelectSide.Return Value -> Forward.Source"
  - "WallTrace.Out Hit -> RawWallHit.Hit"
  - "WallTrace.Out Hit -> SaveWall.Climb Wall Hit Result"
  - "RawWallHit.Blocking Hit -> AcceptWall.A"
  - "RawWallHit.Initial Overlap -> NotWallOverlap.A"
  - "NotWallOverlap.Return Value -> AcceptWall.B"
  - "AcceptWall.Return Value -> WallCandidate.Condition"
  - "Backward.Destination -> WallTrace.Start"
  - "Forward.Destination -> WallTrace.End"
  - "SaveWall.Climb Wall Hit Result -> WallHit.Hit"
  - "WallHit.Blocking Hit -> WallBlocking.Condition"
  - "WallHit.Impact Normal -> Reverse.Normal"
  - "Reverse.Reversed Normal -> SetWallRotation.Wall Rotation"
  - "WallRotation.Wall Rotation -> AddRight.Initial Rotation"
  - "WallRotation.Wall Rotation -> AddLeft.Initial Rotation"
  - "WallRotation.Wall Rotation -> Inside.Rotation"
  - "AddRight.Final Rotation -> SelectRot.False"
  - "AddLeft.Final Rotation -> SelectRot.True"
  - "Arg.Left Hand -> SelectRot.Index"
  - "Arg.Left Hand -> Left.Condition"
  - "SelectRot.Return Value -> SaveRot.Climb Hand Rotation"
  - "WallHit.Impact Point -> Inside.Source"
  - "WallHit.Impact Point -> WallXY.In Vec"
  - "Inside.Destination -> Up.Source"
  - "TopLoop.Index -> IndexTimesFive.A"
  - "IndexTimesFive.Return Value -> Up.Move Value"
  - "Up.Destination -> Down.Source"
  - "Up.Destination -> TopTrace.Start"
  - "Down.Destination -> TopTrace.End"
  - "TopTrace.Out Hit -> TestTop.Hit"
  - "TopTrace.Out Hit -> SaveTop.Climb Top Hit Result"
  - "TestTop.Blocking Hit -> AcceptTop.A"
  - "TestTop.Initial Overlap -> NotTopOverlap.A"
  - "NotTopOverlap.Return Value -> AcceptTop.B"
  - "AcceptTop.Return Value -> TopBranch.Condition"
  - "SaveTop.Climb Top Hit Result -> TopHit.Hit"
  - "TopHit.Impact Point -> WristZ.Source"
  - "WristZ.Destination Z -> MakeHand.Z"
  - "WallXY.X -> MakeHand.X"
  - "WallXY.Y -> MakeHand.Y"
  - "MakeHand.Return Value -> SaveHand.Climb Hand Location"
  - "Anim.Anim Instance -> LeftLoc.Target"
  - "Anim.Anim Instance -> LeftRot.Target"
  - "Anim.Anim Instance -> RightLoc.Target"
  - "Anim.Anim Instance -> RightRot.Target"
  - "HandLocation.Climb Hand Location -> LeftLoc.New Left Hand Climb Location"
  - "HandLocation.Climb Hand Location -> RightLoc.New Right Hand Climb Location"
  - "HandRotation.Climb Hand Rotation -> LeftRot.New Left Hand Climb Rotation"
  - "HandRotation.Climb Hand Rotation -> RightRot.New Right Hand Climb Rotation"
notes:
  - "Component member ClimbHandSpace is a Float with default 20.0."
  - "The lateral start for the right hand moves left from ik_hand_r. The lateral start for the left hand moves right from ik_hand_l."
  - "The second wall Blocking Hit check reads the accepted local hit. The first checks the raw trace's hit and rejects initial overlap."
```

### Initial contact when a jump-to-climb notify ends

```yaml
graph: "TraversalComponent.NextClimbLegIK"
purpose: "Acquire the first supported wall contact for the selected foot."
evidence: frame_verified
nodes:
  Entry: {"type":"Function Entry","outputs":{"Left Leg":"Boolean"}}
  Style: {"type":"Get Climb Style","pure":true}
  Braced: {"type":"Equal (Gameplay Tag)","pure":true,"inputs":{"B":"Traversal.ClimbStyle.BracedClimb"}}
  Gate: {"type":"Branch"}
  Loop: {"type":"For Loop with Break","inputs":{"First Index":0,"Last Index":2}}
  Step: {"type":"Multiply","pure":true,"inputs":{"B":5}}
  Next: {"type":"Get Next Climb Hit Result","pure":true}
  Ledge: {"type":"Break Hit Result","pure":true}
  Up: {"type":"Vector Move Up","pure":true}
  Wall: {"type":"Get Wall Rotation","pure":true}
  OffsetRight: {"type":"Vector Move Right","pure":true,"inputs":{"Move Value":9}}
  OffsetLeft: {"type":"Vector Move Left","pure":true,"inputs":{"Move Value":7}}
  Lateral: {"type":"Select","pure":true}
  Drop: {"type":"Select Float","pure":true,"inputs":{"A":150,"B":140}}
  Down: {"type":"Vector Move Down","pure":true}
  TraceStart: {"type":"Vector Move Backward","pure":true,"inputs":{"Move Value":30}}
  TraceEnd: {"type":"Vector Move Forward","pure":true,"inputs":{"Move Value":30}}
  Trace: {"type":"Sphere Trace By Channel","inputs":{"Radius":6,"Trace Channel":"Visibility","Trace Complex":false,"Actors to Ignore":[],"Draw Debug Type":"For Duration","Ignore Self":true,"Draw Time":5}}
  Valid: {"type":"Branch"}
  Hit: {"type":"Break Hit Result","pure":true}
  Sequence: {"type":"Sequence"}
  Side: {"type":"Branch"}
  Normal: {"type":"Reverse Normal","pure":true}
  Contact: {"type":"Vector Move Backward","pure":true,"inputs":{"Move Value":17}}
  Anim: {"type":"Get Anim Instance","pure":true}
  Left: {"type":"Set Left Foot Location (Message)","interface":"I_Traversal_ABP"}
  Right: {"type":"Set Right Foot Location (Message)","interface":"I_Traversal_ABP"}
  Draw: {"type":"Draw Debug","inputs":{"Target":"self","Draw":false,"Radius":2.5,"Duration":5},"details":{"Color swatch":"black"}}
exec:
  - "Entry.Then -> Gate.Execute"
  - "Gate.True -> Loop.Execute"
  - "Loop.Loop Body -> Trace.Execute"
  - "Trace.Then -> Valid.Execute"
  - "Valid.True -> Sequence.Execute"
  - "Sequence.Then 0 -> Loop.Break"
  - "Sequence.Then 1 -> Side.Execute"
  - "Side.True -> Left.Execute"
  - "Side.False -> Right.Execute"
  - "Left.Then -> Draw.Execute"
  - "Right.Then -> Draw.Execute"
data:
  - "Style.Climb Style -> Braced.A"
  - "Braced.Return Value -> Gate.Condition"
  - "Loop.Index -> Step.A"
  - "Next.Next Climb Hit Result -> Ledge.Hit"
  - "Ledge.Impact Point -> Up.Source"
  - "Step.Return Value -> Up.Move Value"
  - "Up.Destination -> OffsetRight.Source"
  - "Up.Destination -> OffsetLeft.Source"
  - "Wall.Wall Rotation -> OffsetRight.Rotator"
  - "Wall.Wall Rotation -> OffsetLeft.Rotator"
  - "OffsetRight.Destination -> Lateral.False"
  - "OffsetLeft.Destination -> Lateral.True"
  - "Entry.Left Leg -> Lateral.Index"
  - "Entry.Left Leg -> Drop.Pick A"
  - "Lateral.Return Value -> Down.Source"
  - "Drop.Return Value -> Down.Move Value"
  - "Down.Destination -> TraceStart.Source"
  - "Down.Destination -> TraceEnd.Source"
  - "Wall.Wall Rotation -> TraceStart.Rotation"
  - "Wall.Wall Rotation -> TraceEnd.Rotation"
  - "TraceStart.Destination -> Trace.Start"
  - "TraceEnd.Destination -> Trace.End"
  - "Trace.Return Value -> Valid.Condition"
  - "Trace.Out Hit -> Hit.Hit"
  - "Entry.Left Leg -> Side.Condition"
  - "Hit.Impact Normal -> Normal.Normal"
  - "Normal.Reversed Normal -> Contact.Rotation"
  - "Hit.Impact Point -> Contact.Source"
  - "Anim.Anim Instance -> Left.Target"
  - "Anim.Anim Instance -> Right.Target"
  - "Contact.Destination -> Left.New Left Foot Location"
  - "Contact.Destination -> Right.New Right Foot Location"
  - "Contact.Destination -> Draw.Location"
notes:
  - "[COURSE_LITERAL] Bounds 0 and 2 are inclusive, so candidates lift the ledge sample by 0, 5, then 10 cm if earlier candidates miss. Completed has no downstream edge. Non-braced style exits the function."
  - "Reverse Normal takes the actual hit Impact Normal. Wall Rotation defines the probe axes. On success the corrected final Contact offsets outward from the surface by 17 cm."
  - "For Duration is the last observed trace setting. The downstream Draw Debug call is disabled via Draw=false in the compiled episode 076 state. Trace Color and Trace Hit Color are displayed as red and green swatches. Exact RGBA values are unobserved. Keep stock trace colors and the existing Draw Debug color when reproducing."
```

### Moving contact and fallback

```yaml
graph: "TraversalComponent.ResetFootIK"
purpose: "Write animated reference positions for both feet, right before left."
evidence: frame_verified
nodes:
  Entry: {"type":"Function Entry"}
  Mesh: {"type":"Get Mesh","pure":true}
  Anim: {"type":"Get Anim Instance","pure":true}
  ReadRight: {"type":"Get Socket Location","pure":true,"inputs":{"In Socket Name":"${BONE_IK_FOOT_R}"}}
  ReadLeft: {"type":"Get Socket Location","pure":true,"inputs":{"In Socket Name":"${BONE_IK_FOOT_L}"}}
  Right: {"type":"Set Right Foot Location (Message)","interface":"I_Traversal_ABP"}
  Left: {"type":"Set Left Foot Location (Message)","interface":"I_Traversal_ABP"}
exec:
  - "Entry.Then -> Right.Execute"
  - "Right.Then -> Left.Execute"
data:
  - "Mesh.Mesh -> ReadRight.Target"
  - "Mesh.Mesh -> ReadLeft.Target"
  - "Anim.Anim Instance -> Right.Target"
  - "Anim.Anim Instance -> Left.Target"
  - "ReadRight.Return Value -> Right.New Right Foot Location"
  - "ReadLeft.Return Value -> Left.New Left Foot Location"
notes:
  - "The function has no side argument. The world-space socket query uses the named IK reference bones on the same skeletal mesh."
```

```yaml
graph: "TraversalComponent.UpdateLegIK"
purpose: "Update one foot from a climb movement probe or reset both targets on the curve-off path."
evidence: frame_verified
nodes:
  Entry: {"type":"Function Entry","outputs":{"Left Leg":"Boolean"}}
  State: {"type":"Get Traversal State","pure":true}
  Climbing: {"type":"Equal (Gameplay Tag)","pure":true,"inputs":{"B":"Traversal.State.Climb"}}
  InClimb: {"type":"Branch"}
  CurveName: {"type":"Select","pure":true,"inputs":{"False":"RightFootIK","True":"LeftFootIK"}}
  Curve: {"type":"Get Curve Value","pure":true}
  CurveOn: {"type":"Equal (Float)","pure":true,"inputs":{"B":1}}
  CurveGate: {"type":"Branch"}
  Reset: {"type":"Reset Foot IK","inputs":{"Target":"self"}}
  Mesh: {"type":"Get Mesh","pure":true}
  FootName: {"type":"Select","pure":true,"inputs":{"False":"${BONE_IK_FOOT_R}","True":"${BONE_IK_FOOT_L}"}}
  HandName: {"type":"Select","pure":true,"inputs":{"False":"${BONE_HAND_R}","True":"${BONE_HAND_L}"}}
  FootSocket: {"type":"Get Socket Location","pure":true,"split_output":"Return Value"}
  HandSocket: {"type":"Get Socket Location","pure":true,"split_output":"Return Value"}
  Mixed: {"type":"Make Vector","pure":true}
  Drop: {"type":"Select","pure":true,"inputs":{"False":125,"True":135}}
  Down: {"type":"Vector Move Down","pure":true}
  Loop: {"type":"For Loop with Break","inputs":{"First Index":0,"Last Index":2}}
  Step: {"type":"Multiply","pure":true,"inputs":{"B":5}}
  Up: {"type":"Vector Move Up","pure":true}
  Character: {"type":"Get Character","pure":true}
  Facing: {"type":"Get Actor Rotation","pure":true}
  TowardLeft: {"type":"Vector Move Left","pure":true,"inputs":{"Move Value":4}}
  TowardRight: {"type":"Vector Move Right","pure":true,"inputs":{"Move Value":4}}
  Lateral: {"type":"Select","pure":true}
  TraceStart: {"type":"Vector Move Backward","pure":true,"inputs":{"Move Value":30}}
  TraceEnd: {"type":"Vector Move Forward","pure":true,"inputs":{"Move Value":70}}
  Trace: {"type":"Sphere Trace By Channel","inputs":{"Radius":6,"Trace Channel":"Visibility","Trace Complex":false,"Actors to Ignore":[],"Draw Debug Type":"None","Ignore Self":true}}
  HitTest: {"type":"Break Hit Result","pure":true}
  NoOverlap: {"type":"NOT Boolean","pure":true}
  GoodHit: {"type":"AND Boolean","pure":true}
  Valid: {"type":"Branch"}
  Hit: {"type":"Break Hit Result","pure":true}
  Sequence: {"type":"Sequence"}
  Side: {"type":"Branch"}
  Normal: {"type":"Reverse Normal","pure":true}
  Contact: {"type":"Vector Move Backward","pure":true,"inputs":{"Move Value":17}}
  Anim: {"type":"Get Anim Instance","pure":true}
  Left: {"type":"Set Left Foot Location (Message)","interface":"I_Traversal_ABP"}
  Right: {"type":"Set Right Foot Location (Message)","interface":"I_Traversal_ABP"}
exec:
  - "Entry.Then -> InClimb.Execute"
  - "InClimb.True -> CurveGate.Execute"
  - "CurveGate.False -> Reset.Execute"
  - "CurveGate.True -> Loop.Execute"
  - "Loop.Loop Body -> Trace.Execute"
  - "Trace.Then -> Valid.Execute"
  - "Valid.True -> Sequence.Execute"
  - "Sequence.Then 0 -> Loop.Break"
  - "Sequence.Then 1 -> Side.Execute"
  - "Side.True -> Left.Execute"
  - "Side.False -> Right.Execute"
data:
  - "State.Traversal State -> Climbing.A"
  - "Climbing.Return Value -> InClimb.Condition"
  - "Entry.Left Leg -> CurveName.Index"
  - "CurveName.Return Value -> Curve.Curve Name"
  - "Anim.Anim Instance -> Curve.Target"
  - "Curve.Return Value -> CurveOn.A"
  - "CurveOn.Return Value -> CurveGate.Condition"
  - "Entry.Left Leg -> FootName.Index"
  - "Entry.Left Leg -> HandName.Index"
  - "Mesh.Mesh -> FootSocket.Target"
  - "Mesh.Mesh -> HandSocket.Target"
  - "FootName.Return Value -> FootSocket.In Socket Name"
  - "HandName.Return Value -> HandSocket.In Socket Name"
  - "FootSocket.Return Value X -> Mixed.X"
  - "FootSocket.Return Value Y -> Mixed.Y"
  - "HandSocket.Return Value Z -> Mixed.Z"
  - "Mixed.Return Value -> Down.Source"
  - "Entry.Left Leg -> Drop.Index"
  - "Drop.Return Value -> Down.Move Value"
  - "Down.Destination -> Up.Source"
  - "Loop.Index -> Step.A"
  - "Step.Return Value -> Up.Move Value"
  - "Up.Destination -> TowardLeft.Source"
  - "Up.Destination -> TowardRight.Source"
  - "Character.Character -> Facing.Target"
  - "Facing.Return Value -> TowardLeft.Rotator"
  - "Facing.Return Value -> TowardRight.Rotator"
  - "TowardLeft.Destination -> Lateral.False"
  - "TowardRight.Destination -> Lateral.True"
  - "Entry.Left Leg -> Lateral.Index"
  - "Lateral.Return Value -> TraceStart.Source"
  - "Lateral.Return Value -> TraceEnd.Source"
  - "Facing.Return Value -> TraceStart.Rotation"
  - "Facing.Return Value -> TraceEnd.Rotation"
  - "TraceStart.Destination -> Trace.Start"
  - "TraceEnd.Destination -> Trace.End"
  - "Trace.Out Hit -> HitTest.Hit"
  - "Trace.Out Hit -> Hit.Hit"
  - "HitTest.Blocking Hit -> GoodHit.A"
  - "HitTest.Initial Overlap -> NoOverlap.A"
  - "NoOverlap.Return Value -> GoodHit.B"
  - "GoodHit.Return Value -> Valid.Condition"
  - "Entry.Left Leg -> Side.Condition"
  - "Hit.Impact Normal -> Normal.Normal"
  - "Normal.Reversed Normal -> Contact.Rotation"
  - "Hit.Impact Point -> Contact.Source"
  - "Anim.Anim Instance -> Left.Target"
  - "Anim.Anim Instance -> Right.Target"
  - "Contact.Destination -> Left.New Left Foot Location"
  - "Contact.Destination -> Right.New Right Foot Location"
notes:
  - "[COURSE_LITERAL] The moving update checks state plus the selected curve. The AnimGraph applies its own additional BracedClimb gate."
  - "[COURSE_LITERAL] Left Leg false is right. False selects a drop of 125 and lateral Vector Move Left 4. True selects a drop of 135 and lateral Vector Move Right 4."
  - "Bounds are 0 through 2 inclusive and the first accepted hit breaks the loop. The false hit branch continues the loop. Completed has no additional work, so trace exhaustion leaves the existing target."
  - "Reset Foot IK writes both targets when the selected curve is not exactly 1.0. A later side call in the same chain can write a foot again. Outside Climb the first branch exits."
```

```yaml
graph: "TraversalComponent.ClimbMovementIK"
purpose: "Refresh both hands and then both feet while climbing."
evidence: frame_verified
nodes:
  N1: {"type":"Function Entry"}
  N2: {"type":"Get Traversal State"}
  N3: {"type":"Equal (Gameplay Tag)","inputs":{"B":"Traversal.State.Climb"}}
  N4: {"type":"Branch"}
  N5: {"type":"Update Hand IK","inputs":{"Target":"self","Left Hand":true}}
  N6: {"type":"Update Hand IK","inputs":{"Target":"self","Left Hand":false}}
  N7: {type: Update Leg IK, inputs: {Target: self, Left Leg: true}}
  N8: {type: Update Leg IK, inputs: {Target: self, Left Leg: false}}
exec:
  - "N1.Then -> N4.Execute"
  - "N4.True -> N5.Execute"
  - "N5.Then -> N6.Execute"
  - N6.Then -> N7.Execute
  - N7.Then -> N8.Execute
data:
  - "N2.Traversal State -> N3.A"
  - "N3.Return Value -> N4.Condition"
notes:
  - "[HOOK:ClimbMovementIK] Call once on Then 1 of TickGraph in the install order."
```

### Side-specific IK notify state

In the existing `AN_AdjustIK` shell use Boolean `Left` and enable Instance Editable using the eye control. Use the instance value as both side selections. The class default field after compile is `unobserved`. Explicitly assign true and false on the montage instances so the class default does not determine left/right selection.

```yaml
graph: "AN_AdjustIK.ReceivedNotifyEnd"
section: "Received Notify End (const)"
purpose: "Resolve the traversal component from the mesh owner and update one side's IK targets."
evidence: frame_verified
nodes:
  N1: {"type":"Received Notify End","existing":true,"outputs":["Mesh Comp","Animation","Event Reference"]}
  N2: {"type":"Get Owner","pure":true,"existing":true}
  N3: {"type":"Get Component by Class","pure":true,"existing":true,"inputs":{"Component Class":"TraversalComponent"}}
  N4: {"type":"Get","variable":"Left","pure":true}
  N5: {"type":"Next Climb Hand IK","existing":true}
  N6: {"type":"Next Climb Leg IK","existing":true}
  N7: {"type":"Return Node","existing":true,"inputs":{"Return Value":false}}
exec:
  - "N1.Then -> N5.Execute"
  - "N5.Then -> N6.Execute"
  - "N6.Then -> N7.Execute"
data:
  - "N1.Mesh Comp -> N2.Target"
  - "N2.Return Value -> N3.Target"
  - "N3.Return Value -> N5.Target"
  - "N3.Return Value -> N6.Target"
  - "N4.Left -> N5.Left Hand"
  - "N4.Left -> N6.Left Leg"
notes:
  - "[COURSE_LITERAL] 102 01:44-02:22. The second copy of each IK call is removed. The return remains false. There is no component validity branch in the course graph. The host mesh must belong to a character with TraversalComponent."
  - "[HOOK:AdjustIKNotifyEnd] Resolve the owner-side component and pass the instance Left value to both calls."
```

### Joint target fitting

Episode 078 demonstrates a disposable preview. In the Animation Preview Editor set Edit Preview Traversal State to `Traversal.State.Climb`, leaving the class default `Traversal.State.FreeRoam`. In the scratch graph unplug both leg `Active Value` wires and leave both inputs false to preview the braced idle leg pose. Bypass each hand wrist modifier by linking Local To Component directly into the hand Two Bone IK. Disconnect the hand location getters from Effector Location. Start joint target fitting from zero. Compile and use the first gizmo to put the effector at contact, then select the second gizmo and adjust the elbow. The same method fits a knee using the foot effector and desired knee direction. Read the resulting joint target in the node's Component Space and keep it with that skeleton profile. Restore the original runtime gates, hand rotations and effector inputs after preview. Preserve the episode 074 knee literals and upstream hand targets in the unit-end graph.

### Runtime IK-bone copy alternative

Use upstream baked IK tracks by default. Where the source clips lack suitable baked IK transforms, use the 103 alternative on `${ABP_ASSET}` (course `ABP_Manny_TraversalSystem`). Select one source of the pre-solve IK transforms for the profile. The runtime layer evaluates after the montage slot and before `Climb_IK` reads the effectors. Add the layer on the same Animation Blueprint as `Climb_IK`. Define one local-space input pose `InPose_0` (displayed `In Pose 0`) without additional inputs. Layer Group Default, Blend In/Out Time -1.0, both profiles None. On Initial Update, On Become Relevant and On Update are None. The linked layer self instance leaves both notify propagation checkboxes off. Evidence 103 02:06 and 05:41-05:50.

| Profile key | Mannequin binding |
|---|---|
| `${BONE_FOOT_R}` | `foot_r` |
| `${BONE_FOOT_L}` | `foot_l` |
| `${BONE_HAND_R}` | `hand_r` |
| `${BONE_HAND_L}` | `hand_l` |
| `${BONE_IK_FOOT_R}` | `ik_foot_r` |
| `${BONE_IK_FOOT_L}` | `ik_foot_l` |
| `${BONE_IK_HAND_GUN}` | `ik_hand_gun` |
| `${BONE_IK_HAND_R}` | `ik_hand_r` |
| `${BONE_IK_HAND_L}` | `ik_hand_l` |

```yaml
graph: "${ABP_ASSET}.CopyToIKBones"
section: "Animation Layer"
purpose: "Copy current FK limb transforms to the profile's IK bones in component space."
evidence: frame_verified
nodes:
  N1: {"type":"Input Pose","name":"InPose_0"}
  N2: {"type":"Local To Component"}
  N3: {"type":"Copy Bone","details":{"Source Bone":"${BONE_FOOT_R}","Target Bone":"${BONE_IK_FOOT_R}","Control Space":"Component Space","Alpha Input Type":"Float Value","LOD Threshold":-1},"inputs":{"Alpha":1,"Copy Translation":true,"Copy Rotation":true,"Copy Scale":true}}
  N4: {"type":"Copy Bone","details":{"Source Bone":"${BONE_FOOT_L}","Target Bone":"${BONE_IK_FOOT_L}","Control Space":"Component Space","Alpha Input Type":"Float Value","LOD Threshold":-1},"inputs":{"Alpha":1,"Copy Translation":true,"Copy Rotation":true,"Copy Scale":true}}
  N5: {"type":"Copy Bone","details":{"Source Bone":"${BONE_HAND_R}","Target Bone":"${BONE_IK_HAND_GUN}","Control Space":"Component Space","Alpha Input Type":"Float Value","LOD Threshold":-1},"inputs":{"Alpha":1,"Copy Translation":true,"Copy Rotation":true,"Copy Scale":true}}
  N6: {"type":"Copy Bone","details":{"Source Bone":"${BONE_HAND_R}","Target Bone":"${BONE_IK_HAND_R}","Control Space":"Component Space","Alpha Input Type":"Float Value","LOD Threshold":-1},"inputs":{"Alpha":1,"Copy Translation":true,"Copy Rotation":true,"Copy Scale":true}}
  N7: {"type":"Copy Bone","details":{"Source Bone":"${BONE_HAND_L}","Target Bone":"${BONE_IK_HAND_L}","Control Space":"Component Space","Alpha Input Type":"Float Value","LOD Threshold":-1},"inputs":{"Alpha":1,"Copy Translation":true,"Copy Rotation":true,"Copy Scale":true}}
  N8: {"type":"Component To Local"}
  N9: {"type":"Output Pose"}
exec: []
data:
  - "N1.Pose -> N2.Pose"
  - "N2.Pose -> N3.Component Pose"
  - "N3.Pose -> N4.Component Pose"
  - "N4.Pose -> N5.Component Pose"
  - "N5.Pose -> N6.Component Pose"
  - "N6.Pose -> N7.Component Pose"
  - "N7.Pose -> N8.Pose"
  - "N8.Pose -> N9.Result"
notes:
  - "103 00:10 and 02:06-05:26. The two hand effectors are populated after the gun helper, preserving component-space transforms even when the hand IK targets share a parent."
```

```yaml
graph: "${ABP_ASSET}.AnimGraph"
section: "Placement of the runtime alternative"
purpose: "Apply runtime IK-bone copy after montage evaluation and before climb IK and final caching."
evidence: frame_verified
nodes:
  N1: {"type":"State Machine","name":"Main States","existing":true}
  N2: {"type":"Slot","name":"DefaultGroup.FullBody","existing":true}
  N3: {"type":"Anim Layer (self)","name":"CopyToIKBones"}
  N4: {"type":"Anim Layer (self)","name":"Climb_IK","existing":true}
  N5: {"type":"Save Cached Pose","name":"FinalCache","existing":true}
exec: []
data:
  - "N1.Pose -> N2.Source"
  - "N2.Pose -> N3.In Pose 0"
  - "N3.Pose -> N4.In Pose"
  - "N4.Pose -> N5.Pose"
notes:
  - "[COURSE_LITERAL] 103 05:50. Main States is an existing upstream state machine. Its internal transition rules were not edited in this episode."
  - "[HOOK:CopyIKBones] Insert on the Slot-to-Climb_IK edge only for profiles using runtime copy."
```

Disable moving leg trace drawing for normal play. The default profile consumes preserved baked IK contact tracks. The runtime copy profile inserts the copy layer before solving and supplies identical semantic FK/IK bindings.

## VERIFY

- A. Check limb filters, component-space poles and world-space effectors. Read back exact curve gates and speed selection on all setter branches.
- A. AN_AdjustIK Left must feed both side pins. Each instance makes one hand update and one leg update. Check the lateral hops' staggered payloads and all synchronized pairs.
- M. Catch and shimmy with both styles. Verify hands refresh independently and free-hang feet follow the animation. When a braced foot probe misses, verify the reset reads its own animated IK bone.
- M. If using runtime copy, scrub and play a raw replacement clip and verify five transform copies before climb IK. Verify baked-path runs with the copy layer bypassed.
