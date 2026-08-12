from fastapi import FastAPI

app = FastAPI(title="Real-Time Data Sync & Conflict Resolution Engine")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
