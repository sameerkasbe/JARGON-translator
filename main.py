print("APP STARTED")
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, text
import json

# load JSON
with open("jargon.json") as f:
    jargon_dict = json.load(f)

# MySQL connection
engine = create_engine("mysql+pymysql://root:Sameer@123@localhost/jargon_app")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TextData(BaseModel):
    text: str

@app.post("/translate")
def translate(data: TextData):
    original = data.text

    words = data.text.split()
    result = []

    for word in words:
        result.append(jargon_dict.get(word.lower(), word))

    output = " ".join(result)

    print("Saving to DB:", original, "→", output)

    #  save TO MySQL
    with engine.connect() as conn:
        conn.execute(
            text("INSERT INTO history (input_text, output_text) VALUES (:i, :o)"),
            {"i": original, "o": output}
        )
        conn.commit()

    return {"result": output}