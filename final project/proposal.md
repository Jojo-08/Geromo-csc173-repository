# CSC173 Deep Computer Vision Project Proposal
**Student:** Johann Sebastian Y. Geromo, 2023-0238  
**Date:** December 4, 2026

## 1. Project Title 
TabSight: Automatic Guitar Tablature Generation from Cover Videos Using Deep Computer Vision and Audio Analysis

## 2. Problem Statement
Cover guitarists often share performance videos, but viewers cannot easily tell which strings and frets were used, which makes the cover hard to reproduce. Writing tablature by hand is slow, and audio alone is ambiguous because the same pitch can be played at several fretboard positions. This project uses video of the fretboard and fretting hand, supported by audio pitch detection, to generate an editable tab. It aims to give local student and independent cover artists a low-cost way to document and share their arrangements using an ordinary camera.


## 3. Objectives
- Fine-tune and evaluate a YOLOv8n-seg model to segment fret zones through a complete pipeline (data preprocessing, training, validation, and evaluation), targeting at least 0.85 mask mAP@0.5 on held-out frames
- Build a system that combines fret zone segmentation, fingertip tracking, and audio pitch detection into an editable text tab with low-confidence notes marked, targeting at least 75% position accuracy on unseen test clips
- Design a Viterbi-based position chooser, which considers only positions matching the detected pitch and scores fingertip distance and hand movement, and compare it on the same test clips against audio only (lowest fret) and note-by-note audio and video

**Stretch goals:** frets 0-12, a clean versus overdriven tone test, and top-two position suggestions for doubtful notes.

**Scope:** single-note riffs, standard tuning, frets 0-5, slow to moderate tempo, fixed camera, good lighting.

## 4. Dataset Plan
- Source:
  - [Roboflow Guitar Fretboard](https://universe.roboflow.com/ghaleb/guitar-fretboard/dataset/4): 922 images in version 4 (807 train, 79 validation, 36 test), including augmentations
  - [Kaggle Guitar Transcription Dataset](https://www.kaggle.com/datasets/jacksonlightfoot/guitar-transcription-dataset/versions/1): 355 fretboard segmentation frames and 1995 tablature frames
  - Self-recorded data: 30-50 labeled frames of own setup, and 20-30 short riff clips with tabs decided before playing
- Classes: 13 classes: fret zones Zone1 to Zone12, plus Hand. Per-class counts will be checked before training. Strings are estimated by dividing each zone across the neck width.
- Acquisition: download the Roboflow data. Split by source video to avoid near-duplicate frames across train, validation, and test.

## 5. Technical Approach
- Architecture sketch:

          Input video (with audio)
                     |
      +--------------+--------------+
      |              |              |
 Fret zones      Fingertips    Note onsets
(YOLOv8n-seg)   (MediaPipe)    and pitch
      |              |          (librosa)
      v              |              |
 String/fret         |              |
    grid             |              |
      |              |              |
      +--------------+--------------+
                     |
                     v
           Candidate positions
                     |
                     v
           Viterbi position chooser
                     |
                     v
               Editable tab

- Model: YOLOv8n-seg fine-tuned on fret zones and hand; pretrained MediaPipe Hands for fingertips
- Framework: PyTorch with Ultralytics, OpenCV, librosa
- Hardware: Google Colab GPU for training, laptop and webcam or phone for recording and testing

## 6. Expected Challenges & Mitigations
| Challenge | Mitigation |
|---|---|
| Small dataset | Augmentation and pretrained weights |
| Public data may not match own guitar or camera angle | Test on own frames; add separate own frames to training if needed |
| Hands cover some fret zones | Infer missing zones from neighboring zones |
| Distortion may cause wrong pitch detection | Flag low-confidence notes; if time allows, keep more than one pitch candidate |
| Fingers hide one another | Use audio pitch to narrow the possible positions |
| Hovering fingers look like pressed fingers | Check video only around detected note onsets | 
| Short timeline (1 to 1.5 weeks) | Keep the limited scope; attempt stretch goals only after the main objectives work |
