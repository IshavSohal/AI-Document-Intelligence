# Default port: 8000

import uvicorn
import os
from pydantic import BaseModel
from fastapi import FastAPI, Request
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from app.chunker import parse_document, embed_chunks
from app.database import migrations, add_chunks, retrieve_chunks
from openai import OpenAI

load_dotenv()
port = int(os.getenv("PORT", "8080"))
app = FastAPI(title="AI Document Intelligence")

# Perform DB migration
migrations()

embedding_model = OpenAIEmbeddings() # default model: text-embedding-ada-002
client = OpenAI()

class Path(BaseModel):
    file_path: str

class Prompt(BaseModel):
    prompt: str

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


@app.post("/prompt")
def prompt(request: Prompt):

    prompt = request.prompt
    
    # Embed the prompt
    prompt_embedding = embedding_model.embed_query(prompt)

    request_content = [{"type": "text", "text": f"{prompt} (if present, use the chunks below for reference)"}]

    sources = ""


    # Fetch most relevant chunks from DB
    chunks = retrieve_chunks(prompt_embedding)
    if chunks is not None and len(chunks) > 0:
        for i in range(len(chunks)):
            chunk = chunks[i]
            print(chunk)            
            title = chunk[0]
            page_number = chunk[1]
            content = chunk[2]
            similarity = chunk[3]

            if float(similarity) >= 0.8:
                print("chunk included")
                request_content.append({"type": "text", "text": f"CHUNK {i+1}: {content}"})
                sources += f"Article: {title}, Page Number: {page_number} \n"
            else:
                print("chunk not included")
            print("\n\n")


    # Perform model call, and include the chunks with their metadata
    completion = client.chat.completions.create(
        model="gpt-5-nano",
        messages=[
            {"role": "system", "content": "Use the chunks attached below as a reference when responding."},
            {
                "role": "user",
                "content": request_content
            }
        ],
    )
    response = completion.choices[0].message.content
    response += "\n\nSources:\n---------\n" + sources
    print(response)

    # TODO: return response to calling site
    return {"Response": response}

# Run the app
uvicorn.run(app, host="0.0.0.0", port=port)
