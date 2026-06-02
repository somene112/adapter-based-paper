from __future__ import annotations

import os
import uuid
from pathlib import Path
from typing import Optional
from api.ui import router as ui_router

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse

from api.text_extract import extract_text
from afp_infer_raw_fixed import predict_raw  # dùng bản tối ưu cache/reverse map


APP_TITLE = "AdapterFusion Legal Compare API"
app = FastAPI(title=APP_TITLE)
app.include_router(ui_router)

# cấu hình bằng env cho tiện deploy
MODEL_PATH = Path(os.getenv("AFP_MODEL_PATH", "checkpoints/afp_best.pt"))
DATA_DIR = Path(os.getenv("AFP_DATA_DIR", "data"))

UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "uploads_tmp"))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_MB = float(os.getenv("MAX_FILE_MB", "20"))  # limit 20MB mặc định


def _save_upload(f: UploadFile) -> Path:
    # check size (best-effort): đọc bytes một lần
    b = f.file.read()
    if len(b) > MAX_FILE_MB * 1024 * 1024:
        raise HTTPException(status_code=413, detail=f"File too large (> {MAX_FILE_MB} MB).")

    # reset pointer not needed because we already have bytes
    suffix = Path(f.filename or "").suffix.lower() or ".bin"
    out = UPLOAD_DIR / f"{uuid.uuid4().hex}{suffix}"
    out.write_bytes(b)
    return out


@app.get("/health")
def health():
    return {
        "status": "ok",
        "model_path_exists": MODEL_PATH.exists(),
        "data_dir_exists": DATA_DIR.exists(),
    }


@app.post("/compare")
def compare(
    file_a: UploadFile = File(...),
    file_b: UploadFile = File(...),
    cache: bool = True,
    preview_chars: int = 400,
):
    # sanity checks
    if not MODEL_PATH.exists():
        raise HTTPException(status_code=500, detail=f"Model not found: {MODEL_PATH}")
    if not DATA_DIR.exists():
        raise HTTPException(status_code=500, detail=f"Data dir not found: {DATA_DIR}")

    path_a = path_b = None
    try:
        path_a = _save_upload(file_a)
        path_b = _save_upload(file_b)

        text_a = extract_text(path_a)
        text_b = extract_text(path_b)

        # gọi inference raw (AFP)
        res = predict_raw(
            model_path=MODEL_PATH,
            data_dir=DATA_DIR,
            s1=text_a,
            s2=text_b,
            cache=cache,
        )

        # post-process label/conf
        prob_no = float(res["prob_no"])
        prob_yes = float(res["prob_yes"])
        label = 1 if prob_yes >= prob_no else 0
        conf = max(prob_yes, prob_no)

        return JSONResponse(
            {
                "label": label,                 # 1=contradictory, 0=non-contradictory
                "confidence": conf,
                "prob_yes": prob_yes,
                "prob_no": prob_no,
                "id1": res.get("id1"),
                "id2": res.get("id2"),
                "text_a_preview": text_a[:preview_chars],
                "text_b_preview": text_b[:preview_chars],
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        # dọn file tạm
        for p in [path_a, path_b]:
            try:
                if p and Path(p).exists():
                    Path(p).unlink()
            except Exception:
                pass
