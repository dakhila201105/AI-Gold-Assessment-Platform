# AI Gold Assessment Platform — OpenCV edition

The React assessment screen sends uploaded jewellery images to a local Python/Flask API. The backend uses OpenCV for image decoding, basic image-quality checks, HSV colour statistics, edge density and colour-region contours. It does **not** call Claude, Anthropic, or another hosted AI model.

## Run the backend

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

The API listens at http://localhost:5000. Health check: http://localhost:5000/api/health.

## Run the React frontend

Run the existing React application using its own package setup. The frontend defaults to http://localhost:5000. To change the API URL, set `window.__GOLD_API_URL__` before mounting the React component.

## API

- `GET /api/health`
- `POST /api/analyze` — multipart form with one to four `images` fields and optional `customerData` JSON.

Supported images: JPG, PNG and WEBP; 8 MB maximum per image.

## Important assessment boundary

OpenCV colour statistics are not proof of gold content. This version intentionally does not infer karat, purity, hallmark authenticity, jewellery weight, fraud, or loan eligibility from pixels. Use a calibrated scale for net weight and an approved assay/XRF process for purity. Hallmark reading/authentication, jewellery-type classification and trained fraud models are not included in this initial OpenCV implementation.

For deployment, set `FRONTEND_ORIGIN` to the exact frontend origin and serve behind HTTPS with authentication, request limits and appropriate file-retention controls.
