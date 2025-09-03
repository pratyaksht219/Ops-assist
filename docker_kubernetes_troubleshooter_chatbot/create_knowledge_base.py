from langchain_community.document_loaders import TextLoader, DirectoryLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

DATA_LOADER_PATH = "/Users/pratyakshtrivedi/Developer/docker_kubernetes_troubleshooter_chatbot/troubleshooting_docs"
DB_PATH = "/Users/pratyakshtrivedi/Developer/docker_kubernetes_troubleshooter_chatbot/db"
# step1: load the data
def load_data(path: str = DATA_LOADER_PATH):
    loader = DirectoryLoader(path=path,
                             glob="**/*.txt",
                             loader_cls=TextLoader)
    documents = loader.load()
    if not documents:
        raise ValueError("No documents found in the given path!")
    print(f"📄 Loaded {len(documents)} documents")
    return documents

# step2: split the data
def split_data(corpus: list):
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000,
                                              chunk_overlap=200)
    chunks = splitter.split_documents(corpus)
    print(f"✂️ Split into {len(chunks)} chunks")
    return chunks

# step3: get the embedding model
def get_embeddings_model():
    return HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

# step4: generate embeddings and create, save and load the vector store
def get_vector_store(chunks: list):
    embeddings_model = get_embeddings_model()
    vector_store = FAISS.from_documents(documents=chunks, embedding=embeddings_model)
    vector_store.save_local(DB_PATH)
    print(f"✅ VectorStore saved at {DB_PATH}")
    return vector_store


# 1. Load documents
docs = load_data()
# 2. Split into chunks
chunks = split_data(docs)
# 3. Generate embeddings and build vector store
vectorstore = get_vector_store(chunks)