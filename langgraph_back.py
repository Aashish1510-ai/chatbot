from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage
from langchain_ollama import ChatOllama
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph.message import add_messages #This is a message-state reducer.
from rag import get_retriever
from langchain_core.messages import HumanMessage

from langgraph.prebuilt import ToolNode
#ToolNode is a prebuilt LangGraph node that executes tools requested by the LLM.




from tools import (
    get_leave_balance,
    check_leave_status,
    apply_leave,
    add_employee,
    reset_leave_balance,
    list_employees
)
retriever = get_retriever()


llm = ChatOllama(
    model="qwen3:1.7b",
    temperature=0
)

tools = [
    get_leave_balance,
    check_leave_status,
    apply_leave,
    add_employee,
    reset_leave_balance,
    list_employees
]


# Give tools to the LLM,Binding a tool does not execute the tool.
llm_with_tools = llm.bind_tools(tools)

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

# def chat_node(state: ChatState):

#     messages = state["messages"]

#     question = messages[-1].content

#     docs = retriever.invoke(question)

#     context = "\n\n".join(
#         doc.page_content
#         for doc in docs
#     )

#     prompt = f"""
# You are an HR Leave Policy Assistant.

# Answer the user's question using the company leave policy
# provided below.

# If the answer is not available in the policy, say that you
# don't have enough information.

# Company Leave Policy:
# {context}

# User Question:
# {question}
# """

#     response = llm.invoke(prompt)

#     return {
#         "messages": [response]
#     }





def agent_node(state: ChatState):

    messages = state["messages"]  #Gets all messages from the current graph state.

    # -------------------------------------------------
    # Get latest human question
    # -------------------------------------------------

    user_message = next(
        (
            message
            for message in reversed(messages) #Search backwards through the messages and find the latest HumanMessage.
            if isinstance(message, HumanMessage) #Is this message from the user?
        ),
        None
    )

    question = user_message.content if user_message else ""

    # -------------------------------------------------
    # RAG
    # -------------------------------------------------

    docs = retriever.invoke(question)  #This sends the user's question to the retriever.

    context = "\n\n".join(
        doc.page_content
        for doc in docs
    )

    system_prompt = f"""
You are an HR Leave Policy Assistant.

You can answer questions using:

1. Company Leave Policy
2. Employee Leave Tools

TOOLS:

get_leave_balance(employee_name)
- Use for current employee leave balance.

check_leave_status(employee_name)
- Use for current leave request status.

apply_leave(employee_name, leave_type, days)
- Use to apply leave.

add_employee(
    employee_name,
    annual_leave,
    sick_leave,
    casual_leave
)
-use to add employee

reset_leave_balance(
    employee_name,
    annual_leave,
    sick_leave,
    casual_leave
)
-use to reset leave balance of employees


list_employees()
-use to list all employees

IMPORTANT RULES:

- Employee-specific information must come from tools.
- Never guess an employee's balance.
- If a tool gives a balance, use that balance.
- Do not say the balance is unavailable when the tool
  has provided it.
- Policy information should come from the retrieved
  company policy.
- Never claim leave was applied unless the tool confirms it.

COMPANY POLICY:

{context}   #replaced with the retrieved PDF content.
"""

    response = llm_with_tools.invoke(
        [
            ("system", system_prompt)
        ] + messages
    )

    return {
        "messages": [response]
    }


tool_node = ToolNode(tools)


def should_continue(state: ChatState):

    messages = state["messages"]

    last_message = messages[-1] #ai msg

    # If LLM requested a tool
    if hasattr(last_message, "tool_calls"):

        if last_message.tool_calls:
            return "tools"

    # Otherwise finish
    return END

# Checkpointer
checkpointer = InMemorySaver()

graph = StateGraph(ChatState)
# graph.add_node("chat_node", chat_node)
graph.add_node("agent", agent_node)
graph.add_node("tools", tool_node)

graph.add_edge(START, "agent")
# graph.add_edge(START, "chat_node")
graph.add_conditional_edges(
    "agent",
    should_continue,
    {
        "tools": "tools",
        END: END
    }
)

graph.add_edge("tools", "agent")

# graph.add_edge("chat_node", END)

chatbot = graph.compile(checkpointer=checkpointer)




