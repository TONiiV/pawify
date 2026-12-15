---
name: pawify
description: Turn one pet or animal photo into a four-state animated agent avatar with ImageGen portraits, local Wan video, RIFE interpolation and a standalone HTML player. Use when asked for a pet that reacts to task status, looping pet animations, Pawify, 宠物动态头像, 打字小猫, or 四状态宠物头像. Also use to package existing Pawify MP4 loops.
---

# Pawify

Work in a private output directory. Locate this SKILL.md using the active
agent's skill location, including when installed via symlink. Resolve `S`
relative to this file. In a POSIX shell set `S` to the absolute path of
`scripts/pawify`. On Windows use `scripts/pawify.cmd` and replace every
`"$S"` invocation below with `& $S` in PowerShell. For example, run
`& $S doctor` with the full path stored in `$S`. The skill needs no repository checkout.
If local commands are unavailable, give the user the brief and the commands
for the remaining steps. Keep user photos, generated media and weights
outside the skill installation.
Never reuse the demo clips as a result for a new animal.

## Choose the input

- For one pet photo, use ImageGen by default. If a local-only workflow is
  requested, skip hosted image tools and use the FLUX option below.
- For an existing 2×2 sheet or four named PNGs, skip still generation.
- For a pack of MP4s, go straight to export. For a request limited to
  portraits, deliver the inspected PNGs and stop before model setup.
- If the animal is ambiguous or the reference is missing, ask for the target
  animal or photo. Otherwise infer a short description from visible features.
  Keep a supplied name. Use “Pawify” when the name is unknown.

Before generating any portraits, including local FLUX, inspect the photo
with the host's vision capability if permitted. Automatically write one short
English noun phrase naming the species first, followed by visible traits
such as ear shape, muzzle, eyes and coat markings. Avoid guessing breeds.
For example, "a brown otter with small rounded ears and a pale whiskered muzzle".
Pass that same phrase as `--identity` to both `prompt` and `render`, replacing
the example below. For supplied panels inspect the animal in the panels.
If the photo must stay on device, use only local vision or the user's
description. With local Ollama and gemma3:4b installed, `--auto-identity`
can replace `--identity` on a FLUX photo. Never upload a local-only photo.

## Make four matching portraits

1. Run `"$S" prompt --identity "a silver tabby with olive eyes and a white chin"`
   with the actual description. The template is in [references/imagegen.txt](references/imagegen.txt).
2. If the host exposes ImageGen, use its image editing tool with the photo
   as reference. Otherwise provide the filled brief for external generation
   or offer local FLUX. If the agent cannot inspect images, use the user's
   description and label any visual checks as unverified. Supply the
   entire printed brief. Request one opaque square image. Save the returned file as `sheet.png` in the private job directory.
   The CLI prints the prompt and has no hosted API client.
3. Run `"$S" split --sheet sheet.png --out check` with a fresh directory.
   Inspect all four outputs. The top row is `idle` (front portrait) and
   `work` (headphones, laptop, paws on keys). The bottom row is `waiting`
   (blue orb) and `happy` (yellow star). Check identity, extra limbs, ear
   tips, props, a clean black backdrop and no grid line or panel spill.
   For a poor panel, regenerate that square with the photo and best portrait
   as references. Put the four corrected square PNGs in a new directory
   and use `--keyframes DIRECTORY` in place of `--sheet sheet.png`.
   Keep the file names `idle.png`, `work.png`, `waiting.png` and `happy.png`.

## Render locally

Use Python 3.10+, FFmpeg with libx264, ffprobe and the supplied launcher.
Run `"$S" doctor` first. Setup requires uv and curl. On Apple Silicon
macOS it also needs unzip. On Windows x64 check `nvidia-smi` first. The
installer includes CUDA 12 libraries and targets CUDA0 with a 6 GiB budget.
Use `preview` for an 8 GB NVIDIA laptop. Only the sheet-to-video route
has been tested on Windows. Explain the download size before a fresh install.
`"$S" setup` installs the runtime and about 21.3 GB of models. Respect the
user's network and storage constraints. Use `PAWIFY_HOME` consistently
when changing the default location under `~/.local/share/pawify`.

Run one render at a time. Expect minutes per pack. Choose `standard` normally,
`preview` for drafts, or `detail --warm` for the Dio look.

```sh
"$S" render --sheet sheet.png --identity "a silver tabby with olive eyes and a white chin" --name "Dio" --preset detail --warm --out pack
```

For offline portraits after setup, use `"$S" doctor --flux` and, if needed,
`"$S" setup --flux` (about 7.5 GB extra). Run
`"$S" render --flux-photo photo.jpg --identity "a silver tabby with olive eyes and a white chin" --name "Dio" --out pack`.
Add `--cat` for a rotated cat reference only. Props and markings may drift.
Use the same command plus `--resume` after an interrupted render with a
completed keyframe stage. Use fresh output paths when inputs change.

## Verify and deliver

Inspect frames at the beginning, middle and loop boundary of each MP4.
Check for identity drift, frozen poses, flicker, bad paws and visible cuts.
Run `"$S" export pack --name "Dio" --out demo.html` to validate and bundle
an existing pack, or export several folders to one switchable gallery
without `--name`. The renderer already creates `pack/index.html`.

Return the offline player and the four five-second MP4 paths. Mention the
still source, visual defects and any missing steps. Expose the exact state
keys to developers via `window.setAgentStatus("work", "Running tests")`.
A host integration must send those events. Do not publish a private photo
or its derivatives without the user's direction.
