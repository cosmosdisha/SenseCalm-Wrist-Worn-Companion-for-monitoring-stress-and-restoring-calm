# SenseCalm 🧘‍♂️⚡

> **A Wearable Device & Real-Time Web Ecosystem for Active Stress Relief** - *SenseCalm doesn't just watch the fire; it provides the physical intervention to put it out. By pairing a smart wristband with an interactive website, we give individuals the tools to reclaim their peace in an always-on, buzzing world.*

---

## 👁️ The Vision & The Gap

We live in a high-pressure world of constant connectivity. While we have treatments for physical pain, we lack intuitive tools for the daily, silent killer: **stress**. 

Current smartwatches are entirely **passive**—they track data and simply tell you that you are having a bad day. **SenseCalm is an active intervention.** The moment stress is detected, it deploys physical, science-backed relief to manually override your nervous system.

---

## ⚙️ Core System Architecture

The project functions as a seamless, closed loop:  
`Wearable Sensors ➔ AI Inference ➔ Web Dashboard ➔ Haptic Intervention`

### 1. Smart Sensing (The Wearable Wristband)
* **The PPG Sensor:** Our window into your heart’s rhythm, capturing precise millisecond timing between beats.
* **The Accelerometer (The Guard):** Prevents false positives. If you run for a bus, the AI sees the movement and says, *"This is physical exercise, not emotional stress,"* keeping the system highly reliable.
* **ESP32 Microcontroller:** The hardware brain on the wristband that streams data to your screen while instantly executing physical vibration patterns.

### 2. The AI Brain (LSTM Neural Network)
* **Temporal Memory:** Uses a specialized LSTM neural network to analyze historical heartbeat patterns over a 30-second sliding timeline.
* **Personalized Baseline:** The system calibrates to *your* unique body during the first 30 seconds. Stress is defined mathematically as a clear deviation from your personal average.

---

## 🎨 Interface Science & Experience (The Website)

The frontend is built around cognitive psychology, using visuals to help you relax the moment you look at the screen.

### 🔮 The Living Orb (Home Page)
* **Visual Entrainment:** Instead of cold numbers, you are met with a morphing 3D sphere. Based on *Soft Fascination Theory*, watching this organic, flowing motion lowers brain cortisol levels and allows your mind to safely "idle" within 60 seconds.

### 📊 The Biological Dashboard (Insights Page)
* **Live PPG Graph:** Your heart's live signature, proving the system is listening to you every millisecond.
* **Energy State (%):** Powered by Heart Rate Variability (HRV). High percentage means you are flexible and recovered; low means you are running on empty.
* **Restlessness Graph:** A "Fidget-Tracker" that maps bodily micro-tremors, catching physical anxiety even if your mind is trying to stay still.
* **Radar Chart:** Provides a 360-degree graphical view of your internal balance across Sleep, Focus, and Recovery metrics.

---

## ⚡ The 6 Neural Programs (The Haptics Page)

When stress triggers, the wristband deploys **6 specific Neural Programs**. These science-backed vibrations target the Vagus Nerve, tricking your body into switching from *Fight-or-Flight* into *Rest-and-Digest* mode:

* **Deep Calm:** A slow, 0.1Hz pulse that mimics clinical resonant breathing to force your heart to slow down.
* **Deep Work:** A steady, mid-frequency hum that acts like physical white noise to lock you into a flow state.
* **Night Drift:** Fading, gentle pulses that mimic the natural rhythm of a person drifting off to sleep.
* **Somatic Anchor:** A heavy, rhythmic beat that acts as a grounding "second heartbeat" during high anxiety.
* **The Spark:** Short, sharp staccato bursts to act as a cognitive system reset against brain fog.
* **Daily Flow:** A gentle, barely-there background rhythm to stabilize your nervous system during a busy day.

---

## 🎵 The Resources Lounge (Total Ecosystem)

* **Multimodal Relief:** Because true recovery sometimes requires more than just physical vibration, this page acts as a curated oasis. It aggregates specialized Spotify and YouTube links providing Binaural Beats and Atmospheric Visuals, turning SenseCalm into a complete somatic ecosystem of sound, sight, and touch.

---

## 🛡️ Guardrails

* **Edge Privacy:* Biometric data is completely transient—it exists only in volatile memory during your live session and is never permanently stored.
* **Prototype Status:** Developed as a highly functional software-hardware engineering prototype focused on low-latency response and data intelligence, rather than industrial retail packaging.
