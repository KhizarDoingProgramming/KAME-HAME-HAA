```markdown
# 🔥 dbz-realtime-simulator

<p align="center">
  <img src="https://img.shields.io/badge/Vibe-Certified-ff69b4.svg?style=for-the-badge" alt="Vibe Check Passed">
  <img src="https://img.shields.io/badge/Built%20By-MUSTAFA-blueviolet?style=for-the-badge" alt="Mustafa Built This">
  <img src="https://img.shields.io/badge/Maintained%20By-KhizarDoingProgramming-orange?style=for-the-badge" alt="GitHub Username">
</p>

### 👁️👄👁️ Look at me... I am the Super Saiyan now.

Imagine sitting in front of your webcam, putting your hands together, and the whole room literally darkens before a blinding 3D procedural energy beam blasts straight through the screen. Yeah, this script actually does that. No cheap PNG files pasted onto the screen. Just pure, mathematical, frame-rumbling DBZ energy running at a flawless 60 FPS.

Built 100% solo because nobody else could match the power level.

---

## ✨ Features That Hit Different

* **💇‍♂️ Flawless Hair Scaling:** The hair locks onto your skull and automatically adjusts its size whether you move closer, further away, or tilt your head. Absolute cinema.
* **🌌 Dynamic Environment Dimming:** When you drop into a stance, the screen goes dark blue. The environment literally folds under your pressure.
* **🔮 Pure Procedural Ki Sphere:** A white-hot plasma core grows between your palms, pulsing with random electric arcs while your camera rumbles.
* **💥 3D Camera-Forward Blast:** Slam your hands apart and trigger an instantaneous, hyper-energetic screen flash that sends concentric energy layers shooting straight at the viewer's face.

---

## 🛠️ Tech Stack (The Sauce)

* **Python 3.14.5** (Living in the future)
* **OpenCV** (Mathematical vector geometry wizardry)
* **MediaPipe Tasks API** (Machine learning that actually tracks the hands and skull flawlessly)
* **Pygame Mixer** (For the bass-boosted sound design)

---

## 🚀 Get Cooking (Quick Start)

### 1. Yoink the Dependencies
Make sure you have your virtual environment set up and run:
```bash
pip install opencv-python mediapipe pygame numpy

```

### 2. Grab the AI Weight Tasks (Mandatory)

MediaPipe needs its brain files in the exact same directory as your script. Run these commands in your terminal to download them instantly:

```bash
wget [https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task](https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task)
wget [https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task](https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task)

```

### 3. Drop Your Assets

Make sure your directory looks exactly like this:

```text
├── dbz_simulator.py
├── hairs.png
├── hand_landmarker.task
├── face_landmarker.task
├── kamehameha_charge.mp3
└── kamehameha_release.mp3

```

### 4. Run It Flex It

```bash
python dbz_simulator.py

```

---

## 🎮 How to Play (Don't Skill Issue)

1. **Base Form:** Look at the screen. Your hair is attached. You are chill.
2. **The Charge (`KA...ME...HA...`):** Cup your hands closely together (wrist distance < 100px). The screen will dim, and the ball will start surging. Keep them held to charge it up.
3. **The Release (`!!! HAAA !!!`):** Push or slam your hands wide apart. The sphere explodes into a massive 3D forward-facing laser beam.
4. **Exit:** Smash `Q` on your keyboard to close.

---

## 👑 Main Character Energy

This entire project was coded, calibrated, and finalized by **MUSTAFA** alone.
Feel free to drop a ⭐ if this code cleared your acne, fixed your posture, and turned you Super Saiyan.

* **GitHub:** [@KhizarDoingProgramming](https://www.google.com/search?q=https://github.com/KhizarDoingProgramming)

```

```