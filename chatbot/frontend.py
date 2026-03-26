from concurrent.futures import thread

import streamlit as st 
from backend import (
    chatbot,
    ingest_pdf,
    retrieve_all_threads,
    thread_document_metadata,
)
from langchain_core.messages import HumanMessage , AIMessage , ToolMessage
import uuid

#Utility Functions#

def generate_uuid() :
    thread_id = uuid.uuid4()
    return thread_id

def reset_chat():
    thread_id = generate_uuid()
    st.session_state['thread_id'] = thread_id
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history'] = []
    set_thread_name(thread_id, f"Chat {len(st.session_state['chat_threads'])}")


def set_thread_name(thread_id, name):
    st.session_state['thread_names'][thread_id] = name


def get_thread_name(thread_id):
    return st.session_state['thread_names'].get(thread_id, f"Chat {st.session_state['chat_threads'].index(thread_id)+1}")


def add_thread(thread_id) :
    if thread_id not in st.session_state['chat_threads'] :
        st.session_state['chat_threads'].append(thread_id)


def load_conversation(thread_id):
    state = chatbot.get_state(config={'configurable' : {'thread_id':thread_id}})
    return state.values.get('messages',[])
#Session setup#
if 'message_history' not in st.session_state : 
    st.session_state['message_history'] = []
if 'thread_id' not in st.session_state : 
    st.session_state['thread_id'] = generate_uuid()
if 'chat_threads' not in st.session_state :
    st.session_state['chat_threads'] = retrieve_all_threads()
if 'thread_names' not in st.session_state :
    st.session_state['thread_names'] = {}
if 'ingested_docs' not in st.session_state:
    st.session_state['ingested_docs'] = {}
if st.session_state['thread_id'] not in st.session_state['thread_names']:
    set_thread_name(st.session_state['thread_id'], f"Chat {len(st.session_state['chat_threads'])}")
add_thread(st.session_state['thread_id'])

thread_key = str(st.session_state['thread_id'])
thread_docs = st.session_state['ingested_docs'].setdefault(thread_key,{})
threads = st.session_state['chat_threads'][::-1]
selected_thread = None

st.sidebar.title("Maruti Chatbot")
st.sidebar.markdown(f'**Thread ID :** `{thread_key}`')
if st.sidebar.button("New Chat"):
    reset_chat()
    st.rerun()

if thread_docs :
    latest_doc = list(thread_docs.values())[-1]
    st.sidebar.success(
        f"Using `{latest_doc.get('filename')}`"
        f"({latest_doc.get('chunks')} chunks from {latest_doc.get('documents')} pages)"

    )
else : 
    st.sidebar.info('No PDF indexed yet.')

uploaded_pdf = st.sidebar.file_uploader('Upload a PDF for this chat',type=['pdf'])
if uploaded_pdf :
    if uploaded_pdf.name in thread_docs:
        st.sidebar.info(f"`{uploaded_pdf.name}` already processed for this chat.")
    else :
        with st.sidebar.status("Indexing PDF...",expanded = True) as status_box :
            summary = ingest_pdf(
                uploaded_pdf.getvalue(),
                thread_id = thread_key,
                filename = uploaded_pdf.name,
            )
            thread_docs[uploaded_pdf.name] = summary
            status_box.update(label = '✅ PDF indexed", state="complete',expanded = False)
st.sidebar.subheader('Past Conversations')
if not threads:
    st.sidebar.write('No past conversations yet.')
else :
    for thread_id in threads :
        if st.sidebar.button(str(thread_id),key=f'side-thread-{thread_id}'):
            selected_thread = thread_id
st.title('Maruti Multi Utility Chatbot')
for message in st.session_state['message_history'] : 
    with st.chat_message(message['role']):
        st.text(message['content'])

user_input = st.chat_input("Type your message here...")

if user_input :
    # Name new thread from first user message if not already named

    st.session_state['message_history'].append({'role' : 'user' , 'content' : user_input})
    with st.chat_message('user'):
        st.text(user_input)
    
    CONFIG = {
        'configurable' : {'thread_id' : st.session_state['thread_id']},
        'metadata' : {'thread_id' : st.session_state['thread_id']},
        'run_name' : 'chat_turn',  
    }
    
    with st.chat_message('assistant'):
      status_holder = {'box' : None}

      def ai_only_stream():
          for message_chunk , metadata in chatbot.stream(
              {'messages' : [HumanMessage(content = user_input)]},
              config = CONFIG,
              stream_mode = 'messages'
          ):
              if isinstance(message_chunk,ToolMessage):
                  tool_name = getattr(message_chunk,'name','tool')
                  if status_holder['box'] is None:
                      status_holder['box'] = st.status(
                          f'Using `{tool_name}` ...',expanded=True
                      )
                  else :
                      status_holder['box'].update(
                          label=f'Using `{tool_name}` ...',
                          state = 'running',
                          expanded = True
                      )
              if isinstance(message_chunk,AIMessage):
                  yield message_chunk.content
      ai_message = st.write_stream(ai_only_stream())

      if status_holder['box'] is not None : 
          status_holder['box'].update(
              label = "Tool finished",state='complete',expanded = False

          )
    st.session_state['message_history'].append(
        {'role' : 'assistant',"content" : ai_message}
    )

    doc_meta = thread_document_metadata(thread_key)
    if doc_meta:
        st.caption(
            f'Document indexed : {doc_meta.get('filename')}'
            f'(chunks : {doc_meta.get('chunks')},pages : {doc_meta.get('documents')})'
        )
st.divider()

if selected_thread:
    st.session_state['thread_id'] = selected_thread
    messages = load_conversation(selected_thread)

    temp_messages = []
    for msg in messages : 
        role = 'user' if isinstance(msg,HumanMessage) else 'assistant'
        temp_messages.append({'role' : role , 'content' : msg.content})
    st.session_state['message_history'] = temp_messages
    st.session_state['ingested_docs'].setdefault(str(selected_thread),{})
    st.rerun()