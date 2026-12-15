<div align="center">

# Pawify

**用一张宠物照，给你的编程助手做一个会动的头像。**

[English](README.md) · **简体中文** · [安装](#安装) · [案例](#案例) · [本地生成](#本地生成) · [接入助手](#接入助手)

| 待机 | 工作 | 等待 | 庆祝 |
|:---:|:---:|:---:|:---:|
| <a href="examples/dio/idle.mp4"><img width="184" src="examples/dio/idle.gif" alt="Dio · 待机"></a> | <a href="examples/dio/work.mp4"><img width="184" src="examples/dio/work.gif" alt="Dio · 工作"></a> | <a href="examples/dio/waiting.mp4"><img width="184" src="examples/dio/waiting.gif" alt="Dio · 等待"></a> | <a href="examples/dio/happy.mp4"><img width="184" src="examples/dio/happy.gif" alt="Dio · 庆祝"></a> |

*这是 Dio。助手干活时它戴上耳机打字，等你回复时盯着水晶球，任务完成就抱住星星。*

</div>

每套头像包含 **4 段 5 秒循环视频**和一个**离线 HTML 播放器**。你可以手动切换动作，也可以让应用根据任务状态切换。播放无需显卡推理。

## 安装

装好 Node.js 后，在你的项目目录中运行这条命令，选择常用的编程助手。

```sh
npx skills install TONiiV/pawify --skill pawify
```

新开会话，附上一张能看清宠物脸和毛色的单宠照，试试这样说。

> 用 Pawify 给我的金毛做一套动态头像。保留额头的白毛和耷拉的左耳，给我四段视频和离线播放器。

<details>
<summary><strong>Codex、Claude Code、Cursor、Gemini CLI、OpenCode 和 GitHub Copilot</strong></summary>

这条命令会给当前项目的六种助手安装技能。只需保留你使用的助手名称。

```sh
npx skills install TONiiV/pawify --skill pawify -p -a codex claude-code cursor gemini-cli opencode github-copilot -y
```

- 把 `-p` 换成 `-g` 即可跨项目使用。Windows 限制创建符号链接时，加上 `--copy`。
- 在 Codex 中输入 `$pawify`，在 Claude Code 中输入 `/pawify`。其他助手可以从技能菜单选择，或在请求里写明使用 Pawify。
- 用 `npx skills list` 检查安装位置。Gemini CLI 会跳过未信任目录中的项目技能，可以用 `-g -a gemini-cli` 安装到个人目录。

[独立技能](skills/pawify/SKILL.md)包含脚本和模板。助手需要能运行本地命令才能生成视频，模型另行下载。

</details>

**上传前请注意** · 默认流程通过助手的 ImageGen 服务制作肖像。如果助手没有 ImageGen，可以直接提供[四格图](examples/rabbit/sheet.png)。如果原照不能离开设备，请用[全本地出图](#全本地出图)，不要把照片传到聊天里。

## 案例

点击动图可查看完整 MP4。第一列是每只动物的参考照。Dio 的原照未公开。

| 参考照 | 待机 | 工作 | 等待 | 庆祝 |
|:---:|:---:|:---:|:---:|:---:|
| <a href="examples/golden-retriever/reference.jpg"><img width="98" alt="金毛 · 参考照" src="examples/golden-retriever/reference.jpg"></a><br><strong>金毛</strong> | <a href="examples/golden-retriever/idle.mp4"><img width="144" src="examples/golden-retriever/idle.gif" alt="金毛 · 待机"></a> | <a href="examples/golden-retriever/work.mp4"><img width="144" src="examples/golden-retriever/work.gif" alt="金毛 · 工作"></a> | <a href="examples/golden-retriever/waiting.mp4"><img width="144" src="examples/golden-retriever/waiting.gif" alt="金毛 · 等待"></a> | <a href="examples/golden-retriever/happy.mp4"><img width="144" src="examples/golden-retriever/happy.gif" alt="金毛 · 庆祝"></a> |
| <a href="examples/rabbit/reference.jpg"><img width="98" alt="兔子 · 参考照" src="examples/rabbit/reference.jpg"></a><br><strong>兔子</strong> | <a href="examples/rabbit/idle.mp4"><img width="144" src="examples/rabbit/idle.gif" alt="兔子 · 待机"></a> | <a href="examples/rabbit/work.mp4"><img width="144" src="examples/rabbit/work.gif" alt="兔子 · 工作"></a> | <a href="examples/rabbit/waiting.mp4"><img width="144" src="examples/rabbit/waiting.gif" alt="兔子 · 等待"></a> | <a href="examples/rabbit/happy.mp4"><img width="144" src="examples/rabbit/happy.gif" alt="兔子 · 庆祝"></a> |
| <a href="examples/red-panda/reference.jpg"><img width="98" alt="小熊猫 · 参考照" src="examples/red-panda/reference.jpg"></a><br><strong>小熊猫</strong> | <a href="examples/red-panda/idle.mp4"><img width="144" src="examples/red-panda/idle.gif" alt="小熊猫 · 待机"></a> | <a href="examples/red-panda/work.mp4"><img width="144" src="examples/red-panda/work.gif" alt="小熊猫 · 工作"></a> | <a href="examples/red-panda/waiting.mp4"><img width="144" src="examples/red-panda/waiting.gif" alt="小熊猫 · 等待"></a> | <a href="examples/red-panda/happy.mp4"><img width="144" src="examples/red-panda/happy.gif" alt="小熊猫 · 庆祝"></a> |

[照片出处与提示词](examples/README.md) · [金毛四格图](examples/golden-retriever/sheet.png) · [兔子四格图](examples/rabbit/sheet.png) · [小熊猫四格图](examples/red-panda/sheet.png)

### 不下载模型，先试播放器

准备 Python 3.10+ 和带有 ffprobe 的 FFmpeg，即可把 16 段成片打包成一个文件。Windows PowerShell 请把 `./pawify` 换成 `.\pawify.cmd`。

```sh
git clone https://github.com/TONiiV/pawify.git
cd pawify
./pawify export examples/dio examples/golden-retriever examples/rabbit examples/red-panda --out out/gallery.html
```

用浏览器打开 `out/gallery.html`，选一只动物，点头像或按方向键切换动作。**Cycle** 每五秒切换一次，**MP4** 保存当前片段。

## 本地生成

ImageGen 先制作四张外观一致的肖像。Wan 2.2 用同一张肖像约束每段视频的首尾，再由 RIFE 补帧，连最后一帧到第一帧之间也会补。

首次安装会下载约 **21.3 GB** 模型，请为运行环境、缓存和临时帧预留额外空间。下面的命令在克隆后的仓库根目录执行。

### Windows x64 + NVIDIA

安装 uv、带有 ffprobe 的 FFmpeg 和兼容的 NVIDIA 驱动。在 PowerShell 中确认 `nvidia-smi` 可用。安装器会下载 CUDA 12 引擎和运行库。其他示例里的 `./pawify` 在 PowerShell 中写成 `.\pawify.cmd`。

```powershell
.\pawify.cmd setup
.\pawify.cmd doctor
.\pawify.cmd render --sheet examples/golden-retriever/sheet.png --preset preview --name Maple --out out/maple
```

在 RTX 3000 Ada Laptop（8 GB）上以 6 GiB 显存预算实测两轮，四个状态都能生成。待机转头时出现过短暂的面部变形。Windows 上尚未验证可选的 FLUX 出图步骤。

如需换盘，安装前设置 `$env:PAWIFY_HOME = "D:\Pawify"`，后续命令保持相同设置。Windows 启动器默认把模型缓存放在这个目录下。已有的 Hugging Face 缓存配置优先，跨盘复制可能需要额外空间。

### Apple Silicon

```sh
brew install uv ffmpeg
./pawify setup
./pawify doctor
./pawify render --sheet examples/golden-retriever/sheet.png --preset preview --name Maple --out out/maple
```

打开 `out/maple/index.html` 即可播放。同一目录中还有四张 PNG、四段 H.264 MP4 和记录设置与校验值的 `pack.json`。

<details>
<summary><strong>用自己的照片制作四格图</strong></summary>

1. 运行 `./pawify prompt --identity "a silver tabby with olive eyes and a white chin"`，把引号里的内容换成宠物特征。
2. 把[提示词](skills/pawify/references/imagegen.txt)和照片一起交给 ImageGen。将生成的偶数边长正方形四格图保存为 `sheet.png`。
3. 用第一条命令拆图，检查耳朵、爪子和道具。需要重做的格子可以替换同名 PNG，再执行第二条命令生成视频。

```sh
./pawify split --sheet sheet.png --out out/check
./pawify render --keyframes out/check --identity "a silver tabby with olive eyes and a white chin" --name Mochi --preset detail --warm --out out/mochi
```

</details>

<details>
<summary><strong>画质、耗时和断点续跑</strong></summary>

| 预设 | 边长 | 每段帧数 | 示例 |
| --- | ---: | ---: | --- |
| `preview` | 224 px | 96 | 金毛、兔子和小熊猫 |
| `standard` | 256 px | 120 | 默认 |
| `detail` | 288 px | 144 | Dio，另加 `--warm` 暖色调 |

Dio 的四段视频在 24 GB 统一内存的 M4 Mac mini 上共耗时约 16 分钟，肖像生成时间另计。实际效果会随照片和随机种子变化。

生成视频中断后，在原命令后加 `--resume` 可补齐缺失的片段。改动输入时请换一个输出目录。用 `PAWIFY_HOME` 可以更改运行环境的位置。模型文件如果链接到了 Hugging Face 缓存，请保留相应缓存。

</details>

### 全本地出图

FLUX.2 [klein] 4B 安装后可离线生成肖像，需要额外约 **7.5 GB** 权重。只有需要校正猫脸朝向时才加 `--cat`。

```sh
./pawify setup --flux
./pawify doctor --flux
./pawify render --flux-photo otter.jpg --identity "a brown otter with small round ears and a pale whiskered muzzle" --out out/otter
```

支持看图的助手会自动识别物种和外貌，让四张定妆照和四段视频沿用同一份描述。直接使用命令行时，可以像上面那样填写 `--identity`，也可以把这个参数和描述一起换成 `--auto-identity`，让本机正在运行的 Ollama 用已安装的 `gemma3:4b` 识图。自动识别可能出错。两项都不传时，命令行沿用通用提示词。

`pack.json` 会保存描述和提示词。`--resume` 会复用它们，无需再次调用 Ollama。

## 接入助手

应用收到任务事件后，可以在同一页面或同源的播放器窗口中调用下面的接口。Pawify 本身不会监听你的终端或聊天。

```js
window.setAgentStatus("idle", "已就绪")
window.setAgentStatus("work", "正在跑测试")
window.setAgentStatus("waiting", "等你确认改动")
window.setAgentStatus("happy", "测试全部通过")
```

第二个参数可以省略。未知状态返回 `false`，有效状态会关闭自动轮播。原生应用也能直接使用[四段 MP4](examples/dio)。
