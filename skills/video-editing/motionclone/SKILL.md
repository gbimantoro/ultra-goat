---
name: motionclone
description: Training-free motion cloning for AI video generation (ICLR 2025). Transfers camera or object motion from a reference video to a new text-to-video, image-to-video, or sketch-to-video generation using AnimateDiff on Stable Diffusion 1.5. Use when the user wants a generated clip to move like a reference clip. Needs an NVIDIA GPU.
---

# MotionClone

Research code: https://github.com/LPengYang/MotionClone (also https://github.com/Bujiazi/MotionClone, the same repo). Paper: https://arxiv.org/abs/2406.05338.

> [!WARNING]
> The upstream repo has no license file, so no code is copied here. Clone it from upstream and check usage rights before using its output commercially.

## Setup (GPU, conda)

```bash
bash ../setup.sh motionclone          # clones upstream into ./upstream
cd upstream
conda env create -f environment.yaml && conda activate motionclone
git lfs install
git clone https://huggingface.co/runwayml/stable-diffusion-v1-5 models/StableDiffusion/
```

Download these yourself (links are in the upstream README):
- RealisticVision V5.1 `.safetensors` → `models/DreamBooth_LoRA`
- AnimateDiff `v3_sd15_adapter.ckpt` and `v3_sd15_mm.ckpt` → `models/Motion_Module`
- SparseCtrl `v3_sd15_sparsectrl_rgb.ckpt` and `v3_sd15_sparsectrl_scribble.ckpt` → `models/SparseCtrl` (image/sketch-to-video only)

## Run

```bash
python t2v_video_sample.py --inference_config configs/t2v_camera.yaml --examples configs/t2v_camera.jsonl   # camera motion
python t2v_video_sample.py --inference_config configs/t2v_object.yaml --examples configs/t2v_object.jsonl   # object motion
python i2v_video_sample.py --inference_config configs/i2v_sketch.yaml --examples configs/i2v_sketch.jsonl   # sketch-to-video
python i2v_video_sample.py --inference_config configs/i2v_rgb.yaml    --examples configs/i2v_rgb.jsonl      # image-to-video
```

To use your own clip, put it in `reference_videos/` and add a line to the `.jsonl` with the video path and a prompt. Copy an existing line to get the format. Outputs are written to `generated_videos/`.

## Gotchas

- Output is short, low-res SD1.5 footage (16 frames, about 512px). Use it as b-roll or an effect, not as the main footage.
- Keep the reference clip about the same length as the generated clip.
