from turtle import st
from langgraph.graph import StateGraph , START , END
from langchain_openai import ChatOpenAI , OpenAIEmbeddings
from typing import TypedDict , Literal , Annotated , Dict , Any , Optional
from dotenv import load_dotenv
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage , HumanMessage , SystemMessage
from langgraph.prebuilt import ToolNode , tools_condition
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_community.tools import tool 
from langgraph.prebuilt import tools_condition , ToolNode
import sqlite3
import requests
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
import tempfile
import os
load_dotenv()
model = ChatOpenAI(model="gpt-3.5-turbo" , temperature=0.9)
embeddings = OpenAIEmbeddings(model = 'text-embedding-3-small')
_THREAD_RETRIEVERS : Dict[str,Any] = {}
_THREAD_METADATA : Dict[str,dict] = {}

def _get_retriever(thread_id : Optional[str]) :
    """Fetch the retriever for a thread if available"""

    if thread_id and thread_id in _THREAD_RETRIEVERS :
        return _THREAD_RETRIEVERS[thread_id]
    return None

def ingest_pdf(file_bytes : bytes , thread_id : str , filename :  Optional[str] = None) -> dict :
    """
    Build a FAISS retriever for a the uploaded PDF and store it for the thread. 
    Returns a summary dict that can be surfaced in the UI.

    """

    if not file_bytes : 
        raise ValueError("No bytes received for ingestion.")
    with tempfile.NamedTemporaryFile(delete=False,suffix='.pdf') as temp_file :
        temp_file.write(file_bytes)
        temp_path = temp_file.name
    
    try : 
        loader = PyPDFLoader(temp_path)
        docs = loader.load()

        splitter = RecursiveCharacterTextSplitter(chunk_size = 1000 , chunk_overlap = 200 , separators=['\n\n','\n',' ',''])
        chunks = splitter.split_documents(docs)
        
        vector_stores = FAISS.from_documents(chunks,embeddings)
        retriever = vector_stores.as_retriever(
            searh_type = 'similarity' , search_kwargs = {'k' : 4}
        )

        _THREAD_RETRIEVERS[str(thread_id)] = retriever
        _THREAD_METADATA[str(thread_id)] = {
            "filename" : filename or os.path.basename(temp_path),
            "documents" : len(docs),
            "chunks" : len(chunks)
        }

        return {
            "filename" : filename or os.path.basename(temp_path),
            "documents" : len(docs),
            'chunks' : len(chunks)
        }
    finally:
        try :
            os.remove(temp_path)
        except :
            pass


searh_tool = DuckDuckGoSearchRun(region = 'us_en')

@tool
def calculator(first_num : float , second_num : float , operation : str) -> str :
    """
    Perform a basic arithmetic operation on two numbers.
    Supported operations : add , sub , mul , div

    """
    try : 
        if operation == 'add':
            result = first_num + second_num
        elif operation == 'sub':
            result = first_num - second_num
        elif operation == 'mul' :
            result = first_num * second_num
        elif operation == 'div':
            if second_num == 0 :
                return {'error' : 'Divison by zero is not allowed'}
            result = first_num/second_num
        else : 
            return {'error' : f"Unsupported operations '{operation}'"}
        return  f"Result: {first_num} {operation} {second_num} = {result}"
    except Exception as e :
        return {'error' : str(e)}

@tool 
def get_stock_price(symbol : str) -> str : 
    """
    Fetch latest stock price for a give n symbol (e.g. 'AAPL' , 'TSLA')
    using Alpha Vantage with API key in the URL
    """
    
    url = f"https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={symbol}&apikey=NO3AVJ256OVO314G"

    r = requests.get(url)
    data = r.json()
    price = data['Global Quote']['05. price']
    return f"""
Stock: {symbol}
Price: ${price}
Source: Alpha Vantage
"""

@tool 
def rag_tool(query : str , thread_id : Optional[str] = None) -> dict :
    """
    Retriever relevant information from the uploaded PDF for this chat thread.
    Always include the thread_id when calling this tool.
    """
    retriever = _get_retriever(thread_id)
    if retriever is None : 
        return {
            'error' : 'No document indexed for this chat . Upload a PDF first.',
            'query' : query
        }
    result = retriever.invoke(query)
    context = [doc.page_content for doc in result]
    metadata = [doc.metadata for doc in result]

    return {
        'query' : query,
        'context' : context,
        'metadata' : metadata,
        'source_file' : _THREAD_METADATA.get(str(thread_id),{}).get('filename'),
    }


tools = [searh_tool,get_stock_price,calculator,rag_tool]
llm_with_tools = model.bind_tools(tools)

class Message(TypedDict):
    messages : Annotated[list[BaseMessage],add_messages]

def chat_node(state : Message,config=None) -> Message : 
    """LLM node that may answer or request a tool call."""
    thread_id = None
    if config and isinstance(config,dict):
        thread_id = config.get('configurable',{}).get('thread_id')
    system_message = SystemMessage(
        content=(
            "You are a helpful assistant. For questions about the uploaded PDF, call "
            "the `rag_tool` and include the thread_id "
            f"`{thread_id}`. You can also use the web search, stock price, and "
            "calculator tools when helpful. If no document is available, ask the user "
            "to upload a PDF."
        )
    )
    messages = [system_message,*state["messages"]]
    response = llm_with_tools.invoke(messages,config=config)
    return {"messages" : [response]}
tool_node = ToolNode(tools)
conn = sqlite3.connect(database = 'chatbot.db',check_same_thread=False)
checkpointer = SqliteSaver(conn = conn)
graph = StateGraph(Message)
graph.add_node('chat_node',chat_node)
graph.add_node('tools',tool_node)
graph.add_edge(START,'chat_node')
graph.add_conditional_edges('chat_node',tools_condition)
graph.add_edge('tools','chat_node')
graph.add_edge('chat_node',END)

chatbot = graph.compile(checkpointer=checkpointer)

def retrieve_all_threads():
    all_threads = set()
    for checkpoint in checkpointer.list(None):
        all_threads.add(checkpoint.config['configurable']['thread_id'])
    return list(all_threads)

def thread_has_document(thread_id:str) -> bool :
    return str(thread_id) in _THREAD_RETRIEVERS

def thread_document_metadata(thread_id : str) -> dict :
    return _THREAD_METADATA.get(str(thread_id),{})