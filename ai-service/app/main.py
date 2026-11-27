from fastapi import FastAPI

app = FastAPI(
    title="CareerMatch AI Service",
    description="AI-powered career matching and analysis service",
    version="0.1.0"
)

@app.get("/health")
def health_check():
    return {
        "status": "UP",
        "service": "careermatch-ai-service"
    }