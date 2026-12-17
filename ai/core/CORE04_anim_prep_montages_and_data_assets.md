# CORE04 Prepare animations and dispatch montage actions

## META

```yaml
spec: UE5-SPEC/2.0
id: CORE04
required: true
domain: anim_prep_montages_and_data_assets
source_episodes: [20, 22, 24, 25, 29, 53, 54, 55, 56, 57, 80, 81, 82, 85, 86, 92, 93, 94, 95, 96, 97, 98, 99, 100, 102]
target_engine: "UE 5.4+"
profile_mode: parameterized
```

## REQUIRES

- CORE01, CORE02, CORE03, cmp.traversal, bpi.traversal_state, [HOOK:TraversalQueries] and profile skeleton. Use compatible prepared clips or the authoring route below.

## PROVIDES

- 21 prepared traversal sequences, 17 montage/action-data pairs, TraversalActionData, AN_AdjustIK shell, SetTraversalAction, FindWarpLocation and PlayTraversalMontage with four warp target names.

## ASSETS_USED

- `core.anim.braced_climb_up`
- `core.anim.braced_falling_climb`
- `core.anim.braced_hop_down`
- `core.anim.braced_hop_left`
- `core.anim.braced_hop_right`
- `core.anim.braced_hop_up`
- `core.anim.braced_idle`
- `core.anim.braced_jump_to_climb`
- `core.anim.braced_move_left`
- `core.anim.braced_move_right`
- `core.anim.free_hang_climb_up`
- `core.anim.free_hang_falling_climb`
- `core.anim.free_hang_hop_down`
- `core.anim.free_hang_hop_left`
- `core.anim.free_hang_hop_right`
- `core.anim.free_hang_idle`
- `core.anim.free_hang_jump_to_climb`
- `core.anim.free_hang_move_left`
- `core.anim.free_hang_move_right`
- `core.anim.mantle`
- `core.anim.vault`
- `core.data.braced_climb_up`
- `core.data.braced_falling_climb`
- `core.data.braced_hop_down`
- `core.data.braced_hop_left`
- `core.data.braced_hop_left_up`
- `core.data.braced_hop_right`
- `core.data.braced_hop_right_up`
- `core.data.braced_hop_up`
- `core.data.braced_jump_to_climb`
- `core.data.free_hang_climb_up`
- `core.data.free_hang_falling_climb`
- `core.data.free_hang_hop_down`
- `core.data.free_hang_hop_left`
- `core.data.free_hang_hop_right`
- `core.data.free_hang_jump_to_climb`
- `core.data.mantle`
- `core.data.traversal_action_data`
- `core.data.vault`
- `core.montage.braced_climb_hop_down`
- `core.montage.braced_climb_hop_left`
- `core.montage.braced_climb_hop_left_up`
- `core.montage.braced_climb_hop_right`
- `core.montage.braced_climb_hop_right_up`
- `core.montage.braced_climb_hop_up`
- `core.montage.braced_climb_up`
- `core.montage.braced_falling_climb`
- `core.montage.braced_jump_to_climb`
- `core.montage.free_hang_hop_down`
- `core.montage.free_hang_hop_left`
- `core.montage.free_hang_hop_right`
- `core.montage.free_hang_jump_to_climb`
- `core.montage.freehang_climb_up`
- `core.montage.freehang_falling_climb`
- `core.montage.mantle`
- `core.montage.vault`
- `core.notify.adjust_ik`
- `core.prep.fk_control_rig`
- `core.prep.mixamo_converter`
- `core.prep.source.braced_climb_up`
- `core.prep.source.braced_falling_climb`
- `core.prep.source.braced_hop_down`
- `core.prep.source.braced_hop_left`
- `core.prep.source.braced_hop_right`
- `core.prep.source.braced_hop_up`
- `core.prep.source.braced_idle`
- `core.prep.source.braced_jump_to_climb`
- `core.prep.source.braced_move_left`
- `core.prep.source.braced_move_right`
- `core.prep.source.free_hang_climb_up`
- `core.prep.source.free_hang_falling_climb`
- `core.prep.source.free_hang_hop_down`
- `core.prep.source.free_hang_hop_left`
- `core.prep.source.free_hang_hop_right`
- `core.prep.source.free_hang_idle`
- `core.prep.source.free_hang_jump_to_climb`
- `core.prep.source.free_hang_move_left`
- `core.prep.source.free_hang_move_right`
- `core.prep.source.mantle`
- `core.prep.source.vault`
- `core.prep.ybot_fbx`
- `core.prep.ybot_material_body`
- `core.prep.ybot_material_joints`
- `core.prep.ybot_mesh`
- `core.prep.ybot_physics`
- `core.prep.ybot_skeleton`
- `core.resource.traversal_tags`
- `core.template.mannequin_skeleton`
- `core.template.manny_simple`
- `core.traversal.anim_interface`
- `core.traversal.animation_blueprint`
- `core.traversal.component`

## SPEC

### Prepare or bind the target animation set

Use the final profile roots directly. If the course package is already available, migrate its authorized animation payload with Content Browser Migrate, relocate under the traversal animation root, fix redirectors and read back the referenced sequence paths. Otherwise produce the clips below or supply equivalents from the asset contracts.

### 2. Acquire the source set (020)

1. Select Mixamo character `Y Bot` and confirm `Use this Character`. Download the character as `FBX Binary(.fbx)`, pose `T-pose`. The initial filename is `Y Bot.fbx`. The batch-converted copy used for UE import is `YBot.fbx`. Evidence `frame_verified` at 01:20, 03:51 and 12:53, plus Ep 022 08:20.
2. Download the listed animation clips with `Y Bot` selected. The animation download dialog at 01:57 shows `FBX Binary(.fbx)`, `Without Skin`, `30` fps, and `Keyframe Reduction = none`. Use the stated mirror selection. Leave `In Place` clear where offered so the root conversion can use the original displacement. Representative panels show `Overdrive = 50` and `Character Arm-Space = 50`. Preserve the selected source clip's displayed trim and retiming defaults. Evidence `frame_verified` on the sampled panels. Exact trim percentages for sliders with unlabeled handles and values for obscured per-clip controls are `unobserved`. If replacing a clip, align contact poses and root trajectory against its matching source take.
3. Use the original files from the same character selection. Save each as `<Import name>.fbx`. Find the correct duplicate selection by the described movement and the search-result preview. Both Braced Shimmy takes are separate results with directional descriptions. The two explicitly mirrored downloads are Braced right hop and FreeHang right move.

| Group | Import name | Target asset name | Mixamo result | Ep 020 cue window |
| --- | --- | --- | --- | --- |
| `Braced` | `BraceHopLeft` | `RA_Braced_HopLeft` | Braced Hang Hop Left | 01:33-02:15 |
| `Braced` | `BracedHopRight` | `RA_Braced_HopRight` | Braced Hang Hop Left (Mirror) | 02:19-02:48 |
| `Braced` | `BracedHopUp` | `RA_Braced_HopUp` | Braced Hang Hop Up | 03:08-03:21 |
| `Braced` | `BracedHopDown` | `RA_Braced_HopDown` | Braced Hang Drop | 03:31-03:42 |
| `Braced` | `BracedMoveRight` | `RA_Braced_MoveRight` | Braced Hang Shimmy (right description) | 03:53-04:20 |
| `Braced` | `BracedMoveLeft` | `RA_Braced_MoveLeft` | Braced Hang Shimmy (left description) | 04:23-04:43 |
| `Braced` | `BracedFallingClimb` | `RA_Braced_FallingClimb` | Jumping To Hanging | 04:50-05:11 |
| `Braced` | `BracedJumpToClimb` | `RA_Braced_JumpToClimb` (inferred name) | Idle To Braced Hang | 05:16-05:36 |
| `Braced` | `BracedClimbUp` | `RA_Braced_ClimbUp` | Braced Hang To Crouch | 05:43-06:07 |
| `Braced` | `BracedIdle` | `RA_Braced_Idle` | Hanging Idle (braced variant) | 06:11-06:30 |
| `FreeHang` | `FreeHangIdle` | `RA_FreeHang_Idle` | Hanging Idle (hands gently swaying) | 06:36-07:01 |
| `FreeHang` | `FreeHangHopLeft` | `RA_FreeHang_HopLeft` | Free Hang Hop Left | 07:04-07:29 |
| `FreeHang` | `FreeHangHopRight` | `RA_FreeHang_HopRight` | Free Hang Hop Right | 07:44-07:59 |
| `FreeHang` | `FreeHangMoveLeft` | `RA_FreeHang_MoveLeft` | Left Shimmy | 08:09-08:25 |
| `FreeHang` | `FreeHangMoveRight` | `RA_FreeHang_MoveRight` | Left Shimmy (Mirror) | 08:33-08:54 |
| `FreeHang` | `FreeHangFallingClimb` | `RA_FreeHang_FallingClimb` | Jump To Hang | 09:03-09:19 |
| `FreeHang` | `FreeHangHopDown` | `RA_FreeHang_HopDown` | Braced To Free Hang | 09:25-09:40 |
| `FreeHang` | `FreeHangJumpToClimb` | `RA_FreeHang_JumpToClimb` (inferred name) | Jump To Freehang | 09:49-10:10 |
| `FreeHang` | `FreeHangClimbUp` | `RA_FreeHang_ClimbUp` | Freehang Climb | 10:16-10:40 |
| `Mantle` | `Mantle` | `RA_Mantle` | Running Jump (fast run and jump to higher level) | 11:03-11:45 |
| `Vault` | `Vault` | `RA_Vault` (inferred name) | Jumping (male jumping over an obstacle) | 12:09-12:45 |

