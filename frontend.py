import streamlit as st
from backend import chatbot,retrieve_all_threads
from langchain_core.messages import HumanMessage, AIMessage
import uuid

# -------------------- Helper Functions --------------------
def generate_id():
    return uuid.uuid4()

def reset_chat():
    thread_id = generate_id()
    st.session_state['thread_id'] = thread_id
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history'] = []

def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)

def load_conversation(thread_id):
    state = chatbot.get_state(config={'configurable': {'thread_id': thread_id}})
    messages = state.values.get('messages', [])
    history = []
    for msg in messages:
        if isinstance(msg, HumanMessage):
            history.append({'role': 'user', 'content': msg.content})
        elif isinstance(msg, AIMessage):
            history.append({'role': 'assistant', 'content': msg.content})
    return history

# -------------------- Session State Setup --------------------
if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_id()

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = retrieve_all_threads()

add_thread(st.session_state['thread_id'])

# -------------------- Sidebar --------------------
st.sidebar.title('LangGraph Chatbot')

if st.sidebar.button('Reset Chat'):
    reset_chat()

st.sidebar.header('My Conversations')
for thread_id in st.session_state['chat_threads'][::-1]:
    if st.sidebar.button(f'Chat {thread_id}'):
        st.session_state['thread_id'] = thread_id
        st.session_state['message_history'] = load_conversation(thread_id)

# -------------------- Display Conversation --------------------
for msg in st.session_state['message_history']:
    with st.chat_message(msg['role']):
        st.text(msg['content'])

# -------------------- User Input --------------------
user_input = st.chat_input('Type here')

if user_input:
    # Add user message to session state
    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.text(user_input)

    # -------------------- CONFIG for chatbot --------------------
    CONFIG = {
        "configurable": {"thread_id": st.session_state["thread_id"]},
        "metadata": {"thread_id": st.session_state["thread_id"]},
        "run_name": "chat_turn",
    }

    # -------------------- Get Response from Chatbot --------------------
    with st.chat_message('assistant'):
        with st.spinner('Thinking...'):
            human_message = HumanMessage(content=user_input)
            response = chatbot.invoke({'messages': [human_message]}, CONFIG)
            
            # Extract bot response
            bot_response = response['messages'][-1].content

    # Add bot response to session state
    st.session_state['message_history'].append({'role': 'assistant', 'content': bot_response})

    # Display bot response
    with st.chat_message('assistant'):
        st.text(bot_response)