# Default port: 8000

from fastapi import FastAPI, Request
from dotenv import load_dotenv
import uvicorn
import os
from app.chunker import parse_document, embed_chunks
from app.database import migrations, add_chunks
from pydantic import BaseModel

load_dotenv()
port = int(os.getenv("PORT", "8080"))
app = FastAPI(title="AI Document Intelligence")

# Perform DB migration
migrations()

class Path(BaseModel):
    file_path: str


@app.post("/upload")
def upload(request: Path):

    file_path = request.file_path

    # Parse file path
    file_path = file_path.strip()
    if len(file_path) == 0:
        return

    # Call helper function to parse and chunk document
    chunks = parse_document(file_path)

    # Call helper function to obtain embeddings for chunks
    embeddings = embed_chunks(chunks)

    # Call helper function to write chunks into the DB
    res = add_chunks(chunks, embeddings)

    # TODO: return response to calling site
    return {"path": file_path}


@app.get("/prompt/{prompt}")
def prompt(prompt: str):
    return {"prompt": prompt}
    # TODO: call helper to embed the prompt

    # TODO: call helper to fetch chunks from DB

    # TODO: perform model call

    # TODO: return response to calling site

# Run the app
uvicorn.run(app, host="0.0.0.0", port=port)