Source names are `frame_verified` against the completed FBX inventory and retargeter list. Author the Braced left target with the later montage binding `RA_Braced_HopLeft`. The two target JumpTo card labels are clipped after `JumpTo`. The `Climb` suffix in those proposed names is `inferred` from the exact source names and group renaming pattern. `RA_Vault` is `inferred` from the rename in progress and the final prefix convention. Locate those three by group, source identity and pose, then read their full package names in the Content Browser before binding downstream references.

### 3. Add and import a motion root (022)

1. Install the ZIP for `enziop/mixamo_converter` using Blender Preferences > Add-ons > Install and enable `Animation: Mixamo Converter`. Open the 3D View sidebar > Mixamo > `Mixamo Rootbaker`. Provide separate `Input` and `Output` directories and put the character plus all 21 motions in `Input`. The course used the download available at recording time. The add-on commit is `unobserved`. Qualify the installation by the identical root hierarchy across the mesh and animation output.
2. Set `Use Z` and `On Ground` on, and `Transfer Rotation` off. In `Advanced Options` leave `Use X`, `Use Y`, `Use Z`, `Remove Namespaces` and `Fix Bind` on. Leave the hip-name field empty, the visible Unreal naming toggle off, `Apply Rotation` off, and `Apply Scale` off. Evidence `frame_verified` at 07:43-07:46, with the adjacent pre-change Transfer Rotation state at 07:34. The checked batch toggle whose label starts `Automa...` and the unchecked `Ignore L...`, `Add Lea...`, `Force O...` are visible with clipped labels. Leave batch defaults for those options. Run `Batch Convert` and use the output set.
3. Under `/Game/TraversalSystem/Animations`, use `MixamoRetarget` for the source character and `MixamoAnimations/<group>` for source AnimSequences. Import converted `YBot.fbx` as a skeletal mesh with `Import Mesh` on, skeleton `None` and animation import off. Resulting assets are `YBot`, `YBot_Skeleton`, `YBot_PhysicsAsset`, and the two generated materials. Move `Alpha_Body_MAT` and `Alpha_Joints_MAT` to `MixamoRetarget/Material`. Check `root > Hips` in the converted skeletal mesh. The unconverted comparison opened earlier had `Hips` at the top. Evidence `frame_verified` at 01:05, 01:42, 08:42, 08:57 and Ep 029 06:05 for the material folder.
4. Import the converted motion batches into `MixamoAnimations/Braced`, `FreeHang`, `Mantle`, and `Vault` respectively. Set skeleton `YBot_Skeleton` and turn off `Import Mesh` for animation-only import. Keep `Animation Length = Exported Time`, translation and rotation `(0,0,0)`, uniform scale `1.0`, `Convert Scene = true`, `Force Front XAxis = false`, and `Convert Scene Unit = false`. Use `Import All` per batch. Evidence `frame_verified` for the import controls at 09:49, 10:14, 10:43, 10:57 and for the completed shared-skeleton set in Ep 024 02:18-03:46. The import menu can initially show mesh enabled and skeleton `None`. Inspect the resolved options before committing. The newer auto-retargeting branch consumes the AnimSequences on this shared source skeleton.

### 4. Export retargeted AnimSequences (024, UE 5.4)

1. Create `Braced`, `FreeHang`, `Mantle`, and `Vault` under `${ANIM_ROOT}`. Right-click `BracedClimbUp` in the source folder and choose `Retarget Animations`. Set `Source Skeletal Mesh = YBot`, `Target Skeletal Mesh = ${SKEL_MESH}`, `Auto Generate Retargeter = true`, `Retarget Asset = None`. The dialog reports a Mixamo source template and Fortnite Humanoid target template. Confirm the side-by-side pose preview and successful transfer status. Evidence `frame_verified` at 01:45-02:34.
2. Select one group's rows by name (Shift range selection for each contiguous group) and click `Export Animations`. Pick the matching destination folder. Leave `Use Source Path` off and the `Prefix`, `Suffix`, `Search`, and `Replace` fields blank. In `Batch Export Options`, set `Include Referenced Assets = true` and `Overwrite Existing Files = false`. Repeat for all four groups. The source list has 21 items. The group counts are 10, 9, 1, 1. Open the exported `Vault` and confirm `Retarget Source Asset` shows `SKM_Manny_Simple` and `Skeleton` shows `SK_Mannequin`. Save the exported assets. Evidence `frame_verified` at 02:34-03:55.
3. Use the UE 5.4+ outputs as bake inputs. Keep the mesh and skeleton selected in the automatic retargeter.

### 5. Enable root motion and name the retargeted set (025)

- For every target AnimSequence in the four folders, open `Asset Details > Root Motion`. Set `EnableRootMotion = true` and `Force Root Lock = true`. Preserve the displayed `Root Motion Root Lock = Ref Pose` and `Use Normalized Root Motion Scale = true`. Keep `Additive Anim Type = No additive` on these base motions. Save each sequence. Evidence `frame_verified` for the sampled changed and default fields at 00:37-01:42. Application to every individual Braced and FreeHang item is a course instruction with `unobserved` per-asset readback. Reopen every output to check both flags.
- Rename the retargeted copies to the target names above, in place in their matching groups. Preserve the source names. The Braced and FreeHang names use `RA_<group>_<action>`, with the observed `RA_Braced_HopLeft` exception. Mantle and Vault use `RA_<action>`. Evidence Ep 025 02:23-03:23 and Ep 029's edited sequences.
- Sampled frame counts are sanity checks for matching clips, not universal import overrides. `BracedClimbUp` source is 30 fps, 1.133333 s, 34 frames and 35 keys. `BracedMoveLeft` source is 30 fps, 1.166667 s, 35 frames and 36 keys. Retargeted `Vault` shows 35 sampled frames and 36 sampled keys. The editor exposes a separate 30 fps platform rate and displays `60000 fps` in the disabled Target Frame Rate field. Author from the actual sequence's samples and Sequencer's display range. Evidence `frame_verified` in Ep 024 02:18, 03:35, 03:55.

### 6. Bake contact bones into the existing AnimSequence (029)

1. Open the target sequence. Choose `Edit in Sequencer > Edit With FK Control Rig`, then `Bake To Control Rig`. Leave `Reduce Keys = false` with `Tolerance = 0.001` visible. Work in the generated linked Level Sequence `Driving_<asset>`, in a folder named for the AnimSequence. Expand `FKControlRig` in Sequencer. Use the `Foot` and `hand` filters to find target controls. In the demonstrated setup the Sequencer display rate is 30 fps. Evidence `frame_verified` at 01:40-02:14.
2. Open `Snapper` from the Animation panel. Configure `Keep Offset = false`, `Snap Position = true`, `Snap Rotation = true`, `Snap Scale = false`, and `Baking Key Settings = Keys Only`. The disabled `Frame Increment` display is `1`, `Reduce Keys` is clear, and the disabled `Tolerance` is `0.001`. Start the range at the first generated key and cover the entire playback range. The Braced Idle example shows Snapper `0000` through `0069*` and a Sequencer playback boundary at frame 70. Braced Move Left shows `0000` through `0034*` with a boundary at 35. The FreeHang Move clips have a 41-frame timeline display and show a `0041` Snapper end on the later hand passes. Read the generated range on each clip. Clip-specific sub-frame endpoints outside sampled panels are `unobserved`.
3. Select all existing keys on the destination foot rows `ik_foot_l_2` and `ik_foot_r_2` and delete their keys with the targets still available as controls. Do the same for the destination hand rows `ik_hand_l_2`, `ik_hand_r_2` and `ik_hand_gun_2` before their snaps. Keep the source FK tracks. For each row below, select the IK control and assign it under `Children`, select the FK control and assign it under `Parent`, and click `Snap Animation`. Children and Parent are the Snapper roles. In an equivalent data bake, match component-space position and rotation and recover the destination's local keys from its actual parent transform. This derivation follows the displayed Snapper assignments. Bake the right-hand weapon IK parent before snapping its right and left IK hand children.

