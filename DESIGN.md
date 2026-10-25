# Backend
- Python with FastAPI
- Connected to PostgreSQL database using psycopg
- Exposes endpoints used to 
  - Upload documents (PDFs, .txt, etc)
  - Perform model calls
- Upon uploading document
  - Document is processed into plain text, based on the file type
  - Document text is chunked, and each chunk is embedded
  - Chunks are stored in DB
  - Each chunk includes a reference to which document it came from, what page it was on, maybe the line positions as well
- Upon making a model call
  - The query is embedded
  - A semantic search is performed on the chunks in the DB, using the embedded query
  - The most relevant X chunks are obtained, and included in the prompt.
  - Model call is made
  - Result is obtained and returned to the caller
  - References to the chunks are appended to the model call
    - REF: <document_name>, <page_number> (comes from the DB)


# Database
- PostgreSQL with pgvector
- Pgvector used for storing chunk embeddings
- Table: document_chunks
  - id
  - document_name
  - text
  - embedding
  - date_created
  - page_number


# Embedding Model
- ...
- Used to create chunk embeddings and for performing semantic search on Postgres database


# LLM model
- GPT 5.6 Luna


# PDF Parser