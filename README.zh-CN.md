<div align="center">

# Pawify

**一张宠物照，让你的编程助手有四种表情。**

[English](README.md) · **简体中文** · [试玩四只动物](#试玩四只动物) · [安装技能](#安装技能)

</div>

| 角色 | 待机 | 工作 | 等待 | 庆祝 |
|:---:|:---:|:---:|:---:|:---:|
| <a href="examples/dio/portrait.jpg"><img width="98" alt="Dio · 生成肖像" src="examples/dio/portrait.jpg"></a><br><strong>Dio</strong> | <a href="examples/dio/idle.mp4"><img width="144" src="examples/dio/idle.gif" alt="Dio · 待机"></a> | <a href="examples/dio/work.mp4"><img width="144" src="examples/dio/work.gif" alt="Dio · 工作"></a> | <a href="examples/dio/waiting.mp4"><img width="144" src="examples/dio/waiting.gif" alt="Dio · 等待"></a> | <a href="examples/dio/happy.mp4"><img width="144" src="examples/dio/happy.gif" alt="Dio · 庆祝"></a> |
| <a href="examples/golden-retriever/reference.jpg"><img width="98" alt="金毛 · 参考照" src="examples/golden-retriever/reference.jpg"></a><br><strong>金毛</strong> | <a href="examples/golden-retriever/idle.mp4"><img width="144" src="examples/golden-retriever/idle.gif" alt="金毛 · 待机"></a> | <a href="examples/golden-retriever/work.mp4"><img width="144" src="examples/golden-retriever/work.gif" alt="金毛 · 工作"></a> | <a href="examples/golden-retriever/waiting.mp4"><img width="144" src="examples/golden-retriever/waiting.gif" alt="金毛 · 等待"></a> | <a href="examples/golden-retriever/happy.mp4"><img width="144" src="examples/golden-retriever/happy.gif" alt="金毛 · 庆祝"></a> |
| <a href="examples/rabbit/reference.jpg"><img width="98" alt="兔子 · 参考照" src="examples/rabbit/reference.jpg"></a><br><strong>兔子</strong> | <a href="examples/rabbit/idle.mp4"><img width="144" src="examples/rabbit/idle.gif" alt="兔子 · 待机"></a> | <a href="examples/rabbit/work.mp4"><img width="144" src="examples/rabbit/work.gif" alt="兔子 · 工作"></a> | <a href="examples/rabbit/waiting.mp4"><img width="144" src="examples/rabbit/waiting.gif" alt="兔子 · 等待"></a> | <a href="examples/rabbit/happy.mp4"><img width="144" src="examples/rabbit/happy.gif" alt="兔子 · 庆祝"></a> |
| <a href="examples/red-panda/reference.jpg"><img width="98" alt="小熊猫 · 参考照" src="examples/red-panda/reference.jpg"></a><br><strong>小熊猫</strong> | <a href="examples/red-panda/idle.mp4"><img width="144" src="examples/red-panda/idle.gif" alt="小熊猫 · 待机"></a> | <a href="examples/red-panda/work.mp4"><img width="144" src="examples/red-panda/work.gif" alt="小熊猫 · 工作"></a> | <a href="examples/red-panda/waiting.mp4"><img width="144" src="examples/red-panda/waiting.gif" alt="小熊猫 · 等待"></a> | <a href="examples/red-panda/happy.mp4"><img width="144" src="examples/red-panda/happy.gif" alt="小熊猫 · 庆祝"></a> |

点击动图可查看完整 MP4。第一列是参考照，Dio 这一行用生成的肖像代替私人原照。[参考照出处](examples/README.md)

助手开始干活，宠物就戴上耳机打字。它低头盯着蓝色水晶球时，轮到你回复了。任务完成，它会抱住一颗黄色星星。

每套头像包含 **4 段 5 秒无声循环视频** 和一个独立的 HTML 播放器。生成一次就能反复切换，离线播放时无需运行模型。

## 安装技能

在项目目录中用 Node.js 自带的 `npx` 安装。安装器会识别可用的助手，也可以手动选择。

```sh
npx skills install TONiiV/pawify --skill pawify
```

要给多个助手一次安装，使用下面的命令。保留你需要的助手名称即可。`-p` 仅安装到当前项目，换成 `-g` 可供当前用户的所有项目使用。Windows 上如果无法创建符号链接，可加 `--copy`。

```sh
npx skills install TONiiV/pawify --skill pawify -p -a codex claude-code cursor gemini-cli opencode github-copilot -y
```

新开会话，选择 `pawify` 技能并附上照片。在 Codex 中可以用 `$pawify`，其他助手可用技能菜单或直接描述任务。

> 用 Pawify 给我的金毛做四个状态。保留额头的白毛和耷拉的左耳，给我可以离线打开的播放器和四段视频。

安装只包含[技能、脚本和模板](skills/pawify/SKILL.md)。助手需要有运行本地命令的权限。如果没有 ImageGen，可以让助手输出提示词，再交回一张四格图，或选用[全本地流程](#全本地流程)。下文的 `./pawify` 命令在仓库根目录执行，独立安装时由助手调用技能目录下的启动脚本。

最好选一张只拍了一只动物、能看清脸和毛色的照片。技能默认用 **ImageGen** 做四格定妆照，检查每一格的构图和身份特征，再在本地用 **Wan 2.2** 生成动作。同一张图约束视频首尾，去掉重复的末帧，再用 **RIFE** 补帧，最后一帧到第一帧之间也会补。

ImageGen 通过助手所在平台的图像服务处理照片，额度取决于平台。命令行提供[完整提示词](skills/pawify/references/imagegen.txt)，接收生成好的图片。如果原照不能离开设备，请直接走[全本地流程](#全本地流程)，也不要把照片附到云端聊天中。

## 试玩四只动物

准备好 Python 3.10+ 和带有 `ffprobe` 的 FFmpeg。下面的命令只打包仓库里的成品，无需下载模型。

```sh
git clone https://github.com/TONiiV/pawify.git
cd pawify
./pawify export examples/dio examples/golden-retriever examples/rabbit examples/red-panda --out out/gallery.html
```

用浏览器打开 `out/gallery.html`。在顶部选择动物，点头像或按方向键切换状态。**Cycle** 每五秒切换一次，**MP4** 保存当前片段。开启系统的“减弱动态效果”后，播放器默认暂停。

## 在 Apple Silicon 上生成视频

实测设备为 24 GB 统一内存的 M4 Mac mini。自动安装器面向 Apple Silicon Mac，其他 GPU 尚未验证。播放和打包现有视频不依赖 Metal。

```sh
brew install uv ffmpeg
./pawify setup
./pawify doctor
./pawify render --sheet examples/golden-retriever/sheet.png --preset preview --name Maple --out out/maple
```

首次安装会准备独立的 Python 3.12 环境、固定版本的 [stable-diffusion.cpp](https://github.com/leejet/stable-diffusion.cpp) 和约 **21.3 GB** 模型文件。请为运行环境、缓存和临时帧预留额外空间。默认目录为 `~/.local/share/pawify`，可用 `PAWIFY_HOME` 更改。模型目录中有指向 Hugging Face 缓存的链接，请保留相应缓存。

### 用自己的照片

1. 执行 `./pawify prompt --identity "a silver tabby with olive eyes and a white chin"`，把引号里的内容换成宠物特征。
2. 把完整提示词和照片一起交给 ImageGen。将生成的偶数边长正方形四格图保存为 `sheet.png`。可以参考[兔子的四格图](examples/rabbit/sheet.png)。
3. 执行下面的第一条命令，检查耳朵、爪子、电脑、水晶球和星星。如果某一格需要重做，替换同名 PNG 即可。确认效果后执行第二条。

```sh
./pawify split --sheet sheet.png --out out/check
./pawify render --keyframes out/check --name Mochi --preset detail --warm --out out/mochi
```

输出目录里有四张 PNG、四段 H.264 MP4、记录参数和校验值的 `pack.json`，以及内嵌全部视频的 `index.html`。生成视频时意外中断，可以在原命令末尾加 `--resume` 续跑。更换输入图或关键帧时，请使用新的输出目录。

| 预设 | 边长 | 每段帧数 | 示例 |
| --- | ---: | ---: | --- |
| `preview` | 224 px | 96 | 金毛、兔子和小熊猫 |
| `standard` | 256 px | 120 | 默认 |
| `detail` | 288 px | 144 | Dio，另加 `--warm` 暖色调 |

Dio 的四段视频在测试设备上总共用了约 16 分钟，出图时间另计。毛色、打字动作和循环衔接会随照片与随机种子变化，建议按实际头像大小检查效果。

### 全本地流程

FLUX.2 [klein] 4B 需要额外约 7.5 GB 权重。安装好后，从照片到成片都可以在本机完成。仅在需要自动校正猫脸朝向时使用 `--cat`，其他动物请去掉该参数。

```sh
./pawify setup --flux
./pawify doctor --flux
./pawify render --flux-photo cat.jpg --cat --name Mochi --out out/local-mochi
```

## 接入助手

在同一页面或同源的播放器窗口中，根据你的应用收到的任务事件调用下面的接口。播放器本身不会监听终端或聊天账号。

```js
window.setAgentStatus("idle", "已就绪")
window.setAgentStatus("work", "正在跑测试")
window.setAgentStatus("waiting", "等你确认改动")
window.setAgentStatus("happy", "测试全部通过")
```

第二个参数可以省略。未知状态返回 `false`，有效状态会关闭自动轮播。原生应用也能直接使用[四段 MP4](examples/dio)。