| Order | Parent source binding | Children destination binding | PROFILE_DEFAULT control pair | Evidence |
| --- | --- | --- | --- | --- |
| 1 | `${BONE_FOOT_R}` | `${BONE_IK_FOOT_R}` | `foot_r_CONTROL` to `ik_foot_r_CONTROL` | 02:57 |
| 2 | `${BONE_FOOT_L}` | `${BONE_IK_FOOT_L}` | `foot_l_CONTROL` to `ik_foot_l_CONTROL` | 03:36 |
| 3 | `${BONE_HAND_R}` | `${BONE_WEAPON_R}` | `hand_r_CONTROL` to `ik_hand_gun_CONTROL` | 04:25 |
| 4 | `${BONE_HAND_R}` | `${BONE_IK_HAND_R}` | `hand_r_CONTROL` to `ik_hand_r_CONTROL` | 04:44 |
| 5 | `${BONE_HAND_L}` | `${BONE_IK_HAND_L}` | `hand_l_CONTROL` to `ik_hand_l_CONTROL` | 05:02 |

4. For each regenerated destination key set, marquee-select the whole key range, right-click the keys and select `Key Interpolation > Linear`. The key menu and the triangular Linear glyph are visible, with `Cubic (Auto)` visible on freshly generated keys in later clips. The first pass shows some hand keys as circles near Save, so verify interpolation on every destination selection. Exact channel-level interpolation readback is `unobserved` for those obscured selections.
5. Use Sequencer Save to write the results to the linked original AnimSequence. Reopen the Animation editor. For the course inputs, the Curves track expands to 126 generated curves after bake, including `Pose_0`, `Pose_1` and the following pose entries. Open the Curves dropdown and choose `Remove All Curves`. `RA_Braced_Idle` shows 0 curves before and after. On replacement inputs with authored curves, preserve the original curves and remove only entries introduced by this bake. That rule follows the observed before/after curve set and protects values consumed by other modules.
6. Remove `Asset Details > Asset User Data > Anim Sequence Level Sequence Link`. After saving the AnimSequence and confirming the baked tracks, remove the generated `Driving_<asset>` Level Sequence and its work folder. Reopen the saved AnimSequence independently. The course first shows `Curves (0)` with one user-data element and then `Curves (0)` with zero user-data elements. Evidence `frame_verified` at 05:28-06:08 and in subsequent examples. Some repeated examples show a folder-delete prompt or a remaining link or folder near the cut. Apply the verified first example's cleanup rule to all clips.
7. The bake is demonstrated on `RA_Braced_Idle`, `RA_Braced_MoveLeft`, `RA_Braced_MoveRight`, `RA_FreeHang_Idle`, `RA_FreeHang_MoveLeft`, and `RA_FreeHang_MoveRight`. Other individual bakes are `unobserved`. Execute the same five-control mapping over their exact generated key ranges. Read back the 5.4+ profile binding on the result and retain the intended `${SKELETON}` and `${SKEL_MESH}`.

### 2. Author the jump montages and IK envelopes

For traversal sequence bindings in this unit, resolve ${ANIM_ROOT} to /Game/TraversalSystem/Animations/RetargetedAnimations. Keep the existing mannequin locomotion root separate. Create /Game/TraversalSystem/Animations/Montages as the course ${MONTAGE_ROOT}. Create one AnimMontage per row on ${SKELETON} with one full-length segment at slot time 0. Use section Default at 0 with no following section or looping link, inferred from a single Default section, the unchecked Loop box and the one-shot demo. Read each source Sequence Length as EndPos and use segment PlayRate 1.0 as the fitting rule for the observed full segment. Evidence unobserved for the individual segment Details fields. The observed montage-level Rate Scale is independent of segment PlayRate.

| Montage | Sequence binding | Asset Rate Scale | Segment start | Segment end |
|---|---|---:|---:|---|
| AM_Braced_JumpToClimb | core.anim.braced_jump_to_climb / RA_Braced_JumpToClimb | 1.1 | 0 | Full source length, approximately 1.27 s |
| AM_FreeHang_JumpToClimb | core.anim.free_hang_jump_to_climb / RA_FreeHang_JumpToClimb | 1.2 | 0 | Full source length, approximately 2.47 s |

Shared observed montage fields in ep054 01:18-01:41 and 08:33-09:52. Blend Mode In and Out Standard. Blend Time 0.25 s and Mode Linear for both. Custom Curves None. Blend Out Trigger Time -1.0. Enable Auto Blend Out checked. Blend Profiles None. Preview Pose Asset None. Loop unchecked. Parent Asset and Asset Mapping Table None.

Register FullBody in DefaultGroup on the profile skeleton. Bind the montage track, every notify link and the sole traversal Slot node to DefaultGroup.FullBody [HOOK:TraversalFullBodySlot]. Set the AnimBP root motion mode to Root Motion from Montages Only.

Curves are named LeftFootIK, RightFootIK, LeftHandIK and RightHandIK. Add the scalar animation curves on the montage. Use a flat zero before the contact ramp and a flat one after it through blend-out. Evidence frame_verified for the curve sets and final shape. The exact interpolation enum on the keys and sub-frame zero-key times without a selected key readout are unobserved. For those times, place the zero key at the last off-contact sample using the observed paired limb and timeline as a guide. Fit a short monotonic ramp between the two keys. Use montage timeline seconds before applying the asset Rate Scale.

| Montage | Curve | Last zero / first one |
|---|---|---|
| Braced | LeftFootIK | Zero at approximately 0.50 s by key position. First one at 0.51 s. |
| Braced | RightFootIK | Zero at the approximate 0.50 s tick. First one at 0.51 s. |
| Braced | LeftHandIK | Zero key readout 0.666667 s. First one at 0.67 s. |
| Braced | RightHandIK | Zero near frame 20 by alignment with LeftHandIK. First one at 0.67 s. |
| Free hang | LeftHandIK | Zero at 0.70 s. First one at 0.71 s. |
| Free hang | RightHandIK | Zero at about 0.70 s by alignment with LeftHandIK. First one at 0.71 s. |

Free hang has only the two hand curves. Use the style-specific idle curves in section 7 to carry the weights after the montage fades. No montage foot contact is authored for free hang.

### 3. Author the Motion Warping windows

Add Motion Warping notify states (AnimNotifyState_MotionWarping) on notify track 1. The class and root-motion modifier are distinct. Set Root Motion Modifier to Skew Warp. For all three windows, set Warp Point Anim Provider None, Warp Translation true, Ignore ZAxis false, Mode Linear, Warp Rotation true, Rotation Type Default, Rotation Method Slerp and Warp Rotation Time Multiplier 1.0. The displayed Warp Max Rotation Rate is 0.0 with Slerp. The braced notify showed Trigger on Dedicated Server checked, Trigger on Follower unchecked, Notify Filter Type No Filtering and Link Method Absolute. Link to FullBody and use the normal notify defaults for collapsed fields. Confirm the notify evaluates at montage time.

| Montage | Warp Target Name | Start (s) | End (s) | Duration (s) |
|---|---|---:|---:|---:|
| Braced | TopResultWarp | 0 by timeline | approximately 0.83 | approximately 0.83 |
| Free hang | TopResultWarp | 0 by timeline | approximately 1.154 | approximately 1.154 |
| Free hang | BalanceWarp | 1.154 | 1.749 derived | 0.595 |

The BalanceWarp tooltip gives start 1.154 s (frame 35) and duration 0.595 s. The other window boundaries use the timeline handles where exact stored precision is unobserved. Match the braced end at approximately frame 25 on the 30 fps reference and make the free-hang windows contiguous at the shared boundary. When substituting a clip, set the top warp from launch through catch and the balance warp from catch through the end of the settling phase. The free-hang balance window ends before the montage ends. Fit against the root track and pose preview. Evidence ep055 00:42-03:08.

### Author the four montages

Create these montages in the profile montage root on the profile skeleton. Bind DefaultGroup.FullBody and use the prepared root-motion clips and the shared player.

