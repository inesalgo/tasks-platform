from fastapi import FastAPI

app = FastAPI(title="Tasks API")


@app.get("/health")
def health():
    return {"status": "ok"}