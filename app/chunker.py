# Used to parse documents and obtain chunks from them

import os
from pathlib import Path
from dotenv import load_dotenv

from pypdf import PdfReader
import pdfplumber
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings

load_dotenv()
token_per_chunk = int(os.getenv("TOKENS_PER_CHUNK", "1024"))
char_to_token = int(os.getenv("CHAR_TO_TOKEN", "1024")) 
chunk_overlap = int(os.getenv("CHUNK_OVERLAP", "256")) 
chunk_size = token_per_chunk * char_to_token

embedding_model = OpenAIEmbeddings() # default model: text-embedding-ada-002

# Used to parse a document into chunks (each Document object returned is a chunk)
def parse_document(file_path: str) -> list[Document]:
    try:
        # Check file type, based on extension (supported: txt, pdf, md). Only pdf needs additional parsing
        p = Path(file_path)
        ext = p.suffix
        chunks = []

        if ext == ".pdf":
            # Load PDF into one Document per page
            loader = PyPDFLoader(file_path, extraction_mode="layout")
            pages = loader.load()

            # Split into chunks. The chunk_size here is a hard limit, meaning that a chunk can never exceed it
            # The chunker will aim to create chunks of size `chunk_size`. If a chunk gets too large, it will look for one
            # of the seperators in the chunk, and end the chunk at one of those. If none of those seperators is found, 
            # it will impose a hard cutoff at exactly `chunk_size`, which could potentially cut a word in half, or a 
            # sentence
            splitter = RecursiveCharacterTextSplitter(
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap,
                separators=["\n\n", ".", "!", "?", ". ", "! ", "? "] # prevents multi-line sentences from being split betweent two chunks
            )
            chunks = splitter.split_documents(pages)
            # print(chunks[4])

            # TODO: Look for chunks that have a sentence split across two pages. This occurs when a chunk's text content does
            # not end in a period (sentence is cut off between curr chunk and next chunk). In such a scenario, create a 
            # new Document object that merges these two chunks into one
            # Based on the separators above, and the larger chunk size (2048 chars), if a chunk does not end in a period
            # it is guaranteed that a sentence has been split across two pages. A sentence that is entirely within a single
            # page cannot be split across two chunks (based on separators)
            # new_chunks = []
            # for i in range(len(chunks)):
            #     curr_chunk = chunks[i]

            #     if i != len(chunks) - 1 and curr_chunk.page_content[-1] != ".":
            #         print("split sentence found: ", i)
            #         next_chunk = chunks[i+1]
            #         print(curr_chunk)
            #         print(next_chunk)
            #         print("\n\n\n")
                    
            #         # Create new chunk, by stripping the first `chunk_overlap` chars from next_chunk,
            #         # and adding the remainder to the end of curr_chunks text content
            #         merged_text = curr_chunk.page_content + "\n\n" + next_chunk.page_content[200:]                        
            #         new_chunk = Document(page_content=merged_text, metadata=curr_chunk.metadata)
            #         new_chunks.append(new_chunk)

            #         # Skip the next chunk so it isnt included again
            #         i += 1
                
            #     else:
            #         # Reached only when the above conditions ar
            #         new_chunks.append(curr_chunk)        

            #print(len(chunks))
                                
        return chunks

    except FileNotFoundError:
        print("File does not exist")

    except Exception as e:
        print(e)


# Used to obtain embeddings from chunks
def embed_chunks(chunks: list[Document]) -> list[list[float]]:
    try:
        chunk_text = [chunk.page_content for chunk in chunks]
        vector_embeddings = embedding_model.embed_documents(chunk_text)
        return vector_embeddings
    except Exception as e:
        print(e)



if __name__ == "__main__":
    chunks = parse_document("../documents/Mastery_sample.pdf")
    embeddings = embed_chunks(chunks)
    # print(embeddings)
    text = parse_document("../documents/MrBeast.pdf")
    # print(text)