All four have single section `Default` starting at 0, single animation segment at montage position 0, segment Start Time 0, Play Rate 1.0, Loop Count 1, and Montage Loop unchecked. Section NextSection is `unobserved` (evidence: unobserved). Author a single non-looping section and verify it reaches the existing completion path. Blend Mode In and Out are Standard, both blend curves Linear, blend profiles None and Enable Auto Blend Out checked. End Time and blend settings are `frame_verified`.

| Montage | Segment | End Time (s) | Blend In | Blend Out | Blend Out Trigger Time | Rate Scale | Video |
|---|---|---:|---:|---:|---:|---:|---|
| `AM_Braced_FallingClimb` | `RA_Braced_FallingClimb` | 1.26667 | 0.1 | 0.1 | -1.0 | 1.0 | 080 02:04, 08:10 |
| `AM_Freehang_FallingClimb` | `RA_FreeHang_FallingClimb` | 2.0 | 0.1 | 0.1 | -1.0 | 1.0 | 080 10:15, 14:22 |
| `AM_Braced_ClimbUp` | `RA_Braced_ClimbUp` | 1.133333 | 0.25 | 0.2 | 0.0 | 1.9 | 085 01:31, 02:58 |
| `AM_Freehang_ClimbUp` | `RA_FreeHang_ClimbUp` | 3.866667 | 0.25 | 0.1 | -1.0 | 1.8 | 085 04:10, 05:37 |

#### Notify windows

Add `AnimNotifyState_MotionWarping` (editor `Motion Warping`) to track `1`. Use Root Motion Modifier `Skew Warp`, Warp Point Anim Provider `None`, Warp Translation true, Mode Linear, Warp Rotation true, Rotation Type Default, Rotation Method Slerp, Warp Rotation Time Multiplier 1.0. The inactive Warp Max Rotation Rate displays 0.0. The existing `PlayTraversalMontage` graph publishes `TopResultWarp` and `BalanceWarp` through the configured Motion Warping component using the selected data and wall-relative placement. Keep the two names exact. Apply rates only at playback and author windows in unscaled montage time.

| Montage | Track | Notify State | Warp Target Name | Ignore ZAxis | Start (s) | End (s) | Duration (s) | Evidence |
|---|---:|---|---|---|---|---|---|---|
| Braced falling climb | 1 | Motion Warping | `TopResultWarp` | false | ~0.05 | ~0.33 | ~0.28 | Payload frame_verified 080 08:10. Unit-end handles inferred from 081 01:03. |
| Braced falling climb | 1 | Motion Warping | `BalanceWarp` | false | ~0.36 | ~1.22 | ~0.86 | Payload frame_verified 080 09:11. Handles inferred from 081 01:03. |
| Free-hang falling climb | 1 | Motion Warping | `None` | true | 0 by ruler | ~0.37 | ~0.37 | [COURSE_LITERAL] The latest selected first-state panel shows None and checked Ignore ZAxis at 080 13:23. The bounds are inferred from 081 01:24. |
| Free-hang falling climb | 1 | Motion Warping | `BalanceWarp` | false | ~0.54 | ~1.80 | ~1.26 | Payload frame_verified 080 14:22. Handles inferred from 081 01:24. |
| Braced climb-up | 1 | Motion Warping | `TopResultWarp` | false | ~0.42 | ~1.12 | ~0.70 | Payload frame_verified 085 03:00. Handles inferred from 085 03:01. |
| Free-hang climb-up | 1 | Motion Warping | `TopResultWarp` | false | 0 by ruler | ~1.16 | ~1.16 | Payload frame_verified 085 05:37. Handles inferred from 085 05:00 and 05:37. |

Exact stored subframe values for Motion Warping bounds are `unobserved` where only the ruler is available. Use the approximate handles against the course clips and confirm visually at the contact pose. Fit the early falling window to approach and the later `BalanceWarp` window to settle into the appropriate hang. Set the climb-up window's end at the targeted movement phase so the root and capsule reach the top with feet supported in the continuation. If the free-hang approach window matters during integration, inspect its serialized Warp Target Name before relying on it. `TopResultWarp` is the upstream approach target for a fitted replacement window (evidence: inferred from the braced counterpart and shared dispatcher). Keep the observed course value for a literal reconstruction.

Author the final side-specific adjustment states from the combined notify table below. Both climb-up montages use motion warp only.

#### Falling-climb IK curves

Author montage float curves with a flat 0 lead, a short rise to 1 at the contact marker and a flat 1 hold through the blend into climb. Curve names, direction of rise and the 0/1 levels are verified from the curve views and timeline. Exact key times and interpolation serialization are `unobserved`. Use the visual rise positions below as starting seeds (evidence: inferred from the montage ruler at about 30 fps), then scrub the replacement clip and set the low/high keys around the first stable contact. The high segment should not fall before the montage yields to climb. Keep foot curves exclusive to the braced falling montage. Both climb-up montages show zero curves.

| Montage | Curve | Approximate rise at frame | Video |
|---|---|---:|---|
| Braced falling climb | `LeftHandIK` | 7 | 080 03:11, 06:37 |
| Braced falling climb | `RightHandIK` | 10 | 080 04:31, 06:37 |
| Braced falling climb | `RightFootIK` | 19 | 080 06:25-06:37 |
| Braced falling climb | `LeftFootIK` | 29 | 080 05:41, 06:37 |
| Free-hang falling climb | `LeftHandIK` | 7 | 080 11:23, 081 01:24 |
| Free-hang falling climb | `RightHandIK` | 8 | 080 12:13-12:20, 081 01:24 |

### Montages and segment settings

Create one montage per row on `${SKELETON}`. Place one segment at Starting Position `0.0`, Start Time `0.0`, Play Rate `1.0`, Loop Count `1`. These values are frame-verified on the selected segments and inferred for unchanged single-segment copies. Author one `Default` section at zero, with no looping (next section setting unobserved in the video, verify in Montage Sections and leave without a successor). Set Blend Mode In and Out to `Standard`, both Mode values to `Linear`, both Custom Curve values to `None`. All times are montage seconds.

| Montage | Segment | Segment End Time | Blend In / Out | Rate Scale | Evidence |
|---|---|---:|---|---:|---|
| `AM_BracedClimb_Hop_Down` | `RA_Braced_HopDown` | 0.9 | 0.25 / 0.25 | 1.0 (default, unobserved) | 092 |
| `AM_BracedClimb_Hop_Up` | `RA_Braced_HopUp` | ~1.667 | 0.1 / 0.2 | 1.0 (default, unobserved) | 092 |
| `AM_BracedClimb_Hop_Left` | `RA_Braced_HopLeft` | 1.5 | 0.1 / 0.25 | 1.0 (default, unobserved) | 093 |
| `AM_BracedClimb_Hop_Right` | `RA_Braced_HopRight` | ~1.5 | 0.1 / 0.25 | 1.0 (default, unobserved) | 093 |
| `AM_BracedClimb_Hop_LeftUp` | `RA_Braced_HopLeft` | ~1.5 | 0.1 / 0.25 (copied) | 1.0 (default, unobserved) | 093 |
| `AM_BracedClimb_Hop_RightUp` | `RA_Braced_HopRight` | ~1.5 | 0.1 / 0.25 (copied) | 1.0 (default, unobserved) | 093 |
| `AM_FreeHang_Hop_Left` | `RA_FreeHang_HopLeft` | 1.5 | 0.2 / 0.3 | 1.2 | 095 trim, 102 final blend and rate |
| `AM_FreeHang_Hop_Right` | `RA_FreeHang_HopRight` | 1.5 | 0.2 / 0.3 | 1.2 | 095 trim, 102 final blend and rate |
| `AM_FreeHang_HopDown` | `RA_FreeHang_HopDown` | 0.933333 | 0.25 / 0.25 | 1.0 (default, unobserved) | 094 |

`~` marks ruler-derived segment ends. For Braced Up, use the endpoint of the roughly 50-frame segment. For the Braced Right and diagonal copies, read the selected segment and match the visible 45-frame extent. The FreeHang side montages have a 45-frame visible extent. Fit segment End Time to 1.5 s (evidence: inferred from ruler extent and percentage). The diagonal montages reuse the corresponding side sequences. The visually distinct timing and target displacement make them separate montage assets.

### Notify states and curves

Track `1` contains `AnimNotifyState_MotionWarping` (editor label `MotionWarping`) with root motion modifier `Skew Warp`. Set Warp Target Name to `TopResultWarp`, Warp Point Anim Provider to `None`, Warp Translation and Warp Rotation to `true`, Mode to `Linear`, Rotation Type to `Default`, Rotation Method to `Slerp`, Warp Rotation Time Multiplier to `1.0`, and Warp Max Rotation Rate to `0.0`. The inactive Warp Point Anim Bone Name reads `None` where exposed. Set Ignore ZAxis per row. The inactive animation warp-point transform is unobserved. Keep it inactive with provider `None`.

