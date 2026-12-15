<div align="center">

# Pawify

**One pet photo. Four reactions for your agent.**

**English** · [简体中文](README.zh-CN.md) · [Try the gallery](#try-the-gallery) · [Install the skill](#install-the-skill)

</div>

| Meet the cast | Idle | Working | Waiting | Celebrate |
|:---:|:---:|:---:|:---:|:---:|
| <a href="examples/dio/portrait.jpg"><img width="98" alt="Dio · generated portrait" src="examples/dio/portrait.jpg"></a><br><strong>Dio</strong> | <a href="examples/dio/idle.mp4"><img width="144" src="examples/dio/idle.gif" alt="Dio · Idle"></a> | <a href="examples/dio/work.mp4"><img width="144" src="examples/dio/work.gif" alt="Dio · Working"></a> | <a href="examples/dio/waiting.mp4"><img width="144" src="examples/dio/waiting.gif" alt="Dio · Waiting"></a> | <a href="examples/dio/happy.mp4"><img width="144" src="examples/dio/happy.gif" alt="Dio · Celebrate"></a> |
| <a href="examples/golden-retriever/reference.jpg"><img width="98" alt="Golden retriever · reference" src="examples/golden-retriever/reference.jpg"></a><br><strong>Golden retriever</strong> | <a href="examples/golden-retriever/idle.mp4"><img width="144" src="examples/golden-retriever/idle.gif" alt="Golden retriever · Idle"></a> | <a href="examples/golden-retriever/work.mp4"><img width="144" src="examples/golden-retriever/work.gif" alt="Golden retriever · Working"></a> | <a href="examples/golden-retriever/waiting.mp4"><img width="144" src="examples/golden-retriever/waiting.gif" alt="Golden retriever · Waiting"></a> | <a href="examples/golden-retriever/happy.mp4"><img width="144" src="examples/golden-retriever/happy.gif" alt="Golden retriever · Celebrate"></a> |
| <a href="examples/rabbit/reference.jpg"><img width="98" alt="Rabbit · reference" src="examples/rabbit/reference.jpg"></a><br><strong>Rabbit</strong> | <a href="examples/rabbit/idle.mp4"><img width="144" src="examples/rabbit/idle.gif" alt="Rabbit · Idle"></a> | <a href="examples/rabbit/work.mp4"><img width="144" src="examples/rabbit/work.gif" alt="Rabbit · Working"></a> | <a href="examples/rabbit/waiting.mp4"><img width="144" src="examples/rabbit/waiting.gif" alt="Rabbit · Waiting"></a> | <a href="examples/rabbit/happy.mp4"><img width="144" src="examples/rabbit/happy.gif" alt="Rabbit · Celebrate"></a> |
| <a href="examples/red-panda/reference.jpg"><img width="98" alt="Red panda · reference" src="examples/red-panda/reference.jpg"></a><br><strong>Red panda</strong> | <a href="examples/red-panda/idle.mp4"><img width="144" src="examples/red-panda/idle.gif" alt="Red panda · Idle"></a> | <a href="examples/red-panda/work.mp4"><img width="144" src="examples/red-panda/work.gif" alt="Red panda · Working"></a> | <a href="examples/red-panda/waiting.mp4"><img width="144" src="examples/red-panda/waiting.gif" alt="Red panda · Waiting"></a> | <a href="examples/red-panda/happy.mp4"><img width="144" src="examples/red-panda/happy.gif" alt="Red panda · Celebrate"></a> |

Click a loop for the full MP4. The first column shows the source photos, except for Dio, whose original stays private. His thumbnail is a generated portrait. [Photo sources](examples/README.md)

Pawify gives your pet a role in your coding session. Headphones go on while the agent works. A glowing orb means it needs your input. When the task is done, your pet hugs a yellow star.

Generate four silent **five-second MP4s** once, then switch between them instantly in a self-contained HTML player. Playback works offline and needs no GPU.

## Install the skill

Run this in your project with Node.js and npx installed. The installer detects available agents and lets you choose where to install Pawify.

```sh
npx skills install TONiiV/pawify --skill pawify
```

Install for several agents at once by keeping the names you use below. Replace `-p` (current project) with `-g` (all your projects) for a user-wide install. Add `--copy` if Windows restricts symlinks.

```sh
npx skills install TONiiV/pawify --skill pawify -p -a codex claude-code cursor gemini-cli opencode github-copilot -y
```

Start a new session, select `pawify` and attach a photo. Use `$pawify` in Codex or your agent's skill picker or natural language.

> Use Pawify to make four loops of my dog Maple. Keep her white blaze and floppy left ear. Give me the offline player and the four videos.

The installer includes the [skill, scripts and templates](skills/pawify/SKILL.md). Your agent needs local command execution. Without ImageGen, ask for the prompt and supply a finished sheet, or choose [local portraits](#local-portraits). The `./pawify` examples below run from a clone. A standalone skill uses its bundled launcher.

Use one clear photo of one animal. The skill describes the markings, edits the reference with **ImageGen** and inspects a square sheet of four matching portraits. It then runs **Wan 2.2** locally with each portrait as both endpoints, drops the duplicate endpoint and uses **RIFE** to interpolate motion across the loop boundary.

ImageGen uses the host's image service and its usage limits. The CLI provides the [exact prompt](skills/pawify/references/imagegen.txt) and takes the sheet as a file. For a photo that must stay on the device, choose the [local route](#local-portraits) before sharing it with a hosted service.

## Try the gallery

With Python 3.10+ and FFmpeg (including `ffprobe`) on your path, run the following in a POSIX shell. This only packages the included examples.

```sh
git clone https://github.com/TONiiV/pawify.git
cd pawify
./pawify export examples/dio examples/golden-retriever examples/rabbit examples/red-panda --out out/gallery.html
```

Open `out/gallery.html` in your browser. Pick an animal, tap the portrait or use the arrow keys to change states. **Cycle** changes the pose every five seconds. **MP4** saves the active loop. The player respects reduced motion.

## Render on Apple Silicon

Tested on an M4 Mac mini with 24 GB unified memory. The automatic renderer installer targets Apple Silicon macOS. Other GPUs are untested. The example player and export command are independent of Metal.

```sh
brew install uv ffmpeg
./pawify setup
./pawify doctor
./pawify render --sheet examples/golden-retriever/sheet.png --preset preview --name Maple --out out/maple
```

The installer uses a private Python 3.12 environment, a pinned [stable-diffusion.cpp](https://github.com/leejet/stable-diffusion.cpp) build and about **21.3 GB** of model weights. Allow additional room for the runtime, cache and temporary frames. `PAWIFY_HOME` defaults to `~/.local/share/pawify`. Hugging Face model files are linked from the Hub cache, so keep that cache in place.

### Make your own sheet

1. Run `./pawify prompt --identity "a silver tabby with olive eyes and a white chin"`, substituting your pet's markings.
2. Give the printed brief **and the photo** to ImageGen. Save the single square result with an even side length as `sheet.png`. Compare it with the [rabbit sheet](examples/rabbit/sheet.png).
3. Inspect the quadrants before spending time on video. Check the ears, paws, laptop, ball and star. If a portrait needs editing, replace only that square in the keyframe folder.

```sh
./pawify split --sheet sheet.png --out out/check
./pawify render --keyframes out/check --name Mochi --preset detail --warm --out out/mochi
```

A pack contains four PNGs, four H.264 MP4s, `pack.json` with settings and checksums, and a standalone `index.html`. After an interruption during video generation, rerun the same command with `--resume`. Changed inputs or keyframes require a fresh output directory.

| Preset | Square size | Frames per loop | Use |
| --- | ---: | ---: | --- |
| `preview` | 224 px | 96 | The retriever, rabbit and red panda examples |
| `standard` | 256 px | 120 | Default |
| `detail` | 288 px | 144 | Dio, with the optional `--warm` grade |

Dio's four video passes took about 16 minutes in total on the test Mac. Still generation is separate. Expect variation in markings, typing, motion and loop quality. Review the result at its intended display size.

### Local portraits

The optional FLUX.2 [klein] 4B route uses about 7.5 GB more weights. After setup, it can run from a photo without a hosted image service. Use `--cat` only for a cat that needs automatic orientation. Skip that flag for other animals.

```sh
./pawify setup --flux
./pawify doctor --flux
./pawify render --flux-photo cat.jpg --cat --name Mochi --out out/local-mochi
```

## Connect an agent

Call the player from the same page or a same-origin frame when your app receives task events. The player does not monitor a terminal or a chat account.

```js
window.setAgentStatus("idle", "Ready")
window.setAgentStatus("work", "Running tests")
window.setAgentStatus("waiting", "Approve the change?")
window.setAgentStatus("happy", "All tests passed")
```

The label is optional. Unknown keys return `false`. A status call turns off automatic cycling. You can also use the [four MP4s](examples/dio) directly in a native app.
