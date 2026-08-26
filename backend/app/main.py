from fastapi import FastAPI

app = FastAPI(
    title="NetSage AI",
    description="AI-powered network troubleshooting and diagnosis platform",
    version="0.1.0",
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "healthy"}