Install the side-specific adjustment states using the combined notify table below.

| Montage | Ignore ZAxis | MotionWarping start-end | Approx duration |
|---|---|---|---:|
| `AM_BracedClimb_Hop_Down` | false | 0.17-0.63 | 0.46 |
| `AM_BracedClimb_Hop_Up` | false | 0.01-0.78 | 0.77 |
| `AM_BracedClimb_Hop_Left` | false | 0.00-1.02 | 1.02 |
| `AM_BracedClimb_Hop_Right` | false (copied) | 0.00-1.02 | 1.02 |
| `AM_BracedClimb_Hop_LeftUp` | false (copied) | 0.00-1.20 | 1.20 |
| `AM_BracedClimb_Hop_RightUp` | false (copied) | 0.02-1.23 | 1.21 |
| `AM_FreeHang_Hop_Left` | inferred false | 0.00-1.15 | 1.15 |
| `AM_FreeHang_Hop_Right` | false | 0.00-1.15 | 1.15 |
| `AM_FreeHang_HopDown` | false | 0.04-0.39 | 0.35 |

Notify spans and durations are `inferred` from the latest visible handles, calibrated against the 30 fps animation ruler. Serialized subframe timings are `unobserved`. Use the frame-indexed fitted intervals as initial placements, then lock the warp end to the pose where the root reaches the target. Preserve any observed adjustment relative to the first placement. Braced Right and both diagonals inherit the earlier Braced Left warp payload (evidence: inferred). Read back the saved Ignore ZAxis on the Braced Left and copies. The fitted profile enables Z warping to let the diagonal variants reach a higher ledge. FreeHang Left Ignore ZAxis was seen enabled while typing the target. Its final flag needs readback. The fitted value `false` follows the mirrored FreeHang Right's final setting. For a replacement, fit the horizontal and vertical displacement in PIE and use the actual saved flag when available.

| Montage | LeftHandIK low interval | RightHandIK low interval | LeftFootIK goes high | RightFootIK goes high |
|---|---|---|---|---|
| `AM_BracedClimb_Hop_Down` | 0.26-0.50 | 0.30-0.60 | 0.54 | 0.64 |
| `AM_BracedClimb_Hop_Up` | 0.23-0.74 | 0.23-0.74 | 1.00 | 1.00 |
| `AM_BracedClimb_Hop_Left` | 0.26-0.71 | 0.26-0.71 | 0.74 | 0.80 |
| `AM_BracedClimb_Hop_Right` | 0.26-0.71 | 0.26-0.71 | 0.74 | 0.80 |
| `AM_BracedClimb_Hop_LeftUp` | 0.32-0.80 | 0.32-0.80 | 0.90 | 0.72 |
| `AM_BracedClimb_Hop_RightUp` | 0.32-0.80 | 0.32-0.80 | 0.72 | 0.90 |
| `AM_FreeHang_Hop_Left` | 0.50-0.71 | 0.64-0.95 | absent | absent |
| `AM_FreeHang_Hop_Right` | 0.64-0.95 | 0.50-0.71 | absent | absent |
| `AM_FreeHang_HopDown` | on at ~0.36 | on at ~0.36 | absent | absent |

The curve names, topology and visible 0/1 weights are `frame_verified`. Numerical transition windows in this table are `inferred` from the last visible curve traces. The entries indicate fitted transition times at the precision of the ruler. Exact intermediate key times, interpolation modes, and handles are `unobserved` where the key editor does not expose them. Use two adjacent keys at each transition to preserve the observed sharp ramps and the plateaus (hands `1 -> 0 -> 1`, feet `0 -> 1`). Compare hand release and reacquisition at their separate contact poses and feet against first braced contact. FreeHang Down both hands start at 0 and rise near the same time. FreeHang has no foot curves in its montage track. FreeHang Right swaps the early and late hand roles relative to Left. The Braced Up hand transitions are paired, as are its two foot transitions. The diagonal copies use later hand reacquisition and distinct mirrored foot contact timing.

### Mantle and Vault montages

Create the `AnimMontage` assets on `${SKELETON}` in `${MONTAGE_ROOT}` (course folder `/Game/TraversalSystem/Animations/Montages`). Use one segment at Starting Position 0.0, Start Time 0.0, Play Rate 1.0 and Loop Count 1. Keep Loop off and Enable Auto Blend Out on. Blend Mode In and Out are Standard, their Mode is Linear, and the Custom Curves and Blend Profiles are None. Blend Out Trigger Time is -1.0. The section `Default` starts at zero. Its serialized Next Section is `unobserved`. Set it to no successor for a one-shot action and read back the section by name. The timeline shows Curves (0) on both montages. Use the source's root motion and preserve the authored exit pose.

| Montage | Segment | Segment End Time (s) | Montage Rate Scale | Blend In (s) | Blend Out (s) | Evidence |
|---|---|---:|---:|---:|---:|---|
| `AM_Mantle` | `RA_Mantle` | 1.7 | 1.2 | 0.25 | 0.2 | frame_verified 097 01:34 and 02:29 |
| `AM_Vault` | `RA_Vault` | 1.166667 | 1.0 | 0.25 | 0.25 | frame_verified 099 00:43 and 02:34 |

Add `AnimNotifyState_MotionWarping` (editor `MotionWarping`) for the following windows on each montage. Use Root Motion Modifier Skew Warp, Warp Point Anim Provider None, Warp Translation true, Ignore ZAxis false, Mode Linear, Warp Rotation true, Rotation Type Default, Rotation Method Slerp, Warp Rotation Time Multiplier 1.0 and inactive Warp Max Rotation Rate 0.0. Leave the unused warp point animation transform at the modifier default. No `AN_AdjustIK` instance is needed on either montage.

| Montage | Notify track | Warp Target Name | Start (s) | End (s) | Duration (s) | Timing evidence |
|---|---:|---|---:|---:|---:|---|
| `AM_Mantle` | 1 | `TopResultWarp` | 0.000 | 0.312 | 0.312 | frame_verified tooltip 097 02:07, final handles 02:29 |
| `AM_Vault` | 1 | `TopResultWarp` | 0.000 | ~0.313 | ~0.313 | inferred from final 30 fps ruler and first handles 099 02:34 |
| `AM_Vault` | 2 | `DepthResultWarp` | 0.302 | 0.647 | 0.345 | frame_verified tooltip 099 02:34, end is sum |
| `AM_Vault` | 1 | `VaultResultWarp` | ~0.647 | ~0.897 | ~0.250 | inferred from final handles 099 02:34 |

Use unscaled montage seconds. Preserve the small overlap at Vault's first boundary visible between the two tracks. Exact sub-millisecond timings and the serialized values behind ruler-only estimates are `unobserved`. Read back the original if available. For a substitute animation fit the first end to near-edge clearance/contact, the depth end to rear-edge clearance, and the Vault window end to landing. Fit Mantle's only window to the approach/contact pose before the root travels onto the top.

### Final adjustment notify instances

Author two `AN_AdjustIK` instances on separate tracks for each montage below. Create /Game/TraversalSystem/AnimNotifies/AN_AdjustIK with parent AnimNotifyState and compile its shell with editable Boolean `Left` before placing instances. CORE06 supplies its callback at [HOOK:AdjustIKNotifyEnd]. Instances are linked with Absolute and the active montage slot. Selected instances show Trigger on Dedicated Server true, Trigger on Follower false and Notify Filter Type No Filtering. Reuse that configuration and the existing MotionWarping states. Callback timing is the notify end, so changing the new state's duration changes when the side is updated. Author all time values in montage seconds.

| Lateral montage | Track | Left | Start (s) | End (s) | Duration (s) |
|---|---:|---|---:|---:|---:|
| `AM_FreeHang_Hop_Left` | 2 | true | 0.481 | 0.623 | 0.142 |
| `AM_FreeHang_Hop_Left` | 3 | false | ~0.58 | ~0.92 | ~0.34 |
| `AM_FreeHang_Hop_Right` | 2 | false | ~0.47 | ~0.62 | ~0.15 |
| `AM_FreeHang_Hop_Right` | 3 | true | ~0.59 | ~0.93 | ~0.34 |

