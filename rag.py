from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma


PDF_PATH = "documents/leave_policy.pdf"


embeddings = OllamaEmbeddings(
    model="nomic-embed-text"
)
#Its job is to convert text into vectors.


def create_vectorstore():
#creates your Chroma vector database.

    loader = PyPDFLoader(PDF_PATH)

    documents = loader.load()

    text_splitter = RecursiveCharacterTextSplitter(  #breaks your documents into chunks.
        chunk_size=500,
        chunk_overlap=50  #The context is preserved better.
    )

    chunks = text_splitter.split_documents(documents) #Takes the PDF documents and splits them into smaller chunks. each chunks has text and metadata 

    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory="chroma_db"  #This tells Chroma where to store the vector database.
    )

    return vectorstore


def get_retriever(): #Given a question, find the most relevant chunks from Chroma.

    vectorstore = Chroma(
        persist_directory="chroma_db",
        embedding_function=embeddings
    )

    retriever = vectorstore.as_retriever(
        search_kwargs={"k": 3}  #Return the top 3 most relevant chunks.
    )

    return retriever

create_vectorstore()
retriever = get_retriever()



# leave_policy.pdf
#       ↓
#    Load PDF
#       ↓
# Extract text
#       ↓
# Split into chunks
#       ↓
# Create embeddings
#       ↓
# Store in ChromaDB
#       ↓
#     Retriever
#       ↓
# User question
#       ↓
# Find relevant chunks
#       ↓
# LangGraph Agent
#       ↓
# LLM