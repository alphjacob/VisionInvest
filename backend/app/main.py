from fastapi import FastAPI

app = FastAPI(
    title="VISIONINVEST API",
    description="AI-Assisted CCTV Investigation Decision Support System",
    version="1.0.0",
)


@app.get("/")
def root():
    return {"message": "VISIONINVEST Backend is running!"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}