The first Left window uses the tooltip at 102 03:02. The other spans are inferred from the latest handles at 102 03:04 and 03:44. Both sequences show the first hand IK weight drop around frame 15 and restore near frame 21. The trailing hand drops around frame 19 and restores near frame 28. Mirror which hand owns each curve interval. Fit the corresponding notify end inside its hand's low-weight window before the curve restores its IK influence. Preserve the paired sequence assets and existing curve keys. Episode 102 shows Blend In 0.2, Blend Out 0.3 and Rate Scale 1.2 on both lateral montages.

For the following synchronized actions use one `Left=true` instance and one `Left=false` instance with matching start and end. Track pairs list the upper/lower tracks. Assign Left=true to the upper track and Left=false to the lower track when rebuilding a co-timed pair. The assignment is inferred from equivalent simultaneous dispatch. Use the same interval on the two tracks. The recorded span comes from one tooltip where explicit, and a matching second span is inferred from the alignment. The two ruler-only rows use approximate starts and durations. When serialized times are unavailable, fit the end before IK weight rises on both sides and confirm matching endpoints by tooltip.

| Montage | Existing segment | Tracks | Start (s) | Duration (s) | Evidence 102 |
|---|---|---|---:|---:|---|
| `AM_Braced_FallingClimb` | `RA_Braced_FallingClimb` | 3 / 2 | 0.162 | 0.042 | 04:08-04:14 |
| `AM_Braced_JumpToClimb` | `RA_Braced_JumpToClimb` | 3 / 2 | 0.404 | 0.037 | 04:29-04:52 |
| `AM_BracedClimb_Hop_Down` | `RA_Braced_HopDown` | 2 / 3 | 0.294 | 0.075 | 05:00-05:25 |
| `AM_BracedClimb_Hop_Left` | `RA_Braced_HopLeft` | 2 / 3 | 0.219 | 0.125 | 05:29-05:48 |
| `AM_BracedClimb_Hop_LeftUp` | `RA_Braced_HopLeft` | 2 / 3 | 0.293 | 0.121 | 05:55-06:14 |
| `AM_BracedClimb_Hop_Right` | `RA_Braced_HopRight` | 2 / 3 | ~0.217 | ~0.183 | 06:25-06:36 |
| `AM_BracedClimb_Hop_RightUp` | `RA_Braced_HopRight` | 2 / 3 | 0.296 | 0.132 | 06:50-06:58 |
| `AM_BracedClimb_Hop_Up` | `RA_Braced_HopUp` | 2 / 3 | 0.213 | 0.147 | 07:14-07:24 |
| `AM_Freehang_FallingClimb` | `RA_FreeHang_FallingClimb` | 3 / 2 | 0.152 | 0.033 | 07:45-07:58 |
| `AM_FreeHang_HopDown` | `RA_FreeHang_HopDown` | 2 / 3 | 0.151 | 0.083 | 08:15-08:35 |
| `AM_FreeHang_JumpToClimb` | `RA_FreeHang_JumpToClimb` | 3 / 2 | ~0.48 | ~0.07 | 08:49-08:59 |

Existing curves are `LeftHandIK` and `RightHandIK` on the free-hang actions. The braced actions in the table also show `LeftFootIK` and `RightFootIK`. Exact key times, values and interpolation modes are `unobserved` in these timeline views. Preserve the upstream curves and use their weight-restoration edge as the readback/fitting reference. `AM_Braced_ClimbUp` shows a MotionWarping state and no `AN_AdjustIK` at 102 03:52. Keep it outside the instance migration.

### 4. Define the action data

In /Game/TraversalSystem/DataAssets create Blueprint Class TraversalActionData with parent Primary Data Asset. Use member names ActionMontage (Anim Montage Object Reference), InState and OutState (Gameplay Tag), and Warp1XOffset, Warp1ZOffset, Warp2XOffset, Warp2ZOffset, Warp3XOffset and Warp3ZOffset (Float). Compile the Blueprint. Create both Data Asset instances using TraversalActionData as the class. InState is Traversal.State.ReadyToClimb and OutState is Traversal.State.Climb for both.

| Data Asset | ActionMontage | Warp1XOffset | Warp1ZOffset | Warp2XOffset | Warp2ZOffset | Warp3XOffset | Warp3ZOffset |
|---|---|---:|---:|---:|---:|---:|---:|
| DA_Braced_JumpToClimb | AM_Braced_JumpToClimb | -42.0 | -180.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| DA_FreeHang_JumpToClimb | AM_FreeHang_JumpToClimb | -50.0 | -203.0 | 7.0 | -203.0 | 0.0 | 0.0 |

Evidence frame_verified, ep055 03:30-09:24 and ep056 00:32-00:35. Use these offsets for the reference mannequin branch. For a replacement profile, align the root so the authored gripping pose meets the ledge and verify capsule clearance at montage exit.

Create TraversalComponent.TraversalActionData as a TraversalActionData Object Reference, default None, replication None. Create TraversalComponent.NextClimbHitResult as Hit Result, default empty hit, replication None. Store the entire hit so the upcoming climb owns a snapshot. Keep evaluating playback warp positions from WallTopResult as shown. Reuse Gameplay Tag member TraversalAction with default Traversal.Action.NoAction.

Tag source is /Game/TraversalSystem/DataTables/DT_GameplayTags_TraversalSystem. Reuse state tags Traversal.State.FreeRoam, Traversal.State.ReadyToClimb and Traversal.State.Climb. Reuse action tags Traversal.Action.NoAction, Traversal.Action.BracedClimb and Traversal.Action.FreeHang. Reuse styles Traversal.ClimbStyle.BracedClimb and Traversal.ClimbStyle.FreeHang. State, action and style are three distinct fields. Use exact tag equality in the equality nodes.

### Falling and climb-up action data

| Data Asset | Action Montage | In State | Out State | Warp 1 XOffset | Warp 1 ZOffset | Warp 2 XOffset | Warp 2 ZOffset | Warp 3 XOffset | Warp 3 ZOffset | Video |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---|
| `DA_Braced_FallingClimb` | `AM_Braced_FallingClimb` | `Traversal.State.ReadyToClimb` | `Traversal.State.Climb` | -43 | -105 | -42 | -200 | 0 | 0 | 082 00:32 |
| `DA_FreeHang_FallingClimb` | `AM_Freehang_FallingClimb` | `Traversal.State.ReadyToClimb` | `Traversal.State.Climb` | -20 | -140 | -8 | -200 | 0 | 0 | 081 03:04 |
| `DA_Braced_ClimbUp` | `AM_Braced_ClimbUp` | `Traversal.State.Mantle` | `Traversal.State.FreeRoam` | 50 | 3 | 0 | 0 | 0 | 0 | 086 03:13 |
| `DA_FreeHang_ClimbUp` | `AM_Freehang_ClimbUp` | `Traversal.State.Mantle` | `Traversal.State.FreeRoam` | -5 | -118 | 30 | 1.5 | 0 | 0 | 086 03:10 |

### Traversal action data

At `/Game/TraversalSystem/DataAssets`, create instances of `TraversalActionData`. For each row set `Action Montage` to the named montage, `In State` to `Traversal.State.ReadyToClimb`, `Out State` to `Traversal.State.Climb`. `Warp 2XOffset`, `Warp 2ZOffset`, `Warp 3XOffset`, `Warp 3ZOffset` are `0.0`. Use the existing montage player's mapping from Warp 1 X along `Wall Rotation` forward and Warp 1 Z along world up. The three corrected X values below are the final UE 5.4 settings from episode 096.

| Action Gameplay Tag | Data Asset | Action Montage | Warp 1XOffset | Warp 1ZOffset | Evidence |
|---|---|---|---:|---:|---|
| `Traversal.Action.BracedClimb.HopDown` | `DA_Braced_HopDown` | `AM_BracedClimb_Hop_Down` | -30.0 | -173.0 | frame_verified 096 |
| `Traversal.Action.BracedClimb.HopUp` | `DA_Braced_HopUp` | `AM_BracedClimb_Hop_Up` | -60.0 | -163.0 | frame_verified 095 |
| `Traversal.Action.BracedClimb.HopLeft` | `DA_Braced_HopLeft` | `AM_BracedClimb_Hop_Left` | -42.0 | -192.0 | frame_verified 096 |
| `Traversal.Action.BracedClimb.HopRight` | `DA_Braced_HopRight` | `AM_BracedClimb_Hop_Right` | -42.0 | -192.0 | frame_verified 096 |
| `Traversal.Action.BracedClimb.HopLeftUp` | `DA_Braced_HopLeftUp` | `AM_BracedClimb_Hop_LeftUp` | -48.0 | -182.0 | frame_verified 095 |
| `Traversal.Action.BracedClimb.HopRightUp` | `DA_Braced_HopRightUp` | `AM_BracedClimb_Hop_RightUp` | -48.0 | -182.0 | frame_verified 095 |
| `Traversal.Action.FreeHang.HopLeft` | `DA_FreeHang_HopLeft` | `AM_FreeHang_Hop_Left` | -10.0 | -200.0 | frame_verified 095 |
| `Traversal.Action.FreeHang.HopRight` | `DA_FreeHang_HopRight` | `AM_FreeHang_Hop_Right` | -10.0 | -200.0 | inferred from duplication and final directional routing |
| `Traversal.Action.FreeHang.HopDown` | `DA_FreeHang_HopDown` | `AM_FreeHang_HopDown` | -33.0 | -163.0 | frame_verified 095 |

