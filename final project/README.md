# TabSight: Automatic Guitar Tablature Generation from Cover Videos Using Deep Computer Vision and Audio Analysis
**CSC173 Deep Computer Vision Final Project**  
*Mindanao State University - Iligan Institute of Technology*  
**Student:** Johann Sebastian Y. Geromo, 2023-0238  
**Semester:** AY 2026-2027 Sem 1  
**Project Repository:** [https://github.com/Jojo-08/TabSight](https://github.com/Jojo-08/TabSight)  

[![Python](https://img.shields.io/badge/Python-3.10+-blue)](https://python.org) [![PyTorch](https://img.shields.io/badge/PyTorch-2.x-orange)](https://pytorch.org) [![YOLOv8](https://img.shields.io/badge/Ultralytics-YOLOv8n--seg-purple)](https://docs.ultralytics.com)

## Abstract
Cover guitarists regularly post performance videos online, yet viewers cannot easily tell which strings and frets are played because audio alone is ambiguous: the same musical pitch can be produced at multiple fretboard positions. **TabSight** addresses this problem using a single ordinary camera by combining deep instance segmentation, hand-landmark tracking, audio pitch estimation, and sequence optimization into an editable ASCII guitar tab with low-confidence flags. We fine-tune **YOLOv8n-seg** on 922 images from the Roboflow Guitar Fretboard dataset (converting 505 mixed box labels into polygons), achieving **0.997 Mask mAP@0.5** on the default held-out test split and **0.804 Mask mAP@0.5** on a strict, leak-free video-grouped split across unseen guitars—beating random initialization by **+41.5 percentage points** on the same validation split (`0.660` vs. `0.245`). To handle hand occlusion and light glare on unseen guitars, TabSight fits standard **12-tone equal temperament (12-TET)** guitar fret-spacing math via nut-anchored RANSAC to reconstruct all 12 fret zones and 6 tapered string lines. Combining fretboard geometry, MediaPipe fingertips, and librosa pYIN pitch candidates inside a **Viterbi decoder** achieves **82.2% position accuracy** across 20 unseen test clips (242 notes, frets 0–5), beating both the **75% target** and the audio-only lowest-fret baseline (**57.9%**, while raising accuracy on ambiguous pitches from **33.1% → 73.0%**). Extended stretch evaluations across frets 0–12 reach **90.0%** clean accuracy (vs. **20.0%** audio-only) and **71.7%** under overdriven tone, alongside a live-tracking real-time webcam detector.

## Table of Contents
- [Introduction](#introduction)
- [Related Work](#related-work)
- [Methodology](#methodology)
- [Experiments & Results](#experiments--results)
- [Discussion](#discussion)
- [Ethical Considerations](#ethical-considerations)
- [Conclusion](#conclusion)
- [Installation](#installation)
- [References](#references)

---

## Introduction
### Problem Statement
Local student musicians and independent cover guitarists regularly record and share performance videos using phones or laptop webcams, yet reproducing an arrangement from video or audio alone is difficult. Transcribing tablature by hand is tedious, while audio-only transcription cannot disambiguate equivalent fretboard positions (for instance, `D3` can be played as open string 4 `4:0` or string 5 fret 5 `5:5`; across frets 0–12, most pitches have 2–4 valid locations). TabSight provides a low-cost, markerless computer-vision and audio-analysis pipeline that turns ordinary cover videos into editable guitar tablature, along with a live real-time fretboard detector, without requiring hexaphonic pickups or depth cameras.

### Objectives
- **Objective 1 (Deep CV Segmentation):** Fine-tune and evaluate a `YOLOv8n-seg` model to segment guitar fret zones through a complete pipeline (data audit, preprocessing, training, validation, and leak-free evaluation), targeting at least **0.85 Mask mAP@0.5** on held-out frames.
- **Objective 2 (End-to-End Multimodal System):** Combine fret-zone segmentation, MediaPipe fingertip tracking, and librosa audio pitch detection into an editable ASCII text tab with low-confidence `?` flags, targeting at least **75% position accuracy** on unseen test clips.
- **Objective 3 (Viterbi Decoding & Ablation):** Design a Viterbi-based position chooser restricted to pitch-valid `(string, fret)` candidates—scoring anisotropic fingertip distance, open-string priors, and hand-anchor movement—and compare it against **Audio-only (lowest fret)** and **Greedy (note-by-note A+V)** on the same unseen test clips.

**Scope:** Single-note riffs, standard tuning (`E2 A2 D3 G3 B3 E4`), frets 0–5 core scope, slow-to-moderate tempo, fixed camera, good lighting.  
**Stretch Goals Completed:** Extended frets **0–12** evaluation, **clean vs. overdriven tone** stress test, **top-two position suggestions** for doubtful `?` notes, and a **live-tracking real-time webcam + live-microphone (`--live-mic`) tab detector**.

---

## Related Work
- **Audio-Only Guitar Tablature Transcription:** Xi et al. introduced *GuitarSet* using hexaphonic pickups to collect per-string ground truth [1], and Wiggins & Kim proposed *TabCNN*, a convolutional neural network predicting guitar tablature directly from Constant-Q Transform spectrograms [2]. While effective on clean acoustic audio, audio-only models cannot visually verify where a guitarist placed their fretting hand on ambiguous pitches and rely on specialized pickups to collect per-string training data.
- **Vision & Audio-Visual Fretboard Transcription:** Ghaleb et al. proposed *TapToTab*, combining YOLOv8 fretboard/zone detection with hand-zone IoU overlap and Fourier-based audio analysis to generate tabs from video [3], building on single-stage YOLOv8 architectures [4] and markerless hand tracking such as MediaPipe Hands [5]. However, per-frame spatial overlap degrades under heavy hand occlusion, specular glare on unseen guitars, hovering fingers, and rapid note shifts.
- **Research Gap Addressed by TabSight:** Instead of relying only on per-frame overlap or specialized pickups, TabSight addresses four gaps:
  1. **12-TET fret-spacing math for occlusion & glare recovery:** Fits the physical **12-TET guitar fret-scale equation** $s(f) = s_{\text{nut}} + L(1 - 2^{-f/12})$ via nut-anchored **RANSAC** across YOLO fret-zone masks, rejecting mislabeled outliers and reconstructing hand-occluded zones plus tapered 6-string lines on unseen guitars.
  2. **Sequence-level Viterbi decoding with explicit open-string modeling:** Replaces greedy per-frame overlap with global Viterbi dynamic programming over pitch-valid candidates, incorporating an explicit open-string (`fret == 0`) press-radius prior, open-string muting check, and hand-anchor movement cost.
  3. **Leak-free & ambiguity-focused evaluation:** Audits and removes source-video data leakage in public fretboard data, and benchmarks all decoders specifically on **ambiguous-pitch notes** using Needleman-Wunsch dynamic-programming MIDI alignment.
  4. **Editable output with uncertainty flags + live mode:** Flags uncertain notes with `?` and top-2 alternatives in an editable ASCII tab and extends the exact same grid pipeline to a real-time EMA-smoothed webcam overlay.

---

## Methodology
### Dataset
- **Public Segmentation Dataset:** [Roboflow Guitar Fretboard v4](https://universe.roboflow.com/ghaleb/guitar-fretboard/dataset/4) — **922 images** across 12 balanced fret-zone classes (`Zone1`–`Zone9`, `zone10`–`zone12`).
  - *Proposal refinement (classes):* Although the initial proposal anticipated 13 classes including `Hand`, auditing Roboflow v4 revealed 12 fret-zone classes with no `Hand` label; fretting-hand localization is handled directly by pretrained MediaPipe Hand Landmarker instead.
  - *Proposal refinement (Kaggle dataset):* The Kaggle Guitar Transcription Dataset listed in the proposal was excluded from training because its segmentation masks annotate only the whole fretboard rather than individual `Zone1`–`zone12` fret boundaries required by our grid estimator.
  - *Preprocessing (`data/fix_box_labels.py`):* Our audit (`data/audit_dataset.py`) identified **505 plain 4-value bounding-box labels** mixed into the segmentation dataset (~5% of annotations); these were converted into 4-corner normalized polygons so Ultralytics trains cleanly with zero corrupt/dropped masks. Images are resized to `640×640` with Ultralytics augmentations (mosaic disabled for the final 10 epochs, HSV jitter, scale `0.5`, translate `0.1`, horizontal flip `0.5`, random erasing `0.4`).
  - *Leakage Discovery & Video-Grouped Split:* While Roboflow's default split (`807` train / `79` val / `36` test) has zero image-copy overlap, auditing the YouTube video IDs in the filenames (`yt-<id>-<frame>`) revealed that **all 10 source videos overlapped across train, val, and test**. Following our leak-free protocol, we added `--split-by-video` (`seed=0`) to hold out unseen YouTube guitars with deduplicated base frames in `val` and `test`: **7 train videos (`659` images) / 1 val video (`35` unique frames, `yt-5rcCiXqAShY`) / 2 test videos (`74` unique frames, `yt-oCaknYTMrLY` & `yt-rTIwFQ-Sqsw`)**, with 0 converted boxes in val/test.
- **Self-Recorded Evaluation Clips (PRS Custom 22, Unseen Guitar & Room):**
  - **Development pilot:** `pilot01.mp4` (12 notes) + 40 extracted frames (`outputs/domain_gap/pilot01/raw/`) used for qualitative domain-gap inspection; geometric RANSAC 12-TET recovery aligned `Zone1`–`Zone12` cleanly without requiring per-guitar relabeling.
  - **Core unseen test set (`tabs/test/riff01.csv`–`riff20.csv`):** **20 clips, 242 notes** (`148` ambiguous pitches, 61%, theoretical audio-only ceiling `62.8%`), split across `open` (5 clips), `closed` (8 clips), and `mixed` shift (7 clips) groups in frets 0–5.
  - **Stretch test sets (`tabs/stretch/stretch01.csv`–`stretch05.csv`):** **5 clips, 60 notes** (`51` ambiguous pitches, 85%) across frets 0–12, recorded twice: once with a **clean tone** (`recordings/stretch/`) and once with an **overdriven tone** (`recordings/overdrive/`).

![Dataset Sample](images/dataset_sample.jpg)

### Architecture

```mermaid
flowchart TD
    V["Input Cover Video + Audio"] --> Y["YOLOv8n-seg<br/>(12 Fret-Zone Masks)"]
    V --> M["MediaPipe Hand Landmarker<br/>(Fingertips I, M, R, P)"]
    V --> A["librosa Onset + pYIN<br/>(RMS Gate & 150ms Min Gap)"]
    Y --> G["PCA Neck Axis + Nut-Anchored<br/>RANSAC 12-TET 6x12 Grid"]
    A --> C["Pitch-Valid (String, Fret)<br/>Candidate Generator"]
    G --> D["Multimodal Viterbi Decoder<br/>(Anisotropic Emission + Open Prior + Hand Anchor)"]
    M --> D
    C --> D
    D --> T["Editable ASCII Tab<br/>(with '?' Flags & Top-2 Suggestions)"]
```

- **Segmentation Backbone & Head:** `YOLOv8n-seg` (`CSPDarknet`-style `C2f` + `SPPF` backbone, PAN-FPN neck, prototype-mask `Segment` head; `3.27M` parameters, `11.5 GFLOPs`, `7.0 MB` checkpoint; 411/417 tensors transferred from COCO-pretrained `yolov8n-seg.pt`, head overridden `nc=80 → 12`).
- **Geometric Fretboard Grid (`vision/fretboard_grid.py`):** Projects polygon vertices onto the PCA neck axis $\mathbf{u}$ and fits the 12-TET scale law $s(f) = s_{\text{nut}} + L(1 - 2^{-f/12})$ using RANSAC anchored near leftmost `Zone1` detections when visible (preventing shifted high-fret duplicates from dragging the nut), while extrapolating occluded zones from `Zone5`–`zone12` under glare. Top and bottom neck edges are fitted linearly to capture physical neck taper and subdivided into strings `S6`–`S1`.
- **Viterbi Position Chooser (`fusion/decode_tab.py`):** At each audio onset window (`[+20ms, +150ms]`), computes anisotropic normalized squared distance from median fretting-hand fingertips (selected via left-side filtering `--fretting-side left` to reject the picking hand) to each pitch-valid fretted candidate, compares against an explicit open-string prior (`open_prior=2.2` plus open-string muting penalty), and finds the globally optimal `(string, fret)` sequence using a hand-anchor transition cost across notes.

| Hyperparameter | Value |
|---|---|
| Model / Input Size | `YOLOv8n-seg` / `640×640` |
| Batch Size | `16` |
| Epochs / Early Stopping | `60` / `patience=20` |
| Optimizer / Initial LR | `AdamW` (`lr0=0.000625`, `momentum=0.9`, `weight_decay=0.0005`) |
| Horizontal Flip (`fliplr`) | `0.5` *(ablated vs. `0.0`)* |
| Audio Onset Filters | `delta=0.07`, `min_rms_ratio=0.15`, `min_gap_ms=150` |
| Viterbi Weights | `open_prior=2.2`, `trans_weight=1.0` |

### Training Code Snippet
Excerpt from `vision/train_yolo.py`:
```python
from ultralytics import YOLO

model = YOLO("yolov8n-seg.pt")  # COCO-pretrained weights (or yolov8n-seg.yaml from scratch)
model.train(
    data="/content/fretboard_vid_split/data.yaml",
    epochs=60,
    patience=20,
    imgsz=640,
    batch=16,
    fliplr=0.5,
    seed=0,
    deterministic=True,
    project=str(project_dir),
    name="vid_split_n",
)
```

---

## Experiments & Results

### 1. YOLOv8n-seg Deep CV Ablations (Apples-to-Apples on Unseen Validation Video)
All three ablation runs trained on the **exact same 7 training videos (`659` images)** and evaluated on the **exact same unseen validation video (`yt-5rcCiXqAShY`, 35 unique frames)**:

| Model Run | Initialization | `fliplr` | Stop Epoch (Best) | Val Mask mAP@0.5 | Val Mask mAP@0.5:0.95 | Val Box mAP@0.5 |
|---|---|---:|---:|---:|---:|---:|
| `scratch_vid_n` | Random (`yolov8n-seg.yaml`) | 0.5 | 60 (49) | 0.245 | 0.093 | 0.264 |
| `noflip_vid_n` | COCO (`yolov8n-seg.pt`) | 0.0 | 46 (26) | 0.642 | 0.331 | 0.708 |
| **`vid_split_n`** | **COCO (`yolov8n-seg.pt`)** | **0.5** | **44 (24)** | **0.660** | **0.334** | **0.730** |

### 2. Held-Out Test Evaluation (Default Split vs. Leak-Free Video Split)
| Model Run | Test Split Description | Test Images | Mask mAP@0.5 | Mask mAP@0.5:0.95 | Box mAP@0.5 | Inference (GPU) |
|---|---|---:|---:|---:|---:|---:|
| `baseline_n` | Roboflow default test *(10/10 videos leaked across splits)* | 36 | **0.997** | **0.771** | 1.000 | 14.4 ms (T4) |
| **`vid_split_n`** | **Leak-free unseen YouTube guitars (`yt-oCaknYTMrLY`, `yt-rTIwFQ-Sqsw`)** | **74** | **0.804** | **0.540** | **0.804** | **3.1 ms (L4)** |

**Training Curves — Default Split (`baseline_n`) vs. Leak-Free Video Split (`vid_split_n`):**  
![Default Split Training Curves](images/training_curves.png)  
![Video-Grouped Split Training Curves](images/vid_split_results.png)

**Occlusion & Glare Recovery on Unseen PRS Guitar (`pilot01.mp4`):**  
![RANSAC 12-TET Grid Reconstruction](images/grid_reconstruction.jpg)

---

### 3. End-to-End Tab Position Accuracy (Unseen Core & Stretch Benchmarks)
All multi-clip benchmarks use **Needleman-Wunsch dynamic programming alignment** on MIDI pitches (`eval/run_benchmark.py`) so single missed/extra onsets do not shift downstream note scoring.

#### Core Unseen Benchmark — 20 Clips, Frets 0–5, Clean Tone (242 GT Notes, 148 Ambiguous)
*Audio onset detection: `240/242` onsets (`5` missed, `3` extra); aligned pitch accuracy: `226/242` (`93.4%`).*

| Method | Overall Position Accuracy | Strict Accuracy (penalizes extra onsets) | Ambiguous Notes Only (n=148) |
|---|---:|---:|---:|
| Audio-only (lowest fret) | 140/242 (57.9%) | 57.9% | 49/148 (33.1%) |
| Greedy (note-by-note A+V) | 196/242 (81.0%) | 81.0% | 105/148 (70.9%) |
| **Viterbi (proposed A+V)** | **199/242 (82.2%)** *(exceeds ≥ 75% target)* | **82.2%** | **108/148 (73.0%)** |

**Breakdown by Riff Group (Core 20 Clips):**

| Riff Group | Clips / Notes (Ambig.) | Audio-Only | Greedy (A+V) | **Viterbi (Proposed)** |
|---|---:|---:|---:|---:|
| `open` (`riff01`–`riff05`) | 5 / 60 (32) | 81.7% | 81.7% | **81.7%** |
| `closed` (`riff06`–`riff13`) | 8 / 96 (58) | 38.5% | 79.2% | **79.2%** |
| `mixed` (`riff14`–`riff20`) | 7 / 86 (58) | 62.8% | 82.6% | **86.0%** |

![Method Comparison Chart](images/method_comparison.png)  
![Viterbi Error Breakdown](images/error_breakdown.png)

#### Stretch Goals — Frets 0–12 (Clean vs. Overdriven Tone, 5 Clips, 60 GT Notes, 51 Ambiguous)
| Benchmark | Onsets (Miss / Extra) | Pitch Acc. | Audio-Only | Greedy (A+V) | **Viterbi (Proposed)** | Ambiguous-Only (Audio → Viterbi) |
|---|---:|---:|---:|---:|---:|---:|
| **Frets 0–12 (Clean)** | 57/60 (3 / 0) | 91.7% | 20.0% | 90.0% | **90.0%** *(strict: 90.0%)* | 7.8% → **90.2%** |
| **Frets 0–12 (Overdriven)** | 67/60 (0 / 7) | 98.3% | 21.7% | 70.0% | **71.7%** *(strict: 64.2%)* | 7.8% → **66.7%** |

**Sample Editable ASCII Tab Generated by TabSight (`pilot01`, `12/12 = 100%` match, `?` flags + top-2 hints):**
```text
# TabSight Editable Guitar Tab - pilot01 (decoder: viterbi)
# '?' marks low-confidence notes; check suggested alternatives at the bottom.

e|-------------------------------------------------|
B|-------------------------------------1---3---5---|
G|-----------------------------2---4?--------------|
D|-----------------2---3---5-----------------------|
A|-0?--2---3---5-----------------------------------|
E|-------------------------------------------------|

# Low-confidence notes to review:
#   Note #0 @ 4.24s (A2): picked S5:F0 | top candidates: [S5:F0, S6:F5] (close_candidates(margin=0.64))
#   Note #8 @ 9.47s (B3): picked S3:F4 | top candidates: [S3:F4, S2:F0] (audio_conf=0.24)
```

![Onset Diagnostic Strip](images/pilot_onsets.jpg)

### Demo
- **Live-Tracking & Audio-Visual Preview:**
  ![Live Tracking Detection Demo](demo/detection.gif)
- **Standalone Demo Video:** See [presentation-link.md](presentation-link.md) (`TabSight_Demo.mp4`: live-tracking fretboard grid, synchronized audio tab generation on clean/overdriven riffs, and live webcam demo)
- **Presentation + Demo Video:** See [presentation-link.md](presentation-link.md) (`CSC173_Geromo_Final.mp4`)

---

## Discussion
- **Strengths:**
  - **Resolving ambiguous pitches:** Across frets 0–5, TabSight raises ambiguous-pitch accuracy by **+39.9 percentage points** (`33.1% → 73.0%`), reaching **100%** on closed-position clips such as `riff08`, `riff11`, `riff12`, `riff13` (where Audio-only scored just `8.3%`), `riff16`, `riff17`, and `riff20`. Across frets 0–12 (clean), visual disambiguation achieves **90.0%** (`54/55 = 98.2%` on correct-pitch notes) compared to Audio-only's **20.0%**.
  - **Temporal smoothing works where expected:** On the `mixed` shift group (`riff14`–`riff20`), Viterbi outperforms Greedy (`86.0%` vs. `82.6%`) by resolving hovering-finger ambiguity across consecutive notes; it also beats Greedy under overdriven tone (`71.7%` vs. `70.0%`).
  - **Zero hand-occlusion drop after side-filtering:** Filtering MediaPipe detections to the headstock side (`--fretting-side left`) eliminated all 21 picking-hand mis-associations (`hand_occluded = 0/242`).
- **Key Deep Learning Insights:**
  - **Data leakage audit:** Default frame-random splits inflated test Mask mAP@0.5 to `0.997` because all 10 source videos spanned train/val/test. Holding out whole videos revealed true cross-guitar generalization (`0.804` test / `0.660` val) and showed classic overfitting past Epoch 24, caught cleanly by `patience=20` early stopping.
  - **Transfer learning is essential on small datasets:** COCO pretraining improved unseen-guitar validation Mask mAP@0.5 by **+41.5 percentage points** over random initialization (`0.660` vs. `0.245`), while keeping `fliplr=0.5` added a modest **+1.8 points** (`0.660` vs. `0.642`).
  - **Nut-anchored RANSAC matters:** Unanchored RANSAC jumped from `63.6%` to **`82.2%`** once anchored to `Zone1` detections, preventing high-confidence duplicate boxes on Frets 8–15 from shifting the nut while keeping 12-TET occlusion recovery when glare hides Frets 1–4.
- **Limitations & Error Analysis:**
  - **Remaining visual errors (`27/242` in core set):** Concentrated mainly in two clips (`riff06`, `riff07`) where neck movement relative to the fixed multi-frame grid shifted fingertip projections; our EMA live-tracking grid in `demo_realtime.py` demonstrates how per-onset grid tracking can solve this in future offline versions.
  - **Audio pitch & overdrive sensitivity:** One open-position clip (`riff02`) dropped to `25%` pitch accuracy due to ringing harmonic overlap, accounting for most of the 11 pitch errors. Under overdrive, harmonic sustain triggered **7 extra false-positive onsets** and onset-timestamp drift (`90.0% → 71.7%`), showing why a distortion-aware onset detector is needed for heavy gain.
  - **Scope constraints:** Limited to monophonic single-note riffs in standard tuning; polyphonic chords and alternate tunings remain future work.
  - **Live microphone mode limits (`--live-mic`):**
    1. *Noisy environments:* Live mic tab generation requires an isolated guitar in a quiet room, as background noise or speech above the RMS threshold triggers false note events.
    2. *Repeated notes on long sustain:* Holding a long sustained note causes the live rolling tab to repeat the same `(string, fret)` notation because the simple volume-based onset trigger re-fires while the string rings out.

---

## Ethical Considerations
- **Dataset & Representation Bias:** The public Roboflow dataset contains only 10 YouTube source videos, mostly standard right-handed guitars with dot inlays. This underrepresents left-handed players, custom inlays (such as PRS bird inlays), nylon/classical necks, and varied skin tones or lighting. Testing explicitly on an unseen PRS guitar and adding configurable `--top-string` / `--fretting-side` flags partially mitigates orientation bias.
- **Privacy:** All training and test framing focuses strictly on the guitar fretboard and fretting hand below shoulder level, avoiding personally identifiable facial data.
- **Creator Attribution & Copyright:** Automatic transcription makes it easier to copy independent cover arrangements; TabSight outputs editable tabs with clear note provenance so cover guitarists can document and share their own work while crediting original composers and performers.

---

## Conclusion
TabSight shows that combining a lightweight instance segmentation model (`YOLOv8n-seg`), 12-TET RANSAC fretboard reconstruction, MediaPipe fingertip tracking, librosa pitch analysis, and Viterbi dynamic programming resolves fretboard position ambiguity using a single standard camera. The project achieved all three core objectives (**0.997** default / **0.804** leak-free unseen-guitar Mask mAP@0.5; **82.2%** position accuracy across 20 unseen clips vs. **57.9%** audio-only; verified Audio-only < Greedy < Viterbi progression) as well as all three stretch goals (**90.0%** frets 0–12 clean, **71.7%** overdriven tone test, and top-2 suggestions for `?` low-confidence notes) plus a live-tracking real-time webcam and live-mic tab demo.

**Future Directions:**
1. Integrate per-onset EMA-tracked fretboard grids into the offline decoder (`eval/run_benchmark.py`) to eliminate neck-drift errors (`riff06`/`riff07`).
2. Add guitar-bandpass/noise-floor filtering and pitch-stability sustain-hold gating for `--live-mic` (fixing room-noise triggers and repeated sustained notes), and upgrade monophonic `pYIN` to a polyphonic, distortion-tolerant model (e.g., Basic Pitch / CQT-CNN) for chords and overdrive.
3. Expand the segmentation dataset across more guitar types (varied inlays, acoustic/nylon, left-handed, frets 13–22) to push cross-guitar Mask mAP@0.5 well above `0.804`.
4. Export `YOLOv8n-seg` to ONNX/TensorRT for faster laptop/mobile inference and host a zero-install Gradio / Hugging Face Spaces web demo.

---

## Installation & Reproducibility
All training and split scripts use deterministic `seed=0`, and executed Colab runs are saved in `notebooks/day1_colab.ipynb` through `notebooks/day4_benchmark_and_ablations.ipynb`. Note that `runs/` and `*.pt` checkpoints are git-ignored, so trained weights are produced either by running the Colab notebooks or Step 3 below.

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Jojo-08/TabSight.git
   cd TabSight
   ```
2. **Install dependencies** *(requires Python 3.10+ and `ffmpeg` on `PATH` for video audio extraction)*:
   ```bash
   pip install -r requirements.txt
   ```
3. **Prepare the leak-free dataset and train `YOLOv8n-seg` (`seed=0`):**
   Download [Roboflow Guitar Fretboard v4](https://universe.roboflow.com/ghaleb/guitar-fretboard/dataset/4) to `data/raw/guitar-fretboard-4`, convert boxes to polygons with `--split-by-video`, and train (or run `notebooks/day2_train_yolo.ipynb` / `notebooks/day4_benchmark_and_ablations.ipynb`):
   ```bash
   python data/audit_dataset.py --root data/raw/guitar-fretboard-4
   python data/fix_box_labels.py --src data/raw/guitar-fretboard-4 --dst data/processed/fretboard_vid_split --split-by-video
   python vision/train_yolo.py --data data/processed/fretboard_vid_split/data.yaml --name vid_split_n --epochs 60 --patience 20 --seed 0
   ```
   Place your chosen trained checkpoint at `runs/seg/baseline_n/weights/best.pt` (or pass `--weights` to `vid_split_n/weights/best.pt`).
4. **Run offline benchmarks or the live webcam detector:**
   ```bash
   # Core 20 unseen clips (frets 0-5)
   python eval/run_benchmark.py --videos recordings/test --tabs tabs/test \
       --weights runs/seg/baseline_n/weights/best.pt --max-fret 5

   # Stretch 5 unseen clips (frets 0-12, clean or overdrive)
   python eval/run_benchmark.py --videos recordings/stretch --tabs tabs/stretch \
       --weights runs/seg/baseline_n/weights/best.pt --max-fret 12 --out outputs/eval_stretch

   # Live-tracking real-time webcam detector, vision-only (press [l] lock/live, [y] YOLO masks, [f] 0-5/0-12, [q] quit)
   python vision/demo_realtime.py --weights runs/seg/baseline_n/weights/best.pt --source 0 --mirror --yolo-every 5

   # Live webcam + live-microphone rolling tab generator (uses sounddevice; [c] clear, [w] save tab, [[/]] mic threshold)
   python vision/demo_realtime.py --weights runs/seg/baseline_n/weights/best.pt --source 0 --mirror --yolo-every 5 --live-mic
   ```

**`requirements.txt`:**
```text
ultralytics>=8.2
mediapipe>=0.10.14
opencv-python
librosa>=0.10
soundfile
numpy
pyyaml
roboflow
pandas
matplotlib
sounddevice
```

---

## References
[1] Q. Xi, R. M. Bittner, J. Pauwels, X. Ye, and J. P. Bello, "GuitarSet: A Dataset for Guitar Transcription," *Proc. 19th International Society for Music Information Retrieval Conference (ISMIR)*, 2018.  
[2] A. Wiggins and Y. E. Kim, "Guitar Tablature Estimation with a Convolutional Neural Network," *Proc. 20th International Society for Music Information Retrieval Conference (ISMIR)*, 2019.  
[3] A. Ghaleb, S.-E. Zaky, R. Bayoumi, E. Elsadawy, M. Abdelhakim, I. Essam, N. Fahim, and H. Hindy, "TapToTab: Video-Based Guitar Tabs Generation using AI and Audio Analysis," *arXiv preprint arXiv:2409.08618*, 2024.  
[4] G. Jocher, A. Chaurasia, and J. Qiu, "Ultralytics YOLOv8," 2023.  
[5] F. Zhang, V. Bazarevsky, A. Vakunov, A. Tkachenka, G. Sung, C.-L. Chang, and M. Grundmann, "MediaPipe Hands: On-device Real-time Hand Tracking," *arXiv preprint arXiv:2006.10214*, 2020.
