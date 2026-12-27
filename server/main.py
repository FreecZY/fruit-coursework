from fastapi import FastAPI, File, UploadFile, HTTPException
from ultralytics import YOLO
import cv2
import numpy as np
from typing import Optional

app = FastAPI(title="Apple Detection API")
model = YOLO("weights/best.pt")

SIZE_CATEGORIES = {
    "S": (0, 1000), "M": (1000, 3000),
    "L": (3000, 10000), "XL": (10000, 10**9)
}

def classify_size(area_px: float) -> str:
    for label, (min_a, max_a) in SIZE_CATEGORIES.items():
        if min_a <= area_px < max_a:
            return label
    return "unknown"

@app.post("/detect")
async def detect(file: UploadFile = File(...)):
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    img: Optional[np.ndarray] = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    if img is None:
        raise HTTPException(status_code=400, detail="Не удалось прочитать изображение")
    
    results = model(img, conf=0.5)
    
    detections = []
    for r in results:
        if r.boxes is None:
            continue
        for box in r.boxes:
            cls_id = int(box.cls[0])
            cls_name = model.names[cls_id]
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            conf = float(box.conf[0])
            w = x2 - x1
            h = y2 - y1
            area = w * h
            size_label = classify_size(area) if cls_name == "apple" else None
            detections.append({
                "class": cls_name, "confidence": round(conf, 3),
                "bbox": {"x1": round(x1), "y1": round(y1),
                         "x2": round(x2), "y2": round(y2)},
                "width_px": round(w), "height_px": round(h),
                "area_px2": round(area), "size": size_label
            })
    
    apple_counts = {"S": 0, "M": 0, "L": 0, "XL": 0}
    for d in detections:
        if d["class"] == "apple" and d["size"]:
            apple_counts[d["size"]] += 1
    
    return {
        "total_objects": len(detections),
        "apples_total": sum(1 for d in detections if d["class"] == "apple"),
        "apples_by_size": apple_counts,
        "detections": detections
    }

@app.get("/")
async def root():
    return {"status": "ok", "model": "YOLOv8n-fruit"}