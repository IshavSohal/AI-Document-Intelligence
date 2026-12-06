# Used to write chunks to the database, as well as perform semantic retrieval to obtain chunks from the database
import psycopg
import os
from dotenv import load_dotenv
from langchain_core.documents import Document
from datetime import date
import hashlib

database_host = os.getenv("DATABASE_HOST", "localhost")
database_port = os.getenv("DATABASE_PORT", "5432")
database_user = os.getenv("DATABASE_USER")
database_password = os.getenv("DATABASE_PASSWORD")
database_name = os.getenv("DATABASE_NAME", "document_intelligence")

database_url = f"postgresql://{database_user}:{database_password}@{database_host}:{database_port}/{database_name}"


# Add tables if they do not exist. Should run each time app is started
def migrations():
    try:
        create_extension = "CREATE EXTENSION IF NOT EXISTS vector"
        create_table = """
            CREATE TABLE IF NOT EXISTS document_chunks (
                id TEXT PRIMARY KEY,
                document_name TEXT,
                content TEXT,
                embedding vector(1536),
                date_created DATE,
                page_number INT
            )
            """
        with psycopg.connect(database_url) as conn:
            with conn.transaction():
                conn.execute(create_extension)
                conn.execute(create_table)
    except Exception as e:
        print(e)


def add_chunks(chunks: list[Document], embeddings: list[list[float]]):
    num_chunks = len(chunks)

    # For each chunk, first check whether it is already in the table. If not, add it in
    for i in range(num_chunks):
        try: 
            chunk = chunks[i]
            embedding = embeddings[i]

            # Set the ID to be the hash of the content. Check if it already exists in the DB first
            id = hashlib.sha256(chunk.page_content.encode()).hexdigest()
            with psycopg.connect(database_url) as conn:
                cursor = conn.execute("SELECT id FROM document_chunks WHERE id = %s", (id,))
                res = cursor.fetchone()
                if res != None:
                    raise Exception("ERROR: Chunk already exists")

            title = chunk.metadata["title"] if "title" in chunk.metadata else chunk.metadata["source"] 
            date_today = date.today()

            with psycopg.connect(database_url) as conn:
                conn.execute("INSERT INTO document_chunks VALUES (%s, %s, %s, %s, %s, %s)", (id, title, chunk.page_content, embedding, date_today, chunk.metadata['page']))
            
        except Exception as e:
            print(e)


# Perform semantic search (using cosine similarity) to find the 5 most relevant chunks for a given query.
# NOTE: <=> returns cosine distance, hence the need to subtract
def retrieve_chunks(query_embedding: list[float]):
    try:
        with psycopg.connect(database_url) as conn:
            cursor = conn.execute(
                """
                SELECT document_name, page_number, content, 1 - (embedding <=> %s::vector) AS similarity
                FROM document_chunks
                ORDER BY embedding <=> %s::vector
                LIMIT 5
                """, 
                (query_embedding, query_embedding)
            )
            res = cursor.fetchall()
            if res == None:
                raise Exception("ERROR: No chunks found")
            return res
    except Exception as e:
        print(e)