The FreeHang Right Details capture confirms inherited offsets before swapping the montage. The final numbers are inferred from the shown duplication and no sampled offset change. Read back the right asset after assignment or fit X for capsule clearance and Z for hand contact with the destination ledge. Use the same fitting rule for a different avatar profile. The current and next hit results stay in the traversal component.

### Mantle and Vault action data

Create instances of `TraversalActionData` in `/Game/TraversalSystem/DataAssets`. Set `Action Montage`, `In State`, `Out State` and all six offset fields as follows. Distances are centimeters.

| Data asset | Action Montage | In State | Out State | Warp 1XOffset | Warp 1ZOffset | Warp 2XOffset | Warp 2ZOffset | Warp 3XOffset | Warp 3ZOffset |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| `DA_Mantle` | `AM_Mantle` | `Traversal.State.Mantle` | `Traversal.State.FreeRoam` | -70.0 | -90.0 | 35.0 | 2.0 | 0.0 | 0.0 |
| `DA_Vault` | `AM_Vault` | `Traversal.State.Vault` | `Traversal.State.FreeRoam` | -70.0 | -60.0 | -30.0 | -45.0 | 0.0 | 3.0 |

Evidence 098 03:26 and 100 04:27-04:30. Vault's third Z is the later data asset edit. The component consumes the active data instance before registering warp transforms or starting its montage.

### Final action dispatch and playback

```yaml
graph: TraversalComponent.SetTraversalAction
purpose: Store and publish a changed action tag, then dispatch by exact configured action.
evidence: frame_verified
nodes:
  N1: {type: Function Entry, name: Set Traversal Action, outputs: [New Traversal Action]}
  N2: {type: Get, variable: TraversalAction, existing: true}
  N3: {type: Not Equal (Gameplay Tag), pure: true}
  N4: {type: Branch}
  N5: {type: Set, variable: TraversalAction}
  N6: {type: Get, variable: AnimInstance, existing: true}
  N7: {type: Set Traversal Action (Message), interface: I_Traversal_ABP}
  N8: {type: Switch on Gameplay Tag, has_default_pin: false, pin_tags: [Traversal.Action.NoAction, Traversal.Action.BracedClimb, Traversal.Action.FreeHang, Traversal.Action.BracedClimb.FallingClimb, Traversal.Action.FreeHang.FallingClimb, Traversal.Action.BracedClimb.ClimbUp, Traversal.Action.FreeHang.ClimbUp, Traversal.Action.BracedClimb.HopUp, Traversal.Action.BracedClimb.HopDown, Traversal.Action.BracedClimb.HopLeft, Traversal.Action.BracedClimb.HopRight, Traversal.Action.BracedClimb.HopLeftUp, Traversal.Action.BracedClimb.HopRightUp, Traversal.Action.FreeHang.HopDown, Traversal.Action.FreeHang.HopLeft, Traversal.Action.FreeHang.HopRight, Traversal.Action.Mantle, Traversal.Action.Vault]}
  N9: {type: Reset Traversal Results, existing: true, inputs: {Target: self}}
  N10: {type: Set, variable: TraversalActionData, inputs: {Traversal Action Data: DA_Braced_JumpToClimb}}
  N11: {type: Set, variable: TraversalActionData, inputs: {Traversal Action Data: DA_FreeHang_JumpToClimb}}
  N12: {type: Play Traversal Montage, inputs: {Target: self}}
  N13: {type: Set, variable: TraversalActionData, inputs: {Traversal Action Data: DA_Braced_FallingClimb}}
  N14: {type: Set, variable: TraversalActionData, inputs: {Traversal Action Data: DA_FreeHang_FallingClimb}}
  N15: {type: Set, variable: TraversalActionData, inputs: {Traversal Action Data: DA_Braced_ClimbUp}}
  N16: {type: Set, variable: TraversalActionData, inputs: {Traversal Action Data: DA_FreeHang_ClimbUp}}
  N17: {type: Set, variable: TraversalActionData, inputs: {Traversal Action Data: DA_Braced_HopUp}}
  N18: {type: Set, variable: TraversalActionData, inputs: {Traversal Action Data: DA_Braced_HopDown}}
  N19: {type: Set, variable: TraversalActionData, inputs: {Traversal Action Data: DA_Braced_HopLeft}}
  N20: {type: Set, variable: TraversalActionData, inputs: {Traversal Action Data: DA_Braced_HopRight}}
  N21: {type: Set, variable: TraversalActionData, inputs: {Traversal Action Data: DA_Braced_HopLeftUp}}
  N22: {type: Set, variable: TraversalActionData, inputs: {Traversal Action Data: DA_Braced_HopRightUp}}
  N23: {type: Set, variable: TraversalActionData, inputs: {Traversal Action Data: DA_FreeHang_HopDown}}
  N24: {type: Set, variable: TraversalActionData, inputs: {Traversal Action Data: DA_FreeHang_HopLeft}}
  N25: {type: Set, variable: TraversalActionData, inputs: {Traversal Action Data: DA_FreeHang_HopRight}}
  N26: {type: Set, variable: TraversalActionData, inputs: {Traversal Action Data: DA_Mantle}}
  N27: {type: Set, variable: TraversalActionData, inputs: {Traversal Action Data: DA_Vault}}
exec:
  - N1.Then -> N4.Execute
  - N4.True -> N5.Execute
  - N5.Then -> N7.Execute
  - N7.Then -> N8.Execute
  - N8.Traversal. Action. No Action -> N9.Execute
  - N8.Traversal. Action. Braced Climb -> N10.Execute
  - N8.Traversal. Action. Free Hang -> N11.Execute
  - N10.Then -> N12.Execute
  - N11.Then -> N12.Execute
  - N8.Traversal.Action.BracedClimb.FallingClimb -> N13.Execute
  - N13.Then -> N12.Execute
  - N8.Traversal.Action.FreeHang.FallingClimb -> N14.Execute
  - N14.Then -> N12.Execute
  - N8.Traversal.Action.BracedClimb.ClimbUp -> N15.Execute
  - N15.Then -> N12.Execute
  - N8.Traversal.Action.FreeHang.ClimbUp -> N16.Execute
  - N16.Then -> N12.Execute
  - N8.Traversal.Action.BracedClimb.HopUp -> N17.Execute
  - N17.Then -> N12.Execute
  - N8.Traversal.Action.BracedClimb.HopDown -> N18.Execute
  - N18.Then -> N12.Execute
  - N8.Traversal.Action.BracedClimb.HopLeft -> N19.Execute
  - N19.Then -> N12.Execute
  - N8.Traversal.Action.BracedClimb.HopRight -> N20.Execute
  - N20.Then -> N12.Execute
  - N8.Traversal.Action.BracedClimb.HopLeftUp -> N21.Execute
  - N21.Then -> N12.Execute
  - N8.Traversal.Action.BracedClimb.HopRightUp -> N22.Execute
  - N22.Then -> N12.Execute
  - N8.Traversal.Action.FreeHang.HopDown -> N23.Execute
  - N23.Then -> N12.Execute
  - N8.Traversal.Action.FreeHang.HopLeft -> N24.Execute
  - N24.Then -> N12.Execute
  - N8.Traversal.Action.FreeHang.HopRight -> N25.Execute
  - N25.Then -> N12.Execute
  - N8.Traversal.Action.Mantle -> N26.Execute
  - N26.Then -> N12.Execute
  - N8.Traversal.Action.Vault -> N27.Execute
  - N27.Then -> N12.Execute
data:
  - N1.New Traversal Action -> N3.A
  - N2.Traversal Action -> N3.B
  - N3.Return Value -> N4.Condition
  - N1.New Traversal Action -> N5.Traversal Action
  - N6.Anim Instance -> N7.Target
  - N5.Traversal Action -> N7.New Traversal Action
  - N5.Traversal Action -> N8.Selection
notes:
  - "Public impure function. NewTraversalAction is Gameplay Tag. No outputs."
  - "[COURSE_LITERAL] False is unconnected and the interface Boolean Return Value is unused. Calling NoAction while already NoAction does not enter Reset Traversal Results."
  - "[HOOK:PlayTraversalAction] Only the matched case selects its data and enters the shared montage player. CornerMove is a movement label with no montage case. NoAction is the sole reset case."
```

