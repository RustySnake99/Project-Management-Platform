from fastapi import FastAPI

app = FastAPI(title="Project Management Platform")

@app.get("/status")
def status():
    return {"status": "ok"}