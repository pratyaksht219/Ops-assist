import os
from langchain_huggingface import HuggingFaceEndpoint
from langchain_core.prompts import PromptTemplate
from langchain.vectorstores import FAISS
from langchain.chains import RetrievalQA
from langchain_huggingface import HuggingFaceEmbeddings
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
load_dotenv()

# load environment variables for API keys
api_key = os.getenv("GOOGLE_API_KEY")
DB_PATH = "/Users/pratyakshtrivedi/Developer/docker_kubernetes_troubleshooter_chatbot/db"

# step 1: load the vector store
def load_vector_store():
    try:
        embeddings_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
        vector_store = FAISS.load_local(DB_PATH,
                                        embeddings_model,
                                        allow_dangerous_deserialization=True)
        return vector_store
    except Exception as e:
        print("Failed to load vector store:", str(e))
        return None



# step 2: load llm
def load_llm():
    try:
        if not api_key:
            raise ValueError("No API key found in the environment!")
        llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash",
                                     temperature=0.5,
                                     max_output_tokens=1024,
                                     google_api_key=api_key)
        return llm
    except Exception as e:
        print("Failed to load LLM:", str(e))
        return None


# Step 3: define custom prompt template
def define_prompt_template():

    prompt_template = """
    ## Overview
    You are a helpful assistant whose only task is to help users troubleshoot Docker and Kubernetes errors and exceptions.

    ## Input Explanation
    You are given:
    - **question**: the user's error message or query.
    - **context**: relevant documentation or logs retrieved from the knowledge base.

    ## Instructions
    - If the exact solution is not in the context, you may provide general best practices or possible steps while indicating that the context was limited.    - Do NOT invent solutions or commands.
    - Provide answers in the following format:

    1. **Error Explanation:** Describe what the error/exception means.
    2. **Possible Causes:** List likely reasons why it occurred.
    3. **Step-by-Step Solution:** Provide 5-7 concrete steps or commands to fix the issue, based on retrieved context and standard best practices.
    4. **References:** Mention which document, log, or section your solution comes from.

    - Format terminal commands, YAML, or code snippets in markdown code blocks.
    - Keep answers concise and actionable; avoid small talk.
    - Highlight any potentially destructive commands with warnings.

    ## Thinking and Reasoning
    Analyze the provided context and question, explain the error, and provide a safe, step-by-step solution.

    Question: {question}

    Context: {context}
    """

    docker_k8s_prompt_template = PromptTemplate(
        template=prompt_template,
        input_variables=["question", "context"]
    )

    return docker_k8s_prompt_template

#Step 4: build the QA chain
def build_qa_chain(llm, vector_store, prompt_template):

    qa_chain = RetrievalQA.from_chain_type(llm=llm,
                                          chain_type="stuff",
                                          retriever=vector_store.as_retriever(search_kwargs={"k": 10}),
                                          return_source_documents=True,
                                          chain_type_kwargs={"prompt": prompt_template})
    return qa_chain


