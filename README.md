
## AI-Powered Remote Gold Assessment for Lending

---

## 🚀 Overview

We use a full-stack, multi-modal AI system designed to remotely assess gold jewelry for lending purposes. It allows users to upload images (and optionally audio) of gold items using a smartphone, and the system provides intelligent estimates of weight, purity, and authenticity risk.

The goal of this project is to enable financial institutions such as NBFCs to digitize gold loan processing, reduce dependency on physical branches, and improve accessibility in rural and semi-urban regions.

---

## 🎯 Problem Statement

India has one of the largest private gold reserves globally. Gold loans are widely used for quick credit access, but the traditional process has several limitations:

- Requires physical visits to branches  
- Depends on manual evaluation by trained staff  
- Needs expensive equipment like XRF machines  
- Slows down customer onboarding  

👉 We solves this by providing a fully digital, AI-driven gold assessment system.

---

## 🧠 Key Features

### 📸 Computer Vision
- Detects jewelry type (Ring, Chain, Bangle)
- Identifies hallmarks (916, 750, BIS)
- Detects plating and surface wear

### 🎙 Audio Processing
- Tap sound analysis
- Resonance-based material detection
- Frequency and decay pattern evaluation

### ⚖️ Estimation Models
- Weight estimation (range-based)
- Purity estimation (karat range)

### 🔗 Multi-Modal Fusion
- Combines image + audio + logic
- Produces confidence score

### 🚨 Fraud Detection
- Detects fake hallmarks
- Identifies gold-plated items
- Flags inconsistencies

---

## 📊 Output
<img width="1588" height="863" alt="image" src="https://github.com/user-attachments/assets/7f9d63d3-9634-4a96-9862-a95463697291" />
<img width="1576" height="885" alt="image" src="https://github.com/user-attachments/assets/cd8da08c-072f-4b8b-9a5e-d7f278a4c85f" />
<img width="1626" height="889" alt="image" src="https://github.com/user-attachments/assets/50ea65ee-85d1-45ab-a294-cb794398fd0f" />

The system generates:

```json
{
  "jewelry_type": "Bangle",
  "weight_estimate": "58g – 101.1g",
  "purity_estimate": "20K – 24K",
  "authenticity_risk": "Low",
  "confidence_score": 0.78,
  "final_decision": "Pre-Approve"
}
