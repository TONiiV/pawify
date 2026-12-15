<div align="center">

# Pawify

**Turn one pet photo into an animated avatar for your coding agent.**

**English** · [简体中文](README.zh-CN.md) · [Install](#install) · [Gallery](#gallery) · [Local rendering](#local-rendering) · [Integration](#integration)

| Idle | Working | Waiting | Celebrate |
|:---:|:---:|:---:|:---:|
| <a href="examples/dio/idle.mp4"><img width="184" src="examples/dio/idle.gif" alt="Dio · Idle"></a> | <a href="examples/dio/work.mp4"><img width="184" src="examples/dio/work.gif" alt="Dio · Working"></a> | <a href="examples/dio/waiting.mp4"><img width="184" src="examples/dio/waiting.gif" alt="Dio · Waiting"></a> | <a href="examples/dio/happy.mp4"><img width="184" src="examples/dio/happy.gif" alt="Dio · Celebrate"></a> |

*Meet Dio. He types while your agent works, watches the orb when it needs you, and hugs a star when the job is done.*

</div>

Pawify makes **four 5-second MP4 loops** and an **offline HTML player**. Switch poses by hand or connect your app's task events. Playback needs no GPU.

## Install

With Node.js installed, run this in your project and choose your agent.

```sh
npx skills install TONiiV/pawify --skill pawify
```

Open a new session, attach a clear photo of one pet and try this prompt.

> Use Pawify to make an avatar of my dog Maple. Keep her white blaze and floppy left ear. Give me the four loops and the offline player.

<details>
<summary><strong>Codex, Claude Code, Cursor, Gemini CLI, OpenCode and GitHub Copilot</strong></summary>

Keep the agents you use. This example installs the skill for all six in the current project.

```sh
npx skills install TONiiV/pawify --skill pawify -p -a codex claude-code cursor gemini-cli opencode github-copilot -y
```

- Replace `-p` with `-g` for a personal install. Add `--copy` if Windows restricts symlinks.
- In Codex, invoke `$pawify`. In Claude Code, use `/pawify`. In other agents, select Pawify from the skills menu or mention it in your request.
- Run `npx skills list` to check the installation. Gemini CLI skips project skills in untrusted folders. For a personal Gemini install use `-g -a gemini-cli`.

The [standalone skill](skills/pawify/SKILL.md) includes scripts and templates. Your agent needs local command execution to render videos. Model downloads are separate.

</details>

**Before sharing a photo** · The default workflow uses your agent's ImageGen service for portraits. If your agent lacks ImageGen, supply a [four-panel sheet](examples/rabbit/sheet.png). To keep the photo on your device, use [local portraits](#local-portraits) without uploading it to chat.

## Gallery

Click any animation for its full MP4. The first column shows each source photo. Dio's original stays private.

| Photo | Idle | Working | Waiting | Celebrate |
|:---:|:---:|:---:|:---:|:---:|
| <a href="examples/golden-retriever/reference.jpg"><img width="98" alt="Golden retriever · reference" src="examples/golden-retriever/reference.jpg"></a><br><strong>Golden retriever</strong> | <a href="examples/golden-retriever/idle.mp4"><img width="144" src="examples/golden-retriever/idle.gif" alt="Golden retriever · Idle"></a> | <a href="examples/golden-retriever/work.mp4"><img width="144" src="examples/golden-retriever/work.gif" alt="Golden retriever · Working"></a> | <a href="examples/golden-retriever/waiting.mp4"><img width="144" src="examples/golden-retriever/waiting.gif" alt="Golden retriever · Waiting"></a> | <a href="examples/golden-retriever/happy.mp4"><img width="144" src="examples/golden-retriever/happy.gif" alt="Golden retriever · Celebrate"></a> |
| <a href="examples/rabbit/reference.jpg"><img width="98" alt="Rabbit · reference" src="examples/rabbit/reference.jpg"></a><br><strong>Rabbit</strong> | <a href="examples/rabbit/idle.mp4"><img width="144" src="examples/rabbit/idle.gif" alt="Rabbit · Idle"></a> | <a href="examples/rabbit/work.mp4"><img width="144" src="examples/rabbit/work.gif" alt="Rabbit · Working"></a> | <a href="examples/rabbit/waiting.mp4"><img width="144" src="examples/rabbit/waiting.gif" alt="Rabbit · Waiting"></a> | <a href="examples/rabbit/happy.mp4"><img width="144" src="examples/rabbit/happy.gif" alt="Rabbit · Celebrate"></a> |
| <a href="examples/red-panda/reference.jpg"><img width="98" alt="Red panda · reference" src="examples/red-panda/reference.jpg"></a><br><strong>Red panda</strong> | <a href="examples/red-panda/idle.mp4"><img width="144" src="examples/red-panda/idle.gif" alt="Red panda · Idle"></a> | <a href="examples/red-panda/work.mp4"><img width="144" src="examples/red-panda/work.gif" alt="Red panda · Working"></a> | <a href="examples/red-panda/waiting.mp4"><img width="144" src="examples/red-panda/waiting.gif" alt="Red panda · Waiting"></a> | <a href="examples/red-panda/happy.mp4"><img width="144" src="examples/red-panda/happy.gif" alt="Red panda · Celebrate"></a> |

[Photo sources and prompts](examples/README.md) · [Golden retriever sheet](examples/golden-retriever/sheet.png) · [Rabbit sheet](examples/rabbit/sheet.png) · [Red panda sheet](examples/red-panda/sheet.png)

### Try the player without models

With Python 3.10+ and FFmpeg including ffprobe, bundle all 16 clips into one file. In Windows PowerShell, replace `./pawify` with `.\pawify.cmd`.

```sh
git clone https://github.com/TONiiV/pawify.git
cd pawify
./pawify export examples/dio examples/golden-retriever examples/rabbit examples/red-panda --out out/gallery.html
```

Open `out/gallery.html` in a browser. Choose an animal and tap the portrait or use the arrow keys. **Cycle** changes poses every five seconds. **MP4** saves the current loop.

## Local rendering

ImageGen creates four matching portraits. Wan 2.2 uses each portrait as both endpoints of a video. RIFE adds intermediate frames, including across the loop boundary.

The first setup downloads about **21.3 GB** of weights. Leave extra space for the runtime, cache and temporary frames. The examples below run from the cloned repository.

### Windows x64 + NVIDIA

Install uv, FFmpeg with ffprobe, and a compatible NVIDIA driver. Check that `nvidia-smi` works in PowerShell. Setup downloads the CUDA 12 engine and runtime. Use `.\pawify.cmd` wherever the other examples show `./pawify`.

```powershell
.\pawify.cmd setup
.\pawify.cmd doctor
.\pawify.cmd render --sheet examples/golden-retriever/sheet.png --preset preview --name Maple --out out/maple
```

Tested twice on an RTX 3000 Ada Laptop GPU (8 GB) with a 6 GiB VRAM budget. All four preview clips rendered. The idle head turn showed brief facial distortion. The optional FLUX portrait stage is untested on Windows.

To use another drive, set `$env:PAWIFY_HOME = "D:\Pawify"` before setup and keep the same setting for later commands. The Windows launcher keeps its default model cache under that folder. Existing Hugging Face cache settings take precedence and cross-drive copies can require extra space.

### Apple Silicon

```sh
brew install uv ffmpeg
./pawify setup
./pawify doctor
./pawify render --sheet examples/golden-retriever/sheet.png --preset preview --name Maple --out out/maple
```

Open `out/maple/index.html`. The folder also contains four PNGs, four H.264 MP4s and a `pack.json` with settings and checksums.

<details>
<summary><strong>Make a sheet from your own photo</strong></summary>

1. Run `./pawify prompt --identity "a silver tabby with olive eyes and a white chin"` using your pet's markings.
2. Give the [printed brief](skills/pawify/references/imagegen.txt) and photo to ImageGen. Save the square result as `sheet.png` with an even side length.
3. Split the sheet. Check ears, paws and props in each PNG and replace any panel that needs correction before rendering.

```sh
./pawify split --sheet sheet.png --out out/check
./pawify render --keyframes out/check --identity "a silver tabby with olive eyes and a white chin" --name Mochi --preset detail --warm --out out/mochi
```

</details>

<details>
<summary><strong>Quality, timing and interrupted renders</strong></summary>

| Preset | Square size | Frames per loop | Use |
| --- | ---: | ---: | --- |
| `preview` | 224 px | 96 | The retriever, rabbit and red panda examples |
| `standard` | 256 px | 120 | Default |
| `detail` | 288 px | 144 | Dio, with the optional `--warm` grade |

Dio's four video passes took about 16 minutes on an M4 Mac mini with 24 GB of unified memory, excluding portraits. Results vary with the photo and seed.

To finish missing videos, repeat the same command with `--resume`. Use a new directory when the inputs change. Set `PAWIFY_HOME` to change the runtime location. Keep the Hugging Face cache in place when model files link to it.

</details>

### Local portraits

After setup, FLUX.2 [klein] 4B can create portraits offline. It needs about **7.5 GB** of additional weights. Add `--cat` only to correct the orientation of a cat photo.

```sh
./pawify setup --flux
./pawify doctor --flux
./pawify render --flux-photo otter.jpg --identity "a brown otter with small round ears and a pale whiskered muzzle" --out out/otter
```

A vision-capable agent reads the photo and carries the same species and markings through all four portraits and videos. On the command line, use `--identity` as above or replace it and its value with `--auto-identity` to use a running local Ollama with `gemma3:4b` installed. Automatic recognition is optional and can misidentify the animal. With neither flag, the CLI uses generic prompts.

`pack.json` stores the description and prompts. `--resume` reuses them without calling Ollama again.

## Integration

Call the player from the same page or a same-origin frame when your app receives a task event. Pawify does not monitor your terminal or chat.

```js
window.setAgentStatus("idle", "Ready")
window.setAgentStatus("work", "Running tests")
window.setAgentStatus("waiting", "Approve the change?")
window.setAgentStatus("happy", "All tests passed")
```

The label is optional. Unknown keys return `false`. A status call turns off automatic cycling. You can also use the [four MP4s](examples/dio) directly in a native app.
