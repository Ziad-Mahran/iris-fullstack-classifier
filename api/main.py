import os
import pickle
from contextlib import asynccontextmanager

try:
    import psycopg
except ImportError:  # DB driver optional when no DB is used
    psycopg = None
from fastapi import FastAPI
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv()

DB_URL = os.environ.get("DATABASE_URL")

with open(os.path.join("model", "iris_model.pkl"), "rb") as f:
    model = pickle.load(f)

CLASS_NAMES = ["setosa", "versicolor", "virginica"]


@asynccontextmanager
async def lifespan(_: FastAPI):
    if DB_URL is not None and psycopg is not None:
        with psycopg.connect(DB_URL) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS inferences (
                    id SERIAL PRIMARY KEY,
                    features FLOAT8[] NOT NULL,
                    prediction INT NOT NULL,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
                )
                """
            )
    yield


app = FastAPI(title="Iris API", lifespan=lifespan)


class PredictRequest(BaseModel):
    feature_array: list[float] = Field(
        ...,
        min_length=4,
        max_length=4,
        description=(
            "Exactly 4 iris flower measurements in centimetres, in this order: "
            "[0] sepal length (cm), [1] sepal width (cm), "
            "[2] petal length (cm), [3] petal width (cm)."
        ),
        json_schema_extra={"example": [5.1, 3.5, 1.4, 0.2]},
    )


class PredictResponse(BaseModel):
    prediction: dict[str, int | str] = Field(
        ...,
        description="Prediction result containing the class label (0, 1, or 2) and the species name.",
    )


@app.post("/predict", response_model=PredictResponse)
def predict(payload: PredictRequest):
    prediction = model.predict([payload.feature_array]).tolist()

    if DB_URL is not None and psycopg is not None:
        with psycopg.connect(DB_URL) as conn:
            conn.execute(
                "INSERT INTO inferences (features, prediction) VALUES (%s, %s)",
                (payload.feature_array, prediction[0]),
            )

    return {
        "prediction": {
            "class_id": prediction[0], 
            "class_name": CLASS_NAMES[prediction[0]],
        }
    }