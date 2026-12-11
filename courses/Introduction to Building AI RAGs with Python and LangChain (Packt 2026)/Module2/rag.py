from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from langchain.messages import HumanMessage, SystemMessage
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_community.document_loaders import PyPDFDirectoryLoader, DirectoryLoader, TextLoader

import warnings
warnings.filterwarnings("ignore")

load_dotenv()
directory = "My Documents"
# Invoke the LLM
llm = ChatGoogleGenerativeAI(model='gemini-3.5-flash-lite')

# Load Documents
pdf_loader = PyPDFDirectoryLoader(directory)
pdf_docs = pdf_loader.load()

text_loader = DirectoryLoader(directory, glob="**/*.txt", loader_cls=TextLoader)
text_docs = text_loader.load()

docs = pdf_docs + text_docs

# Creating embeddings and vector store
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
vector_store = InMemoryVectorStore(embeddings)
vector_store.add_documents(docs)

# Get user query
user_query = input('Enter your query: ')

retrieved_docs = vector_store.similarity_search(user_query, k=2)
context = "\n".join(doc.page_content for doc in retrieved_docs)

system_prompt = f"""
You are a helpful assistant that answers questions about these documents: {context}
"""
# Set up message for the LLM
messages = [
    SystemMessage(content=system_prompt)
]

# Append the user query to messages
messages.append(HumanMessage(content=user_query))

# Invoke the llm
response = llm.invoke(messages)

def print_response(response):

    #print(response)
    print(response.content[0]['text'])

    usage = response.usage_metadata
    #print(usage)

    input_tokens = usage['input_tokens']
    output_tokens = usage['output_tokens']
    total_tokens = usage['total_tokens']
    cache_read = usage['input_token_details']['cache_read']

    print(f"Input tokens:  {input_tokens}")
    print(f"Output tokens: {output_tokens}")
    print(f"Total tokens:  {total_tokens}")
    print(f"Cache read:    {cache_read}")

print_response(response)