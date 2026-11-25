from fastapi import FastAPI

app = FastAPI(title="PivotGIS QA/QC API")

@app.get("/api/v1/health")
def health():
    return {"status": "ok"} 