
from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.message import add_messages
import ollama
import sqlite3
client=ollama.Client(host='https://c8179ae57c2a.ngrok-free.app')
class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

def to_ollama_messages(messages: list[BaseMessage]):
    ollama_msgs = []
    for msg in messages:
        if isinstance(msg, HumanMessage):
            ollama_msgs.append({"role": "user", "content": msg.content})
        elif isinstance(msg, AIMessage):
            ollama_msgs.append({"role": "assistant", "content": msg.content})
        elif isinstance(msg, SystemMessage):
            ollama_msgs.append({"role": "system", "content": msg.content})
    return ollama_msgs


def chat_node(state: ChatState):
    messages = state['messages']
    print(f"Processing {len(messages)} messages")
    
    # convert LangChain messages into Ollama-compatible format
    ollama_messages = to_ollama_messages(messages)
    print(f"Converted to Ollama format: {ollama_messages}")
    # call Ollama
    print("Calling Ollama API...")
    response = client.chat(
        model="llama3.1",
        messages=ollama_messages,
        stream=False  # Ensure we get a complete response, not a stream
    )
    
    # Handle the response properly
    content = response['message']['content']
    print(f"Received response: {content[:100]}...")

    # Return an AIMessage wrapped in the proper state format
    return {"messages": [AIMessage(content=content)]}

# Checkpointer
conn=sqlite3.connect(database='lang.db',check_same_thread=False)
checkpointer=SqliteSaver(conn=conn)

graph = StateGraph(ChatState)
graph.add_node("chat_node", chat_node)
graph.add_edge(START, "chat_node")
graph.add_edge("chat_node", END)

chatbot = graph.compile(checkpointer=checkpointer)

def retrieve_all_threads():
    all_threads = set()
    for ch in checkpointer.list(None):
        all_threads.add(ch.config['configurable']['thread_id'])
    return list(all_threads)