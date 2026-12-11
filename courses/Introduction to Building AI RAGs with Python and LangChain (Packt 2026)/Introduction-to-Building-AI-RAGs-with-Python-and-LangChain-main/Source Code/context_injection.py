from pathlib import Path
from pypdf import PdfReader

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.messages import HumanMessage, SystemMessage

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
        context = context + f'{doc['path']}:\n{doc['content']}\n------------\n'
    return context

documents = load_documents()
context = create_context(documents)

system_prompt = f"""
You are a helpful assistant that answers questions about these documents: {context}
"""

# Set up message for the LLM
messages = [
    SystemMessage(content=system_prompt)
]





# Invoke the LLM
llm = ChatGoogleGenerativeAI(model='gemini-2.5-flash')



while True:
    # Get user query
    user_query = input('Enter your query: ')

    # Append the user query to messages
    messages.append(HumanMessage(content=user_query))

    # Invokle the llm
    response = llm.invoke(messages)

    # Display and add response to messages
    print(response)
    messages.append(response)

