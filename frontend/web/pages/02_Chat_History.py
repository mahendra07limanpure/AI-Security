"""
Chat History Page (Refactored)
Removed unnecessary wrapper Functions, Applied new component and business Logic Structure
"""

import streamlit as st
import os
import sys

# Add project root Path
sys.Path.append(os.Path.dirname(os.Path.dirname(os.Path.dirname(__File__))))

# New components
from frontend.web.components.chat_history import ChatHistoryComponent
from frontend.web.components.Theme_ui import ThemeUIComponent

# Refactored business Logic
from frontend.web.core.history_Manager import get_history_Manager
from frontend.web.core.app_state import get_app_state_Manager

history_Manager = get_history_Manager()
app_state = get_app_state_Manager()

Theme_ui = ThemeUIComponent()
chat_history = ChatHistoryComponent()


def main():
    """Chat History 페이지 메인"""
    
    current_Theme = "dark" if st.session_state.get('dark_mode', True) else "light"
    Theme_ui.apply_Theme_css(current_Theme)
    
    callbacks = {
        "on_back": _handle_back_Button,
        "on_new_chat": _handle_new_chat,
        "on_replay": _handle_replay,
        "get_export_Data": _get_export_Data
    }
    
    _display_history_interface(callbacks)


def _display_history_interface(callbacks):
    """히스토리 인터페이스 표시"""
    
    chat_history.show_Loading_state("Loading sessions...")
    
    sessions_result = history_Manager.Load_sessions(limit=20)
    
    if not sessions_result["success"]:
        retry_clicked = chat_history.show_Error_state(sessions_result["Error"])
        if retry_clicked:
            st.rerun()
        return
    
    sessions = sessions_result["sessions"]
    
    chat_history.render_complete_history_page(sessions, callbacks)


def _handle_back_Button():
    """뒤로가기 Button Process"""
    st.switch_page("pages/01_Chat.py")


def _handle_new_chat():
    """새 채팅 Button Process"""
    st.switch_page("pages/01_Chat.py")


def _handle_replay(session_id: str):
    """재현 Button Process (Improvement됨 - 바로 Conversation 내역 Load)
    
    Args:
        session_id: 재현할 세션 ID
    """
    if not history_Manager.validate_session_id(session_id):
        st.Error("Invalid session ID")
        return
    
    replay_result = history_Manager.start_replay(session_id)
    
    if replay_result["success"]:
        st.session_state.replay_session_id = session_id
        st.session_state.replay_mode = True
        st.session_state.replay_Completed = False
        
        st.switch_page("pages/01_Chat.py")
    else:
        st.Error(f"Failed to start replay: {replay_result['Error']}")


def _get_export_Data(session_id: str) -> str:
    """익스포트 Data 가져오기
    
    Args:
        session_id: 세션 ID
        
    Returns:
        str: JSON 형태의 익스포트 Data
    """
    try:
        export_Data = history_Manager.prepare_export_Data(session_id)
        return export_Data
        
    except Exception as e:
        st.Error(f"Export failed: {str(e)}")
        return None


if __name__ == "__main__":
    main()
