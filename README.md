# The Game

Standalone first-person zombie-survival game. This repository is intentionally independent of Jarvis; Jarvis is not used to author or operate this game.

## Current development focus

The first art milestone is a single inspectable, rigged zombie character built and exported through Blender. No generated character is integrated into gameplay until its source Blender project, textured GLB, animation/rig validation, and close-up review renders are available.

## Reference

The Project Zomboid Community Rig by Paddlefruit is being evaluated as a technical reference for humanoid rigging and animation workflows. It is not a finished zombie model. Any reuse of its files must preserve the upstream GPL-3.0 license and attribution; this project will not silently copy its assets.

## Quality gate

A model is not considered delivered merely because Blender exits successfully. The pipeline must publish:
- Blender source file
- textured GLB export
- front, side, and three-quarter close-up renders
- a machine-readable validation report covering armature, deform weights, materials, UVs, and export presence

The first deliverable is one character. Variants and gameplay integration come only after visual review.
