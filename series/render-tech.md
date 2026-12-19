# 3D rough: the techniques we use (and why)

Our 3D roughs are built on Codex's kit (`codex/over-the-counter`). We keep its look: Kim's drawings projected onto the faces, graphite folds and hatching on the clothes, paper tones and a warm grade. Underneath, we replace what it was missing. Kit2 lives in `episodes/ep01-good-chair/kit2/`.

Status: **in** = in kit2 now, **partial** = some of it, **next** = planned, **no** = deliberately skipped (and why).

Speed: about 1.5 s per frame on this server's CPU (Blender's EEVEE was 15 s, Cycles 27 s).

## Lighting
| Term | What it means | Status |
|---|---|---|
| Key / fill / rim (three-point lighting) | A main light, a soft light that lifts the shadows, and a back light that separates people from the set | in: a key with real shadows, a hemisphere fill, and a fresnel rim |
| Global illumination (GI), bounce light | Light that bounces off the floor and walls and tints what's nearby | in, approximated: a hemisphere of sky colour above and floor-bounce colour below (true path tracing is ~27 s/frame on our CPU) |
| Shadow mapping (PCF soft shadows) | The scene is rendered from the light; any pixel the light can't see is in shadow, with edges softened | in |
| Contact shadows | Thin dark shadows where things touch: feet on the floor, a body on a chair | in, from the shadow map + SSAO together |
| Ambient occlusion (SSAO) | Darkening in creases and corners, which makes things look like they sit together | in, screen space from the depth buffer |
| Image-based lighting (IBL / HDRI) | Lighting from a 360° photo | no: our sets are stylised, so a painted sky/hemisphere fits better |
| Volumetrics / god rays | Light visible in the air (window shafts) | next (Codex's raymarch can be ported) |
| Bloom, vignette, film grain, colour grade | Highlights glowing, darker corners, grain, a warm 1970s or paper grade | in |

## Surfaces
| Term | What it means | Status |
|---|---|---|
| NPR / toon shading | Non-photoreal shading in a few bands, like a drawing | in: Codex's two-band ramp + graphite |
| Hatching / cross-hatching | Pencil strokes that get denser in shadow | in, driven by the real light, not painted on |
| Ink lines (outline, crease lines) | Lines from depth and normal edges | in |
| PBR (albedo, roughness, specular, fresnel) | Physically based material settings | partial: roughness/specular per material for the floor, glass and chrome |
| Projection mapping | A drawing projected onto 3D, like Kim's faces | in (from Codex); side characters get pencil faces drawn in the same style |

## Reflections and refraction
| Term | What it means | Status |
|---|---|---|
| Planar reflections | The scene drawn again upside down for a shiny floor | in: barbershop tiles, studio floor, chrome and glass, with fresnel |
| Screen-space reflections (SSR) | Reflections taken from what is already on screen | no: planar is cleaner for floors |
| Refraction (IOR) | Light bending through glass, water or the sweets jar | next |
| Fresnel | Surfaces reflect more at grazing angles | in |

## Motion, weight and physics
| Term | What it means | Status |
|---|---|---|
| Skeleton + forward kinematics (FK) | Joints rotated from a pose | in |
| Inverse kinematics (IK), two-bone solve | Put the hand or foot where it must go and solve the elbow or knee | in (hands to props, feet to floor) |
| Foot locking / foot planting | A foot on the ground doesn't slide | in: each foot is planted for half its cycle, then swings to the next plant |
| Mocap retargeting | Real captured motion mapped onto our characters | next: walks are a procedural planted gait for now; Codex's CMU walk can replace it |
| Centre of mass, weight shift | The hips move over the standing foot; sitting down has weight | in |
| Secondary motion, overlap / follow-through, spring bones | Locs, hood strings and the cape lag and settle | in for locs (a damped spring on head motion); next for strings and the cape |
| Squash and stretch, anticipation | Cartoon principles for readable motion | light touch on sit-downs and the sign fall |
| Collision / hitboxes / proxies | Simple shapes (capsules, boxes) that stop things passing through each other | partial: seats, feet and hands are solved to contact (IK to seat height, floor and props); a general capsule solver is next |
| Rigid body | Objects that fall and bounce | next (no fall in draft 10) |
| Cloth simulation | Real fabric | no: graphite folds sell it, and a sim is hours per shot on CPU |

## Camera and tracking
| Term | What it means | Status |
|---|---|---|
| Look-at / aim constraints, gaze tracking | Heads and bodies turn toward whoever is talking, with damping | in: critically damped springs, head 78% / torso 22% |
| Camera tracking / follow cam | The camera follows a walking character | partial: close-ups are re-aimed at the head every frame; moving follow-cams are next |
| Depth of field (DOF), rack focus | Background blur; focus moves between speakers | in |
| Motion blur | Blur on fast moves | next |
| Occlusion, z-buffer, near-plane clipping | Correct front/back ordering, no holes when the camera is close | in: one z-buffer for everything, so desks and props occlude properly (Codex painted them on top); near-plane clipping is next |
| Anti-aliasing (supersampling) | No jagged edges | in (Codex had none) |
