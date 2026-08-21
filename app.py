import streamlit as st
from ollama import chat

st.title("Chat with OLLAMA")

if "messages" not in st.session_state:
    st.session_state.messages=[]

# for past msg
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg['content'])

# input from user
if prompt :=st.chat_input('Your msg'):
    st.session_state.messages.append({'role':'user','content':prompt})

    response=chat(
        model='qwen3:1.7b',
        messages=st.session_state.messages,
        stream=False
    )

    assistant_msg=response["message"]["content"]

    st.session_state.messages.append({'role':'assistant','content':assistant_msg})
    st.chat_message('assistant').write(assistant_msg)




