from __future__ import annotations

from fastapi import APIRouter, UploadFile, File
from fastapi.responses import HTMLResponse
from pathlib import Path
import os
import uuid

from api.text_extract import extract_text
from afp_infer_raw_fixed import predict_raw

router = APIRouter()

MODEL_PATH = Path(os.getenv("AFP_MODEL_PATH", "checkpoints/afp_best.pt"))
DATA_DIR = Path(os.getenv("AFP_DATA_DIR", "data"))

UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "uploads_tmp"))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_MB = float(os.getenv("MAX_FILE_MB", "20"))


def _save_upload(f: UploadFile) -> Path:
    b = f.file.read()
    if len(b) > MAX_FILE_MB * 1024 * 1024:
        raise ValueError(f"File too large (> {MAX_FILE_MB} MB).")

    suffix = Path(f.filename or "").suffix.lower() or ".bin"
    out = UPLOAD_DIR / f"{uuid.uuid4().hex}{suffix}"
    out.write_bytes(b)
    return out


@router.get("/", response_class=HTMLResponse)
def home():
    # UI thuần HTML, không cần template engine
    return HTMLResponse(
        """
<!doctype html>
<html>
<head>
  <meta charset="utf-8" />
  <title>AdapterFusion Compare</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 900px; margin: 40px auto; }
    .card { border: 1px solid #ddd; border-radius: 12px; padding: 18px; }
    .row { display:flex; gap: 12px; margin-top: 10px; }
    .col { flex:1; }
    button { padding: 10px 14px; border-radius: 10px; border: 1px solid #333; cursor: pointer; }
    input[type="file"]{ width:100%; }
    .muted { color:#666; font-size: 13px; }
    pre { white-space: pre-wrap; word-break: break-word; background:#f6f6f6; padding: 12px; border-radius: 10px; }
    .badge { display:inline-block; padding: 4px 10px; border-radius: 999px; background:#eee; }
  </style>
</head>
<body>
  <h2>AdapterFusion Legal Compare</h2>
  <div class="card">
    <p class="muted">Upload 2 files (pdf / docx / txt). The server will extract text and predict contradiction.</p>

    <div class="row">
      <div class="col">
        <label><b>File A</b></label><br/>
        <input id="fileA" type="file" />
      </div>
      <div class="col">
        <label><b>File B</b></label><br/>
        <input id="fileB" type="file" />
      </div>
    </div>

    <div class="row" style="align-items:center;">
      <div class="col">
        <label><input id="cache" type="checkbox" checked /> Use cache embeddings</label>
        <div class="muted">Tip: deploy public thì nên tắt cache để tránh phình file embeddings.</div>
      </div>
      <div>
        <button onclick="doCompare()">Compare</button>
      </div>
    </div>

    <hr/>
    <div id="out" class="muted">Result will appear here.</div>
  </div>

<script>
async function doCompare(){
  const a = document.getElementById("fileA").files[0];
  const b = document.getElementById("fileB").files[0];
  const cache = document.getElementById("cache").checked;

  if(!a || !b){
    document.getElementById("out").innerHTML = "<b>Please choose both files.</b>";
    return;
  }

  const form = new FormData();
  form.append("file_a", a);
  form.append("file_b", b);

  document.getElementById("out").innerHTML = "Running...";

  try{
    const resp = await fetch(`/ui/compare?cache=${cache}`, {
      method: "POST",
      body: form
    });

    const data = await resp.json();
    if(!resp.ok){
      document.getElementById("out").innerHTML = `<b>Error:</b> <pre>${JSON.stringify(data, null, 2)}</pre>`;
      return;
    }

    const label = data.label === 1 ? "CONTRADICTORY" : "NON-CONTRADICTORY";
    const conf = (data.confidence * 100).toFixed(2) + "%";

    document.getElementById("out").innerHTML = `
      <div class="row">
        <div class="col"><span class="badge"><b>Label:</b> ${label}</span></div>
        <div class="col"><span class="badge"><b>Confidence:</b> ${conf}</span></div>
        <div class="col"><span class="badge"><b>prob_yes:</b> ${data.prob_yes.toFixed(4)}</span></div>
        <div class="col"><span class="badge"><b>prob_no:</b> ${data.prob_no.toFixed(4)}</span></div>
      </div>
      <h4>Preview A</h4>
      <pre>${escapeHtml(data.text_a_preview || "")}</pre>
      <h4>Preview B</h4>
      <pre>${escapeHtml(data.text_b_preview || "")}</pre>
    `;
  }catch(e){
    document.getElementById("out").innerHTML = `<b>Exception:</b> <pre>${e}</pre>`;
  }
}

function escapeHtml(text){
  return text
    .replaceAll("&","&amp;")
    .replaceAll("<","&lt;")
    .replaceAll(">","&gt;");
}
</script>

</body>
</html>
        """
    )


@router.post("/ui/compare", response_class=HTMLResponse)
def ui_compare(
    file_a: UploadFile = File(...),
    file_b: UploadFile = File(...),
    cache: bool = True,
    preview_chars: int = 400,
):
    if not MODEL_PATH.exists():
        return HTMLResponse(f"<h3>Model not found: {MODEL_PATH}</h3>", status_code=500)
    if not DATA_DIR.exists():
        return HTMLResponse(f"<h3>Data dir not found: {DATA_DIR}</h3>", status_code=500)

    path_a = path_b = None
    try:
        path_a = _save_upload(file_a)
        path_b = _save_upload(file_b)

        text_a = extract_text(path_a)
        text_b = extract_text(path_b)

        res = predict_raw(
            model_path=MODEL_PATH,
            data_dir=DATA_DIR,
            s1=text_a,
            s2=text_b,
            cache=cache,
        )

        prob_no = float(res["prob_no"])
        prob_yes = float(res["prob_yes"])
        label = 1 if prob_yes >= prob_no else 0
        conf = max(prob_yes, prob_no)

        # trả JSON cho JS phía client
        from fastapi.responses import JSONResponse
        return JSONResponse(
            {
                "label": label,
                "confidence": conf,
                "prob_yes": prob_yes,
                "prob_no": prob_no,
                "id1": res.get("id1"),
                "id2": res.get("id2"),
                "text_a_preview": text_a[:preview_chars],
                "text_b_preview": text_b[:preview_chars],
            }
        )

    except Exception as e:
        from fastapi.responses import JSONResponse
        return JSONResponse({"detail": str(e)}, status_code=400)
    finally:
        for p in [path_a, path_b]:
            try:
                if p and Path(p).exists():
                    Path(p).unlink()
            except Exception:
                pass
