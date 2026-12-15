# The animals behind the loops

The README uses 144 px GIF previews at 10 fps. Open a pack's MP4s for the full frame rate. The files are silent and each loop lasts five seconds.

| Animal | Photo | ImageGen result | Render |
| --- | --- | --- | --- |
| [Dio](dio) | Private photo of a silver tabby, omitted | [Generated portrait](dio/portrait.jpg) | 288 px, 144 frames, warm grade |
| [Golden retriever](golden-retriever) | [Johan Spaedtke, Golden Retriever adult](https://commons.wikimedia.org/wiki/File:Golden_Retriever_adult.jpg) · [local copy](golden-retriever/reference.jpg) | [Four portraits](golden-retriever/sheet.png) | 224 px, 96 frames |
| [Rabbit](rabbit) | [Thegreatmutata, Indoor brown rabbit](https://commons.wikimedia.org/wiki/File:Indoor_brown_rabbit.jpg) · [local copy](rabbit/reference.jpg) | [Four portraits](rabbit/sheet.png) | 224 px, 96 frames |
| [Red panda](red-panda) | [Mathias Appel, Red Panda (20056670743)](https://commons.wikimedia.org/wiki/File:Red_Panda_(20056670743).jpg) · [local copy](red-panda/reference.jpg) | [Four portraits](red-panda/sheet.png) | 224 px, 96 frames |

The three public photographs are from Wikimedia Commons under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The local reference files are re-encoded copies with source metadata removed. The portraits and loops are generated illustrations of these animals.

Dio was made with individually directed ImageGen portraits using the same private reference, with a second pass for the orb and star. The other animals each use one photo, one square ImageGen sheet and seeds 101–104 in row order. Their source sheets are included so you can test video generation without sending a photo to an image service. A new run can vary by hardware and software version.

## Reproduce the workflow

From the repository root, after renderer setup, pick an example sheet and a fresh output directory.

```sh
./pawify render --sheet examples/rabbit/sheet.png --preset preview --seed 101 --name Rabbit --out out/rabbit
```

The [ImageGen brief](../skills/pawify/references/imagegen.txt) fixes the layout. [Motion prompts](../skills/pawify/scripts/engine.py) control each five-second take. The [installer](../skills/pawify/scripts/setup_models.py) lists the exact download revisions.

### Portrait prompts

Use each brief with the corresponding reference photo above. The descriptions preserve a few details that make each animal recognizable.

- [Golden retriever](golden-retriever/prompt.txt) · This adult pale cream golden retriever, with floppy feathery golden ears, a large black nose, expressive dark brown eyes and soft fluffy cream chest. Gentle smile.
- [Rabbit](rabbit/prompt.txt) · This real cinnamon brown domestic rabbit, tawny brown fur, dark eyes, pale cream around eyes and nose, a white chin, huge upright pink-lined ears angled inward to keep them in the frame. Pull the camera slightly back to keep ear tips inside each square.
- [Red panda](red-panda/prompt.txt) · This red panda with rusty orange fur, fluffy cream ear tips and white cheek mask, a black nose, dark tear stripes, black forelegs and chest. Delicate rim lighting so black paws stay visible.

## Components and weights

Pawify ships the integration code. The following projects and model distributions have their own terms.

- [stable-diffusion.cpp](https://github.com/leejet/stable-diffusion.cpp) runs the local models.
- [Wan 2.2 I2V A14B, LightX2V four-step GGUF](https://huggingface.co/jayn7/WAN2.2-I2V_A14B-DISTILL-LIGHTX2V-4STEP-GGUF), [UMT5](https://huggingface.co/city96/umt5-xxl-encoder-gguf) and [TAEHV](https://github.com/madebyollin/taehv) generate and decode the video.
- [RIFE 4.9 ONNX](https://huggingface.co/edgetools/rife) adds intermediate frames. [FFmpeg](https://ffmpeg.org/) encodes the MP4s and previews.
- Optional local portraits use [FLUX.2 klein 4B GGUF](https://huggingface.co/leejet/FLUX.2-klein-4B-GGUF), [Qwen3 4B](https://huggingface.co/unsloth/Qwen3-4B-GGUF) and the [FLUX.2 VAE](https://huggingface.co/Comfy-Org/flux2-klein-4B).
