import os
from typing import TypedDict, Annotated, Sequence
from langchain_core.messages import BaseMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
import logging

from configs.api_key import get_api_key
from src.tools import search_flights, search_hotels, calculate_budget

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]

def create_agent_graph():
    # 1. Load API Key
    os.environ["OPENAI_API_KEY"] = get_api_key()

    # 2. Get system prompt
    prompt_path = os.path.join("data", "system_prompt.txt")
    with open(prompt_path, "r", encoding="utf-8") as f:
        SYSTEM_PROMPT = f.read()
        
    # 3. Model setup
    model = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    toolsList = [search_flights, search_hotels, calculate_budget]
    model_with_tools = model.bind_tools(toolsList)
    
    # 4. Define agent node
    def agent_node(state: AgentState):
        messages = state['messages']
        
        # Inject system prompt if it's not the first message
        if not messages or not isinstance(messages[0], SystemMessage):
            messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages
            
        logging.info("Agent đang khởi chạy tư duy LLM...")
        try:
            response = model_with_tools.invoke(messages)
            if hasattr(response, "tool_calls") and response.tool_calls:
                logging.info(f"Agent quyết định gọi Tools: {[t['name'] for t in response.tool_calls]}")
            else:
                logging.info("Agent đã đưa ra phản hồi cuối cùng cho người dùng.")
            return {"messages": [response]}
        except Exception as e:
            logging.error(f"Lỗi khi Agent chạy invoke: {e}")
            raise e
        
    # 5. Build Graph
    builder = StateGraph(AgentState)
    builder.add_node("agent", agent_node)
    
    tool_node = ToolNode(toolsList)
    builder.add_node("tools", tool_node)
    
    builder.add_edge(START, "agent")
    builder.add_conditional_edges("agent", tools_condition)
    builder.add_edge("tools", "agent")
    
    graph = builder.compile()
    return graph
