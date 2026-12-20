# AURELORA AI — v1.0

**“Born from Code. Built through Knowledge. Evolved through Learning.”**  
Core Philosophy: **“Intelligence with Purpose.”**

AURELORA AI is a modular, **100% offline-first** personal artificial intelligence project built in **pure Python 3 standard library** (zero external AI APIs, zero pretrained downloaded models, zero cloud dependency) for **Android 12 (ARM64 / aarch64, ~4 GB RAM) + Termux**.

Supported initial languages: **Bangla (বাংলা)**, **English**, and **Chinese (中文)**.

---

## 1. Quick Start in Termux (Android)

1. Unzip the downloaded archive in Termux:
   ```bash
   pkg update -y && pkg install -y unzip python
   unzip AURELORA_AI_v1.0.zip
   cd AURELORA_AI
   ```
2. Run the setup check and self-test suite:
   ```bash
   bash setup_termux.sh
   ```
3. Launch AURELORA AI:
   ```bash
   python3 main.py
   ```

## 2. Useful Built-in Commands

- `/help` — Show all commands
- `/status` — Show uptime, peak RAM (MB), DB fact count, vocab size, and module health
- `/remember <text>` — Save an approved note to persistent long-term memory (passwords/PINs/OTPs are automatically blocked)
- `/memory` — Inspect stored long-term memories
- `/forget <id>` — Delete a memory entry by ID
- `/translate <bn|en|zh> <text>` — Offline dictionary & rule-based translation
- `/train` — Validate datasets and train the from-scratch Naive Bayes intent classifier
- `/nn-demo` — Run the Phase 10 tiny neural-network (pure-Python MLP) XOR experiment
- `/errors` — Inspect recent logged errors
- `/export` — Export the current session transcript to `storage/conversations/`
- `/exit` — Save vocabulary and exit cleanly

## 3. Building an Android APK via GitHub Actions

This repository includes:
- `android_app.py` (lightweight dark-themed Kivy UI wrapping the exact same offline `AureloraController`)
- `buildozer.spec` (configured for `arm64-v8a`)
- `.github/workflows/build_apk.yml` (runs all unit tests first, then builds the debug APK on GitHub's Ubuntu runner)

Steps:
1. Create a new GitHub repository and push all files inside `AURELORA_AI/`.
2. Open the **Actions** tab on GitHub and wait for **Build AURELORA AI Android APK** to finish (or trigger it manually via *Run workflow*).
3. Download `AURELORA-AI-v1.0-APK` from the workflow **Artifacts** section and install it on your Android phone.

> **Engineering Honesty Note:** The core AI engine uses transparent rule-based logic, SQLite knowledge storage, a from-scratch Naive Bayes intent classifier, dictionary translation, safe AST-based Python analysis, and a tiny educational neural network (`learning/neural_net.py`). It is **not** a large-scale pretrained LLM. Whenever AURELORA does not know an answer, it explicitly reports `unknown` instead of guessing.
