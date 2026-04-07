import streamlit as st
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
import os
import logging
from src.agent_graph import create_agent_graph

# Cấu hình logging để tự động ghi đè in ra terminal LẪN file test_results.md
logging.basicConfig(
    level=logging.INFO, 
    format="%(message)s",
    force=True, # Ghi đè các cấu hình log cũ
    handlers=[
        logging.FileHandler("test_results.md", mode="a", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

st.set_page_config(page_title="TravelBuddy AI", page_icon="🏖️", layout="wide")

# App Header
st.title("🏖️ TravelBuddy - Trợ Lý Du Lịch Thông Minh")
st.markdown("Hỏi tôi về các chuyến bay, khách sạn hoặc tính toán ngân sách cho chuyến đi của bạn tại Việt Nam!")


# Initialize session state for Graph and Messages
if "graph" not in st.session_state:
    try:
        st.session_state.graph = create_agent_graph()
    except Exception as e:
        st.error(f"Lỗi khởi tạo Graph: {e}\nBạn đã điền OPENAI_API_KEY trong file .env chưa?")
        st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

def parse_tool_call(tool_name, tool_args):
    """Utility to format tool calls nicely in Streamlit UI"""
    if tool_name == "search_flights":
        return f"Đang tra cứu chuyến bay từ **{tool_args.get('origin', '?')}** đến **{tool_args.get('destination', '?')}**..."
    elif tool_name == "search_hotels":
        price = tool_args.get('max_price_per_night', 0)
        return f"Đang tìm kiếm khách sạn tại **{tool_args.get('city', '?')}** (Max: {price:,} VNĐ)..."
    elif tool_name == "calculate_budget":
        budget = tool_args.get('total_budget', 0)
        return f"Đang tính toán ngân sách chuyến đi với tổng tiền **{budget:,} VNĐ**..."
    return f"Đang gọi tính năng: {tool_name}..."

# React to user input
if prompt := st.chat_input("VD: Tôi muốn đi từ Hà Nội đến Đà Nẵng, chi phí 5 triệu..."):
    # In ra terminal
    logging.info(f"\n==================================================")
    logging.info(f"👤 [USER]: {prompt}")
    logging.info(f"==================================================")
    
    # Display user message in chat message container
    st.chat_message("user").markdown(prompt)
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # We pass the full history manually because we do not use MemorySaver checkpointer
    input_messages = []
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            input_messages.append(HumanMessage(content=msg["content"]))
        elif msg["role"] == "assistant":
            input_messages.append(AIMessage(content=msg["content"]))

    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        final_response = ""
        
        with st.status("TravelBuddy đang phân tích...", expanded=True) as status:
            try:
                # graph.stream over state
                for event in st.session_state.graph.stream({"messages": input_messages}):
                    for node_name, node_state in event.items():
                        messages = node_state.get("messages", [])
                        if not messages: 
                            continue
                            
                        # latest message outputted by this node
                        latest_message = messages[-1]
                        
                        if node_name == "agent":
                            if hasattr(latest_message, "tool_calls") and latest_message.tool_calls:
                                for tool_call in latest_message.tool_calls:
                                    st.write(f"🔄 {parse_tool_call(tool_call['name'], tool_call['args'])}")
                            else:
                                final_response = latest_message.content
                        elif node_name == "tools":
                            if isinstance(latest_message, ToolMessage):
                                st.write("✅ Đã tìm thấy dữ liệu.")
                                
                status.update(label="TravelBuddy đã có câu trả lời!", state="complete", expanded=False)
            except Exception as e:
                status.update(label=f"Đã xảy ra lỗi thực thi", state="error")
                st.error(str(e))
                final_response = "Xin lỗi, đã xảy ra sự cố kỹ thuật. Vui lòng thử lại sau."
                
        # Show final response outside the status container
        if final_response:
            # In ra terminal
            logging.info(f"\n🤖 [AGENT]:\n{final_response}")
            logging.info(f"--------------------------------------------------\n")
            
            response_placeholder.markdown(final_response)
            st.session_state.messages.append({"role": "assistant", "content": final_response})
