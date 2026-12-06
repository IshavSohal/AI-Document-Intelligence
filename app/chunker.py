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
token_per_chunk = int(os.getenv("TOKENS_PER_CHUNK", 1024))
char_to_token = int(os.getenv("CHAR_TO_TOKEN", 4)) 
chunk_overlap = int(os.getenv("CHUNK_OVERLAP", 256)) 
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

            sentence_seperator_patterns = [r"\.", r"\?", r"\!"] 
            sentence_endings = {".", "?", "!", "-", "‐"} # sometime sections end with dashed lines, we dont want to merge two unrelated sections

            for page in pages:
                for line in page.page_content.split('\n'):
                    if len(line) >= 5 and all(ord(c) > 127 for c in line.strip()):
                        print([hex(ord(c)) for c in line.strip()])
                        break

            # This will process each PDF page into chunks, independently of one another. 
            # It will use seperators to split a page into sections in the following order: \n\n, 5+ dashes, ., ? and !
            # It will first try to split the page up using "\n\n" (paragraph break). If there is no paragraph break in the
            # page, it will then move to the next seperator (5+ dashes), and split the page into sections using that seperator, 
            # and so on
            # Once the page is split into sections, the the splitter will compare the size of each section with the chunk
            # target, chunk_size (currently set to 2048 chars). If a section exceeds this target size, it is recursively split
            # into smaller sections, using the same seperators (apart from the ones that were already exhaused in the outer splitting).
            # Then, the splitter would identify adjacent (smaller) sections that, together, would be smaller than the target
            # size. These sections would then be merged into a larger section. 
            # From here, the splitter will compare adjacent pairs of the remaining sections. If there is a pair of adjacent sections that,
            # together, are less than the target size, the splitter will merge them into a single section.
            # Finally, the final sections are constructed into chunks. The splitter will start combining sections from start to end,
            # until adding another section will cause the target to be exceeded. At this point, a chunk has been created.
            # For the subsequent chunk, we have to conisder the chunk overlap. The splitter will attempt to retain at most chunk_overlap
            # (in this case 200) characters from the end of the previous chunk. It will go over the previous chunk, and remove the sections
            # in it from the beginning, until the section(s) remaining is under chunk_overlap chars (or equal). These section(s) are then added
            # to the front of the next chunk. In the case where adding the section(s) obtained to the next chunk cause it to exceed the target
            # size, sections from within the retained overlap are dropped, one by one, until it can fit. If not then there would not be any chunk
            # overlap
            # Note: sections that are recursively processed will not have any overlapping with the sections before/after them
            splitter = RecursiveCharacterTextSplitter(
                chunk_size=chunk_size, # 2048 chars
                chunk_overlap=chunk_overlap, # 200 chars
                is_separator_regex=True,  #, r"[‐-]{5,}"
                separators=["\n\n", *sentence_seperator_patterns], # prevents multi-line sentences from being split betweent two chunks
                keep_separator="end"
            )
            chunks = splitter.split_documents(pages)

            # Look for chunks that have a sentence split across two pages. This occurs when a chunk's text content does
            # not end in a ".", "?" or "!" (sentence is cut off between curr chunk and next chunk). In such a scenario, create a 
            # new Document object that merges these two chunks into one
            # Based on the separators above, and the larger chunk size (2048 chars), if a chunk does not end in a period
            # it is guaranteed that a sentence has been split across two pages. A sentence that is entirely within a single
            # page cannot be split across two chunks (based on separators)
            new_chunks = []
            i = 0
            while i < len(chunks):
                # TODO: for each chunk, strip away the excess newlines
                curr_chunk = chunks[i]
                curr_content = curr_chunk.page_content.rstrip()

                if i < len(chunks) - 1 and curr_content[-1] not in sentence_endings:
                    # print("\nsplit sentence found: ", i)
                    # print("last char is: ", curr_chunk.page_content[-1])
                    next_chunk = chunks[i+1]
                    next_content = next_chunk.page_content.rstrip()
                    # print("current chunk:")
                    # print(curr_chunk)
                    # print("next chunk: ")
                    # print(next_chunk)
                    
                    
                    # Create new chunk, by stripping the first `chunk_overlap` chars from next_chunk,
                    # and adding the remainder to the end of curr_chunks text content. 
                    merged_text = curr_content + "\n" + next_content                       
                    new_chunk = Document(page_content=merged_text, metadata=curr_chunk.metadata)
                    #new_chunk.replace("\n", " ")
                    # print("new chunk:")
                    # print(new_chunk)
                    # print("\n\n\n")
                    new_chunks.append(new_chunk)

                    # TODO: if this chunk consists of a dashed-line seperator (ex. "----") somewhere in the middle (not at start 
                    # or end), split it into two chunks (i.e. two seperate document objects)

                    # Skip the next chunk, since we just combined it with the current chunk
                    i += 1
                else:
                    #curr_chunk = curr_chunk.replace("\n", " ")
                    # Reached only when the above conditions ar
                    new_chunks.append(curr_chunk)    

                    # TODO: if this chunk consists of a dashed-line seperator (ex. "----") somewhere in the middle (not at start 
                    # or end), split it into two chunks (i.e. two seperate document objects)
                    
                i += 1    


            # TODO: split remaining chunks on section seperators, like "---" for example. Combine the botttom part with
            # the next chunk, if there is any
            for chunk in new_chunks:
                print("CHUNK: ", chunk)
                print("\n\n\n")


            # print(len(chunks))
            
            # print(chunks)
                                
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
    chunks = parse_document("../documents/Street_Robberies.pdf")
    #chunks = parse_document("../documents/Mastery_sample.pdf")
    #embeddings = embed_chunks(chunks)
    # print(embeddings)
    #text = parse_document("../documents/MrBeast.pdf")
    # print(text)