from fastapi import FastAPI
from investigation.routes import router


app = FastAPI(
    title="VISIONINVEST - Investigation Module",
    description="Member 5 - Investigation Management APIs",
    version="1.0.0"
)

app.include_router(router)


@app.get("/")
def home():

    return {
        "project": "VISIONINVEST",
        "module": "Investigation Management",
        "status": "Running"
    }