import streamlit as st
from langgraph_back import chatbot
from langchain_core.messages import HumanMessage, AIMessage
import uuid

# **************************************** utility functions *************************

def generate_thread_id():
    thread_id = str(uuid.uuid4())
    return thread_id



def load_conversation(thread_id):
    state = chatbot.get_state(config={'configurable': {'thread_id': thread_id}})  #Give me the saved state for this particular conversation.
    # Check if messages key exists in state values, return empty list if not
    return state.values.get('messages', [])
# If messages doesn't exist, it returns: []


def add_thread(thread_id):

    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)

# chat_threads stores the IDs of conversations available in the current Streamlit session.

def get_thread_title(thread_id):
#This function gets the title of a conversation.
    title = st.session_state['thread_titles'].get(thread_id)

    if title:
        return title

    return "New Chat"

def reset_chat():
#This function creates a new conversation.
    thread_id = generate_thread_id()
    st.session_state['thread_id'] = thread_id
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history'] = []


# **************************************** Session Setup ******************************
if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

#Checks whether the conversation list exists.
if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = []


if 'thread_titles' not in st.session_state:
    st.session_state['thread_titles'] = {}

# {
#     "thread1": "What is RAG?",
#     "thread2": "Leave policy",
#     "thread3": "Explain LangGraph"
# }
#
#

add_thread(st.session_state['thread_id'])


# **************************************** Sidebar UI *********************************

st.sidebar.title('Chatbot')

if st.sidebar.button('New Chat'):
    reset_chat()

st.sidebar.header('Recents')

for thread_id in st.session_state['chat_threads'][::-1]:
    title = get_thread_title(thread_id)

    if st.sidebar.button(f"💬 {title}",key=f"thread_{thread_id}"):
        st.session_state['thread_id'] = thread_id

        messages = load_conversation(thread_id)
        
        temp_messages = []

        for msg in messages:
        #Checks whether the message is a HumanMessage.
            if isinstance(msg, HumanMessage):
                role = 'user'
            else:
                role = 'assistant'

            temp_messages.append({
                'role': role,
                'content': msg.content
            })
        st.session_state['message_history'] = temp_messages

# **************************************** Main UI ************************************

# loading the conversation history
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])

user_input = st.chat_input('Type here')

if user_input:

    # Create conversation title from first user message ,If this is the first message in the conversation, there won't be a title.
    if st.session_state['thread_id'] not in st.session_state['thread_titles']:

        st.session_state['thread_titles'][
            st.session_state['thread_id']
        ] = user_input[:30]


    # Save user message to the streamlit chat msg
    st.session_state['message_history'].append({
        'role': 'user',
        'content': user_input
    })


    with st.chat_message('user'):
        st.text(user_input)

    #LangGraph memory.
    CONFIG = {
        'configurable': {
            'thread_id': st.session_state['thread_id']
        }
    }

    with st.chat_message("assistant"):

        def ai_only_stream():
        #Its job is to receive the LangGraph stream and return only the AI message content.
            for message_chunk, metadata in chatbot.stream(
                {
                    "messages": [
                        HumanMessage(content=user_input)
                    ]
                },
                config=CONFIG,
                stream_mode="messages"
            ):

                if isinstance(message_chunk, AIMessage):
                    yield message_chunk.content  #It doesn't return everything at once.


        ai_message = st.write_stream(ai_only_stream())

    #Save AI Response
    st.session_state['message_history'].append({
        'role': 'assistant',
        'content': ai_message
    })



    #                  STREAMLIT
    #                 │
    #                 ▼
    #       Generate thread_id
    #                 │
    #                 ▼
    #       Store in session_state
    #                 │
    #                 ▼
    #     ┌──────────────────────┐
    #     │    User enters text  │
    #     └──────────┬───────────┘
    #                │
    #                ▼
    #          user_input
    #                │
    #                ▼
    #    HumanMessage(user_input)
    #                │
    #                ▼
    #     chatbot.stream(...)
    #                │
    #          thread_id
    #                │
    #                ▼
    #           LANGGRAPH
    #                │
    #       ┌────────┴─────────┐
    #       │                  │
    #       ▼                  ▼
    #     Agent              Tools/RAG
    #       │                  │
    #       └────────┬─────────┘
    #                ▼
    #               LLM
    #                │
    #                ▼
    #          AIMessage chunks
    #                │
    #                ▼
    #       ai_only_stream()
    #                │
    #                ▼
    #       st.write_stream()
    #                │
    #                ▼
    #         User sees response
    #                │
    #                ▼
    #       Save message_history