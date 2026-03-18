import streamlit as st
from langchain.messages import HumanMessage
from app.graph import agent
from app.state import Context
from app.utils.checkpoint_manager import checkpoint_manager

st.title("LangGraph Agent 交互界面")

# 初始化会话状态
if "conversations" not in st.session_state:
    st.session_state.conversations = {}  # 存储所有对话，键为线程ID，值为消息列表
if "current_thread_id" not in st.session_state:
    st.session_state.current_thread_id = None  # 当前选中的线程ID
if "thread_counter" not in st.session_state:
    st.session_state.thread_counter = 0  # 线程计数器，从0开始
if "user_id" not in st.session_state:
    st.session_state.user_id = "1"  # 默认用户ID

# 左侧侧边栏
st.sidebar.title("对话管理")

# 用户ID设置
st.sidebar.subheader("用户设置")
user_id_input = st.sidebar.text_input("用户ID", value=st.session_state.user_id)
if user_id_input != st.session_state.user_id:
    st.session_state.user_id = user_id_input
    st.rerun()

# 新建对话按钮
if st.sidebar.button("新建对话"):
    new_thread_id = st.session_state.thread_counter
    st.session_state.conversations[new_thread_id] = []
    st.session_state.current_thread_id = new_thread_id
    st.session_state.thread_counter += 1
    st.rerun()

# 显示现有对话列表
st.sidebar.subheader("现有对话")
for thread_id in list(st.session_state.conversations.keys()):
    with st.sidebar.expander(f"对话 {thread_id}"):
        # 显示对话预览
        messages = st.session_state.conversations[thread_id]
        if messages:
            preview = messages[0]["content"][:50] + "..." if len(messages[0]["content"]) > 50 else messages[0]["content"]
            st.write(f"预览: {preview}")
        # 选择对话按钮
        if st.button(f"选择对话", key=f"select_{thread_id}"):
            st.session_state.current_thread_id = thread_id
            st.rerun()
        # 删除对话按钮
        if st.button(f"删除对话", key=f"delete_{thread_id}"):
            # 删除本地会话状态中的对话
            del st.session_state.conversations[thread_id]
            # 删除对应的线程
            checkpoint_manager.delete_thread(str(thread_id))
            if st.session_state.current_thread_id == thread_id:
                st.session_state.current_thread_id = None
            st.rerun()

# 检查是否有选中的对话
if st.session_state.current_thread_id is None:
    st.info("请新建一个对话开始交互")
else:
    # 获取当前对话的消息
    current_messages = st.session_state.conversations[st.session_state.current_thread_id]
    
    # 显示线程操作区域
    with st.expander("线程操作"):
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("查看线程状态"):
                thread_id = str(st.session_state.current_thread_id)
                try:
                    state = checkpoint_manager.get_thread_state(thread_id)
                    st.json(state)
                except Exception as e:
                    st.error(f"获取线程状态失败: {e}")
        
        with col2:
            if st.button("查看线程历史"):
                thread_id = str(st.session_state.current_thread_id)
                try:
                    history = checkpoint_manager.get_thread_history(thread_id)
                    st.json(history)
                except Exception as e:
                    st.error(f"获取线程历史失败: {e}")
    
    # 显示历史消息
    for msg in current_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    
    # 接收用户输入
    if prompt := st.chat_input("请输入您的问题..."):
        # 1. 记录并显示用户输入
        current_messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # 2. 准备 Assistant 的回复区域
        with st.chat_message("assistant"):
            # 使用 st.status 展示思考过程
            with st.status("Agent 思考中...", expanded=True) as status_box:
                final_response = ""
                
                # 调用 LangGraph 的流式接口，使用当前线程ID
                config = {"configurable": {"thread_id": str(st.session_state.current_thread_id)}}
                inputs = {"messages": [HumanMessage(content=prompt)]}
                
                for chunk in agent.stream(
                    inputs,
                    config,
                    stream_mode="updates",
                    context=Context(user_id=st.session_state.user_id),
                ):
                    # chunk 是一个字典，键为节点名称，值为该节点返回的状态更新
                    for node_name, state_update in chunk.items():
                        
                        # 记录经过的节点
                        st.write(f"🔄 **进入节点:** `{node_name}`")
                        
                        # 提取并展示该节点产生的消息或工具调用信息
                        if "messages" in state_update:
                            latest_msg = state_update["messages"][-1]
                            
                            # 检查是否有工具调用
                            if hasattr(latest_msg, "tool_calls") and latest_msg.tool_calls:
                                for tool in latest_msg.tool_calls:
                                    st.write(f"🛠️ **调用工具:** `{tool['name']}`")
                                    st.json(tool['args'])
                            
                            # 检查是否是工具的返回结果
                            elif hasattr(latest_msg, "type") and latest_msg.type == "tool":
                                st.write(f"✅ **工具返回结果:**")
                                st.info(latest_msg.content)
                            
                            # 检查是否是普通文本消息
                            elif hasattr(latest_msg, "content") and latest_msg.content:
                                # 始终将最新消息作为最终回复
                                final_response = latest_msg.content # 暂存作为最终回复
                
                # 结束思考状态
                status_box.update(label="思考完成", state="complete", expanded=False)
                
            # 3. 在状态框外部展示最终确定的结果
            st.markdown(final_response)
            
            # 将最终结果存入当前对话的历史记录
            current_messages.append({"role": "assistant", "content": final_response})