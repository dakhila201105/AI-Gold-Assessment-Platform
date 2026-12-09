from __future__ import annotations

import json
import os
from typing import Any

import cv2
import numpy as np
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 36 * 1024 * 1024
CORS(app, resources={r"/api/*": {"origins": os.getenv("FRONTEND_ORIGIN", "*")}})

ALLOWED_MIME = {"image/jpeg", "image/png", "image/webp"}
MAX_IMAGES = 4
MAX_IMAGE_BYTES = 8 * 1024 * 1024


def inspect_image(raw: bytes) -> dict[str, Any]:
    arr = np.frombuffer(raw, dtype=np.uint8)
    image = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("One of the uploaded files is not a valid image.")

    height, width = image.shape[:2]
    if width < 160 or height < 160:
        quality = "poor"
    else:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        sharpness = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        brightness = float(np.mean(gray))
        quality = "good" if sharpness >= 80 and 45 <= brightness <= 220 else "fair"
        if sharpness < 25 or brightness < 25 or brightness > 238:
            quality = "poor"

    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    # Broad yellow/gold-like hue band. This is a colour observation, not a metal test.
    gold_mask = cv2.inRange(hsv, np.array([10, 45, 45]), np.array([40, 255, 255]))
    gold_pixel_ratio = float(np.count_nonzero(gold_mask) / gold_mask.size)
    mean_hue = float(np.mean(hsv[:, :, 0]))
    mean_saturation = float(np.mean(hsv[:, :, 1]))
    mean_brightness = float(np.mean(hsv[:, :, 2]))

    edges = cv2.Canny(cv2.cvtColor(image, cv2.COLOR_BGR2GRAY), 60, 150)
    edge_density = float(np.count_nonzero(edges) / edges.size)
    contours, _ = cv2.findContours(gold_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    visible_regions = sum(1 for c in contours if cv2.contourArea(c) >= 80)

    return {
        "width": width,
        "height": height,
        "quality": quality,
        "goldLikeColourRatio": round(gold_pixel_ratio, 4),
        "meanHue": round(mean_hue, 2),
        "meanSaturation": round(mean_saturation, 2),
        "meanBrightness": round(mean_brightness, 2),
        "edgeDensity": round(edge_density, 4),
        "colourRegions": int(visible_regions),
        "limitations": [
            "Colour similarity cannot establish that an item is gold.",
            "Image pixels cannot determine weight without a calibrated scale and reference geometry.",
            "Image colour cannot determine karat or purity; use XRF or an approved assay.",
            "Hallmark text is not read or authenticated by this OpenCV screening endpoint."
        ]
    }


@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "engine": "OpenCV", "claudeEnabled": False})


@app.post("/api/analyze")
def analyze():
    uploads = request.files.getlist("images")
    if not uploads:
        return jsonify({"error": "Upload at least one jewellery image."}), 400
    if len(uploads) > MAX_IMAGES:
        return jsonify({"error": f"Upload no more than {MAX_IMAGES} images."}), 400

    try:
        features = []
        for file in uploads:
            if file.mimetype not in ALLOWED_MIME:
                return jsonify({"error": "Only JPG, PNG and WEBP images are supported."}), 400
            raw = file.read(MAX_IMAGE_BYTES + 1)
            if len(raw) > MAX_IMAGE_BYTES:
                return jsonify({"error": "Each image must be 8 MB or smaller."}), 413
            features.append(inspect_image(raw))

        qualities = [item["quality"] for item in features]
        overall_quality = "poor" if "poor" in qualities else ("fair" if "fair" in qualities else "good")
        gold_ratio = float(np.mean([item["goldLikeColourRatio"] for item in features]))
        avg_saturation = float(np.mean([item["meanSaturation"] for item in features]))
        colour_note = (
            f"OpenCV found a gold-like yellow colour range in approximately {gold_ratio * 100:.1f}% "
            f"of sampled pixels (average saturation {avg_saturation:.1f}/255). Lighting, camera "
            "white balance, coatings and other metals can produce similar colours."
        )

        assessment = {
            "jewelryType": "other",
            "jewelrySubtype": "Type not classified by this screening version",
            "weightEstimate": {
                "minGrams": None, "maxGrams": None, "confidence": 0,
                "basis": "A photograph has no calibrated scale reference; use a verified weighing scale."
            },
            "purityAssessment": {
                "karatMin": None, "karatMax": None, "confidence": 0,
                "colorAnalysis": colour_note,
                "hallmarksDetected": [],
                "hallmarkConfidence": 0
            },
            "authenticityAnalysis": {
                "platingRisk": "uncertain",
                "platingIndicators": ["Image colour alone cannot identify plating."],
                "wearLevel": "not_assessed",
                "structureType": "uncertain",
                "colorConsistency": "visual_measurement_only",
                "surfaceQuality": "image_screening_only"
            },
            "fraudIndicators": {
                "fakeHallmarkRisk": "uncertain",
                "inconsistencies": ["Hallmark OCR and hallmark authentication are not implemented."],
                "overallFraudRisk": "needs_verification"
            },
            "riskLevel": "Needs Verification",
            "riskReasons": [
                "OpenCV performs image measurements only; it does not verify gold composition.",
                "Weight and purity must be independently measured before lending."
            ],
            "confidenceScores": {
                "overall": 0, "weightEstimation": 0, "purityAssessment": 0,
                "authenticityCheck": 0, "fraudDetection": 0
            },
            "finalGuidance": "Needs Verification",
            "guidanceReasons": [
                "Do not approve or reject a loan from this image screening result.",
                "Record verified net gold weight and an approved purity assay."
            ],
            "estimatedLoanValue": None,
            "imageQuality": overall_quality,
            "additionalNotes": (
                "OpenCV local image screening completed. No image was sent to Claude or another "
                "hosted AI API. This is not a gold-authenticity test, purity certificate, weight "
                "measurement, fraud determination or credit decision."
            ),
            "imageFeatures": features
        }
        return jsonify({
            "assessment": assessment,
            "processingLog": [
                "Decoded uploaded images with OpenCV.",
                "Measured image quality, HSV colour statistics, edges and colour-region contours.",
                "No Claude/Anthropic API request was made.",
                "Purity, hallmark authenticity and weight remain unverified."
            ]
        })
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception:
        app.logger.exception("Image screening failed")
        return jsonify({"error": "Image screening failed. Check the backend logs."}), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")), debug=False)