```yaml
graph: TraversalComponent.FindWarpLocation
purpose: Offset the hit point along wall forward and world up.
evidence: frame_verified
nodes:
  N1: {type: Function Entry, name: Find Warp Location, outputs: [Location, Rotation, XOffset, ZOffset]}
  N2: {type: Vector Move Forward, existing: true, pure: true}
  N3: {type: Vector Move Up, existing: true, pure: true}
  N4: {type: Return Node, inputs: {Warp Location: Vector}}
exec:
  - N1.Then -> N4.Execute
data:
  - N1.Location -> N2.Source
  - N1.Rotation -> N2.Rotation
  - N1.XOffset -> N2.Move Value
  - N2.Destination -> N3.Source
  - N1.ZOffset -> N3.Move Value
  - N3.Destination -> N4.Warp Location
notes:
  - "Public pure. Inputs Location (Vector), Rotation (Rotator), XOffset (Float), ZOffset (Float). Output WarpLocation (Vector). Entry and return have an internal exec wire. Calls expose only data pins."
```

```yaml
graph: TraversalComponent.MontageGraph
section: PlayTraversalMontage
purpose: Enter the action state, update world-space warp targets and play the selected montage.
evidence: frame_verified
nodes:
  N1: {type: Custom Event, name: PlayTraversalMontage}
  N2: {type: Get, variable: TraversalActionData}
  N3: {type: Get In State, member: InState, pure: true}
  N4: {type: Set Traversal State, existing: true, inputs: {Target: self}}
  N5: {type: Get, variable: MotionWarpingComponent, existing: true}
  N6: {type: Get, variable: WallTopResult, existing: true}
  N7: {type: Break Hit Result, pure: true}
  N8: {type: Get, variable: WallRotation, existing: true}
  N9: {type: Get Warp 1XOffset, member: Warp1XOffset, pure: true}
  N10: {type: Get Warp 1ZOffset, member: Warp1ZOffset, pure: true}
  N11: {type: Find Warp Location, pure: true}
  N12: {type: Add or Update Warp Target from Location and Rotation, inputs: {Warp Target Name: TopResultWarp}}
  N13: {type: Get Warp 2XOffset, member: Warp2XOffset, pure: true}
  N14: {type: Get Warp 2ZOffset, member: Warp2ZOffset, pure: true}
  N15: {type: Find Warp Location, pure: true}
  N16: {type: Add or Update Warp Target from Location and Rotation, inputs: {Warp Target Name: BalanceWarp}}
  N17: {type: Get, variable: Mesh, existing: true}
  N18: {type: Get Action Montage, member: ActionMontage, pure: true}
  N19: {type: Play Montage, inputs: {Play Rate: 1.0, Starting Position: 0.0, Starting Section: None}}
  N20: {type: Get Out State, member: OutState, pure: true}
  N21: {type: Set Traversal State, existing: true, inputs: {Target: self}}
  N22: {type: Set Traversal Action, inputs: {Target: self, New Traversal Action: Traversal.Action.NoAction}}
  N23: {type: Get, variable: WallDepthResult}
  N24: {type: Break Hit Result}
  N25: {type: Find Warp Location, pure: true}
  N26: {type: Add or Update Warp Target from Location and Rotation, inputs: {Warp Target Name: DepthResultWarp}}
  N27: {type: Get, variable: WallVaultResult}
  N28: {type: Break Hit Result}
  N29: {type: Get Warp 3XOffset, member: Warp3XOffset, pure: true}
  N30: {type: Get Warp 3ZOffset, member: Warp3ZOffset, pure: true}
  N31: {type: Find Warp Location, pure: true}
  N32: {type: Add or Update Warp Target from Location and Rotation, inputs: {Warp Target Name: VaultResultWarp}}
  N33: {type: Set Traversal State, inputs: {Target: self, New Traversal State: Traversal.State.FreeRoam}}
  N34: {type: Set Traversal Action, inputs: {Target: self, New Traversal Action: Traversal.Action.NoAction}}
exec:
  - N1.Then -> N4.Execute
  - N4.Then -> N12.Execute
  - N12.Then -> N16.Execute
  - N16.Then -> N26.Execute
  - N26.Then -> N32.Execute
  - N32.Then -> N19.Execute
  - N19.On Blend Out -> N21.Execute
  - N21.Then -> N22.Execute
  - N19.On Interrupted -> N33.Execute
  - N33.Then -> N34.Execute
data:
  - N2.Traversal Action Data -> N3.Target
  - N3.In State -> N4.New Traversal State
  - N5.Motion Warping Component -> N12.Target
  - N5.Motion Warping Component -> N16.Target
  - N6.Wall Top Result -> N7.Hit
  - N7.Impact Point -> N11.Location
  - N7.Impact Point -> N15.Location
  - N8.Wall Rotation -> N11.Rotation
  - N8.Wall Rotation -> N15.Rotation
  - N8.Wall Rotation -> N12.Target Rotation
  - N8.Wall Rotation -> N16.Target Rotation
  - N2.Traversal Action Data -> N9.Target
  - N2.Traversal Action Data -> N10.Target
  - N9.Warp 1XOffset -> N11.XOffset
  - N10.Warp 1ZOffset -> N11.ZOffset
  - N11.Warp Location -> N12.Target Location
  - N2.Traversal Action Data -> N13.Target
  - N2.Traversal Action Data -> N14.Target
  - N13.Warp 2XOffset -> N15.XOffset
  - N14.Warp 2ZOffset -> N15.ZOffset
  - N15.Warp Location -> N16.Target Location
  - N17.Mesh -> N19.In Skeletal Mesh Component
  - N2.Traversal Action Data -> N18.Target
  - N18.Action Montage -> N19.Montage to Play
  - N2.Traversal Action Data -> N20.Target
  - N20.Out State -> N21.New Traversal State
  - N23.Wall Depth Result -> N24.Hit
  - N24.Impact Point -> N25.Location
  - N8.Wall Rotation -> N25.Rotation
  - N13.Warp 2XOffset -> N25.XOffset
  - N14.Warp 2ZOffset -> N25.ZOffset
  - N25.Warp Location -> N26.Target Location
  - N5.Motion Warping Component -> N26.Target
  - N8.Wall Rotation -> N26.Target Rotation
  - N27.Wall Vault Result -> N28.Hit
  - N28.Impact Point -> N31.Location
  - N8.Wall Rotation -> N31.Rotation
  - N2.Traversal Action Data -> N29.Target
  - N2.Traversal Action Data -> N30.Target
  - N29.Warp 3XOffset -> N31.XOffset
  - N30.Warp 3ZOffset -> N31.ZOffset
  - N31.Warp Location -> N32.Target Location
  - N5.Motion Warping Component -> N32.Target
  - N8.Wall Rotation -> N32.Target Rotation
notes:
  - "[COURSE_LITERAL] Set InState and publish the target transforms before Play Montage. On Blend Out apply OutState, then NoAction. All transforms are world space."
  - "evidence: inferred. Retain BalanceWarp using the top hit plus Warp 2 because the falling and free-hang jump montages still consume it. DepthResultWarp uses the separate depth hit with Warp 2."
  - "[ROBUSTNESS_GUARD] On Interrupted release to FreeRoam and NoAction for ordinary cancellation in the default host. An external exclusive owner uses the release order and stale callback guard in the protocol."
  - "Only play the selected action when all hits needed by its warp windows are blocking. Depth and landing transforms written for other actions have no consumers."
```

The side-specific notify shell can compile before CORE06. Use montage-only root motion and connect the ABP slot when CORE05 installs it. Author the asset rows at displayed precision. Treat ruler-only timestamps as fitting seeds.

## VERIFY

- A. Inspect all 21 target clips for the profile skeleton and root motion flags. Read back all 17 exact dispatch routes and their matching data rows.
- A. Count one non-looping segment per montage. Confirm root motion, slot/notify links, all warp names, and both side payloads wherever AN_AdjustIK is used.
- A. Assert Braced Jump Warp1X is -42, Braced Falling Warp2X is -42, Braced Hop Down/Left/Right Warp1X are -30/-42/-42 and Vault Warp3Z is 3.
- M. Read back each target transform before playback. At normal blend out check the asset OutState and NoAction. Interrupt under the default host and check FreeRoam, collision and movement restoration.
