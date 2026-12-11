from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.messages import HumanMessage, SystemMessage
from pathlib import Path
from pypdf import PdfReader

import warnings
warnings.filterwarnings("ignore")

# Load the API key
load_dotenv()


def load_documents(directory = 'My Documents'):

    documents = []

    # Iterate over each file
    for file_path in Path(directory).rglob('*'):
        if file_path.suffix in {'.txt', '.pdf', '.md'}:
            if file_path.suffix == '.pdf':
                reader = PdfReader(file_path)
                content = "\n".join(page.extract_text() for page in reader.pages)
            else:
                content = file_path.read_text()
            documents.append({
                'path': str(file_path),
                'content': content
            })
    return documents

def create_context(document_list):
    context = ''
    for doc in document_list:
        context = context + f'{doc['path']}:\n{doc['content']}\n-------------\n'
    return context

documents = load_documents()
context = create_context(documents)
#print(context)


# Documents and system prompt
system_prompt = f"""
You are a helpful assistant that answers questions about these documents: {context}
"""

# Invoke the LLM
llm = ChatGoogleGenerativeAI(model='gemini-3.5-flash-lite')

# Set up message for the LLM
messages = [SystemMessage(content=system_prompt)]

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

    messages.append(response)


def chat_once():
    
    # Get user query
    user_query = input('Enter your query: ')

    # Append the user query to messages
    messages.append(HumanMessage(content=user_query))

    # Invoke the llm
    response = llm.invoke(messages)

    # Display and add response to messages
    #print(response.content[0]['text'])
    print_response(response)


#while True:
#    chat_once()

chat_once()