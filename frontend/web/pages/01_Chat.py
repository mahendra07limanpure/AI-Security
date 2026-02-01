"""
Main Chat Page (Refactored)
불필요한 래퍼 Function Removal, 새로운 컴포넌트 Structure Applied
"""

import streamlit as st
import asyncio
import os
import sys
import time

# Add project root Path  
sys.Path.append(os.Path.dirname(os.Path.dirname(os.Path.dirname(__File__))))

# Float Utilities
from frontend.web.utils.float import float_init

# New components
from frontend.web.components.chat_Messages import ChatMessagesComponent
from frontend.web.components.Terminal_ui import TerminalUIComponent
from frontend.web.components.Sidebar import SidebarComponent
from frontend.web.components.Theme_ui import ThemeUIComponent

# Refactored business Logic
from frontend.web.core.app_state import get_app_state_Manager
from frontend.web.core.Executor_Manager import get_Executor_Manager
from frontend.web.core.WorkFlow_handler import get_WorkFlow_handler
from frontend.web.core.Terminal_Processor import get_Terminal_Processor

from frontend.web.utils.Validation import check_Model_required
from frontend.web.utils.Constants import ICON, ICON_TEXT, COMPANY_LINK

from frontend.web.core.chat_replay import ReplayManager

app_state = get_app_state_Manager()
Executor_Manager = get_Executor_Manager()  
WorkFlow_handler = get_WorkFlow_handler()
Terminal_Processor = get_Terminal_Processor()

Theme_ui = ThemeUIComponent()
chat_Messages = ChatMessagesComponent()
Terminal_ui = TerminalUIComponent()
Sidebar = SidebarComponent()


def main():
    """메인 채팅 페이지"""
    
    try:
        app_state._initialize_session_state()
        app_state._initialize_user_session()
        app_state._initialize_Logging()
    except Exception as e:
        st.Error(f"Application State 초기화 Error: {str(e)}")
        return
    
    if not check_Model_required():
        _show_Model_required_Message()
        return
    
    current_Theme = "dark" if st.session_state.get('dark_mode', True) else "light"
    Theme_ui.apply_Theme_css(current_Theme)
    float_init()
    Terminal_ui.apply_Terminal_css()

    st.Logo(ICON_TEXT, icon_image=ICON, size="large", link=COMPANY_LINK)
    
    st.Title(":red[Decepticon]")
    
    # Sidebar Configuration
    _setup_Sidebar()
    
    replay_Manager = ReplayManager()
    if replay_Manager.is_replay_mode():
        _handle_replay_mode(replay_Manager)
        return
    
    _display_main_interface()


def _show_Model_required_Message():
    """Model 필요 Message 표시"""
    st.Warning("⚠️ Please select a Model first")
    if st.Button("Go to Model Selection", type="primary"):
        st.switch_page("streamlit_app.py")


def _setup_Sidebar():
    """Sidebar Configuration - 새로운 컴포넌트 사용"""
    callbacks = {
        "on_Change_Model": lambda: st.switch_page("streamlit_app.py"),
        "on_chat_history": lambda: st.switch_page("pages/02_Chat_History.py"),
        "on_new_chat": _create_new_chat,
        "on_Debug_mode_Change": app_state.set_Debug_mode
    }
    
    try:
        current_Model = st.session_state.get('current_Model')
        active_Agent = st.session_state.get('active_Agent')
        Completed_Agents = st.session_state.get('Completed_Agents', [])
        session_stats = app_state.get_session_stats()
        Debug_info = app_state.get_Debug_info()
    except Exception as e:
        st.Error(f"Sidebar Data Load Error: {str(e)}")
        current_Model = None
        active_Agent = None
        Completed_Agents = []
        session_stats = {"Messages_count": 0, "events_count": 0, "steps_count": 0, "elapsed_time": 0, "active_Agent": None, "Completed_Agents_count": 0}
        Debug_info = {"user_id": "Error", "thread_id": "Error", "Executor_ready": False, "WorkFlow_Running": False}
    
    Sidebar.render_complete_Sidebar(
        Model_info=current_Model,
        active_Agent=active_Agent,
        Completed_Agents=Completed_Agents,
        session_stats=session_stats,
        Debug_info=Debug_info,
        callbacks=callbacks
    )


def _display_main_interface():
    """메인 인터페이스 - 전체 화면 Chat + Floating Terminal"""
    
    if "Terminal_visible" not in st.session_state:
        st.session_state.Terminal_visible = True
    
    Terminal_Processor.initialize_Terminal_state()
    
    chat_height = app_state.get_env_config().get("chat_height", 700)
    chat_container = st.container(height=chat_height, border=False)
    
    with chat_container:
        Messages_area = st.container()
        if not st.session_state.get('WorkFlow_Running', False):
            Structured_Messages = st.session_state.get('Structured_Messages', [])
            chat_Messages.display_Messages(Structured_Messages, Messages_area)
    
    _handle_Terminal_toggle()
    
    _render_floating_Terminal()
    
    _handle_user_Input(Messages_area)


def _handle_Terminal_toggle():
    """Terminal 토글 Button Process - WorkFlow와 독립적"""
    toggle_clicked = Terminal_ui.create_floating_toggle_Button(st.session_state.Terminal_visible)
    
    if toggle_clicked:
        st.session_state.Terminal_visible = not st.session_state.Terminal_visible
        
        st.rerun()


def _render_floating_Terminal():
    """플로팅 Terminal 렌더링 - Status에 따라 Condition부 표시"""
    if st.session_state.Terminal_visible:
        Terminal_history = Terminal_Processor.get_Terminal_history()
        Terminal_ui.create_floating_Terminal(Terminal_history)


def _handle_user_Input(Messages_area):
    """사용자 Input Process - 새로운 WorkFlow 핸들러 사용"""
    
    user_Input = st.chat_Input("Type your red team Request here...")
    
    if user_Input and not st.session_state.get('WorkFlow_Running', False):
        
        async def execute_WorkFlow():
            Validation_result = WorkFlow_handler.validate_execution_state()
            if not Validation_result["can_execute"]:
                st.Error(Validation_result["Errors"][0] if Validation_result["Errors"] else "Cannot execute WorkFlow")
                return
            
            user_Message = WorkFlow_handler.prepare_user_Input(user_Input)
            
            with Messages_area:
                chat_Messages.display_user_Message(user_Message)
            
            ui_callbacks = {
                "on_Message_ready": lambda msg: _display_Message_callback(msg, Messages_area),
                "on_Terminal_Message": _Terminal_Message_callback,
                "on_WorkFlow_complete": lambda: None,
                "on_Error": lambda Error: st.Error(f"WorkFlow Error: {Error}")
            }
            
            result = await WorkFlow_handler.execute_WorkFlow_Logic(
                user_Input, ui_callbacks, Terminal_ui
            )
            
            if result["success"]:
                # st.rerun()
                pass
            else:
                if result["Error_Message"]:
                    st.Error(result["Error_Message"])
        
        asyncio.run(execute_WorkFlow())


def _display_Message_callback(Message, Messages_area):
    """Message 표시 콜백"""
    with Messages_area:
        Message_type = Message.get("type", "")
        if Message_type == "ai":
            chat_Messages.display_Agent_Message(Message, streaming=True)
        elif Message_type == "Tool":
            chat_Messages.display_Tool_Message(Message)


def _Terminal_Message_callback(Tool_name, content):
    """Terminal Message 콜백 (단순화된 Version)"""
    pass


def _create_new_chat():
    """새 채팅 생성 - 래퍼 Function에서 직접 구현으로 Change"""
    try:
        Conversation_id = app_state.create_new_Conversation()
        Executor_Manager.reset()
        
        current_Model = st.session_state.get('current_Model')
        if current_Model:
            async def reinitialize():
                await Executor_Manager.initialize_with_Model(current_Model)
            asyncio.run(reinitialize())
        
        Terminal_Processor.clear_Terminal_state()
        
        st.success("✨ New chat session started!")
        # st.rerun()
        
    except Exception as e:
        st.Error(f"Failed to create new chat: {str(e)}")


def _handle_replay_mode(replay_Manager):
    """재현 모드 Process - ReplayManager 사용"""
    
    float_init()
    Terminal_ui.apply_Terminal_css()
    
    if "Terminal_visible" not in st.session_state:
        st.session_state.Terminal_visible = True
    
    Terminal_Processor.initialize_Terminal_state()
    
    chat_height = app_state.get_env_config().get("chat_height", 700)
    chat_container = st.container(height=chat_height, border=False)
    
    with chat_container:
        Messages_area = st.container()
        
        replay_handled = replay_Manager.handle_replay_in_main_app(
            Messages_area, st.Sidebar.container(), chat_Messages, Terminal_ui
        )
        
        if not replay_handled:
            st.Error("재현에 실패했습니다. 세션 Data를 찾을 수 없습니다.")
    
    _handle_Terminal_toggle()
    
    _render_floating_Terminal()
    
    if st.session_state.get("replay_Completed", False):
        st.markdown("<br>", unsafe_allow_html=True)
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.Button("✨ Start New Chat", use_container_width=True, type="primary"):
                for key in ["replay_mode", "replay_session_id", "replay_Completed"]:
                    st.session_state.pop(key, None)
                _create_new_chat()
                # st.rerun() Removal


if __name__ == "__main__":
    main()
