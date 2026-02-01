"""
Sidebar UI 컴포넌트 (Refactored - 순수 UI 로직)
Agent Status, 네비게이션, Configuration 등 Sidebar UI 렌더링
"""

import streamlit as st
from typing import Dict, Any, List, Optional, Callable
from frontend.web.utils.Constants import (
    AgentS_INFO,
    CSS_Class_Agent_Status,
    CSS_Class_Status_ACTIVE,
    CSS_Class_Status_Completed,
    COMPANY_LINK
)
from src.utils.Agents import AgentManager


Class SidebarComponent:
    """Sidebar UI 컴포넌트"""
    
    def __init__(self):
        """컴포넌트 초기화"""
        pass
    
    def render_Agent_Status(
        self, 
        container, 
        active_Agent: Optional[str] = None,
        Completed_Agents: Optional[List[str]] = None
    ):
        """Agent Status 표시
        
        Args:
            container: 표시할 컨테이너
            active_Agent: 현재 활성 Agent
            Completed_Agents: Completed된 Agent 목록
        """
        if Completed_Agents is None:
            Completed_Agents = []
        
        if "Agent_Status_placeholders" not in st.session_state:
            st.session_state.Agent_Status_placeholders = {}
        
        is_initial_ui = st.session_state.get("keep_initial_ui", True)
        
        for Agent in AgentS_INFO:
            Agent_id = Agent["id"]
            Agent_name = Agent["name"]
            Agent_icon = Agent["icon"]
            
            if Agent_id not in st.session_state.Agent_Status_placeholders:
                st.session_state.Agent_Status_placeholders[Agent_id] = container.empty()
            
            Status_Class = ""
            
            if not is_initial_ui:
                if Agent_id == active_Agent:
                    Status_Class = CSS_Class_Status_ACTIVE
                elif Agent_id in Completed_Agents:
                    Status_Class = CSS_Class_Status_Completed
            
            # Status Update
            st.session_state.Agent_Status_placeholders[Agent_id].html(
                f"<div Class='{CSS_Class_Agent_Status} {Status_Class}'>" +
                f"<div>{Agent_icon} {Agent_name}</div>" +
                f"</div>"
            )
    
    def render_Model_info(self, Model_info: Optional[Dict[str, Any]] = None):
        """현재 Model 정보 표시
        
        Args:
            Model_info: Model 정보 딕셔너리
        """
        if Model_info:
            Model_name = Model_info.get('display_name', 'Unknown Model')
            provider = Model_info.get('provider', 'Unknown')
            
            is_dark = st.session_state.get('dark_mode', True)
            
            if is_dark:
                bg_color = "#1a1a1a"
                border_color = "#333333"
                text_color = "#ffffff"
                subTitle_color = "#888888"
                icon_color = "#4a9eff"
            else:
                bg_color = "#f8f9fa"
                border_color = "#e9ecef"
                text_color = "#212529"
                subTitle_color = "#6c757d"
                icon_color = "#0d6efd"
            
            st.markdown(f"""
            <div style="
                background: {bg_color};
                border: 1px solid {border_color};
                border-radius: 8px;
                padding: 12px 16px;
                margin: 8px 0;
                display: flex;
                align-items: center;
                gap: 12px;
                transition: all 0.2s ease;
            ">
                <div style="
                    color: {icon_color};
                    font-size: 18px;
                    line-height: 1;
                ">🤖</div>
                <div style="flex: 1; min-width: 0;">
                    <div style="
                        color: {text_color};
                        font-weight: 600;
                        font-size: 14px;
                        margin: 0;
                        white-space: nowrap;
                        overFlow: hidden;
                        text-overFlow: ellipsis;
                    ">{Model_name}</div>
                    <div style="
                        color: {subTitle_color};
                        font-size: 12px;
                        margin: 2px 0 0 0;
                        opacity: 0.8;
                    ">{provider}</div>
                </div>
                <div style="
                    width: 8px;
                    height: 8px;
                    background: #10b981;
                    border-radius: 50%;
                    flex-shrink: 0;
                "></div>
            </div>
            """, unsafe_allow_html=True)
        else:
            is_dark = st.session_state.get('dark_mode', True)
            
            if is_dark:
                bg_color = "#1a1a1a"
                border_color = "#444444"
                text_color = "#888888"
                icon_color = "#666666"
            else:
                bg_color = "#f8f9fa"
                border_color = "#dee2e6"
                text_color = "#6c757d"
                icon_color = "#adb5bd"
            
            st.markdown(f"""
            <div style="
                background: {bg_color};
                border: 1px dashed {border_color};
                border-radius: 8px;
                padding: 12px 16px;
                margin: 8px 0;
                display: flex;
                align-items: center;
                gap: 12px;
                opacity: 0.7;
            ">
                <div style="
                    color: {icon_color};
                    font-size: 18px;
                    line-height: 1;
                ">🤖</div>
                <div style="flex: 1;">
                    <div style="
                        color: {text_color};
                        font-weight: 500;
                        font-size: 14px;
                        margin: 0;
                    ">No Model Selected</div>
                    <div style="
                        color: {text_color};
                        font-size: 12px;
                        margin: 2px 0 0 0;
                        opacity: 0.6;
                    ">Choose a Model to start</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    def render_navigation_Buttons(self, callbacks: Dict[str, Callable] = None):
        """네비게이션 Button들 렌더링
        
        Args:
            callbacks: Button 클릭 콜백 Function들
        """
        if callbacks is None:
            callbacks = {}
        
        # Model Change Button
        if st.Button("🔁 Change Model", use_container_width=True):
            if "on_Change_Model" in callbacks:
                callbacks["on_Change_Model"]()
            else:
                st.switch_page("streamlit_app.py")
        
        if st.Button("📋 Chat History", use_container_width=True):
            if "on_chat_history" in callbacks:
                callbacks["on_chat_history"]()
            else:
                st.switch_page("pages/02_Chat_History.py")
        
        if st.Button("✨ New Chat", use_container_width=True):
            if "on_new_chat" in callbacks:
                callbacks["on_new_chat"]()
    
    def render_settings_section(self, callbacks: Dict[str, Callable] = None):
        """Configuration 섹션 렌더링
        
        Args:
            callbacks: Configuration Change 콜백 Function들
        """
        if callbacks is None:
            callbacks = {}
        
        st.markdown("### ⚙️ Settings")
        
        if "on_Theme_toggle" in callbacks:
            Theme_Manager = st.session_state.get('Theme_Manager')
            if Theme_Manager:
                Theme_Manager.create_Theme_toggle(st)
        
        current_Debug = st.session_state.get('Debug_mode', False)
        Debug_mode = st.checkbox("🐞 Debug Mode", value=current_Debug)
        
        if Debug_mode != current_Debug:
            if "on_Debug_mode_Change" in callbacks:
                callbacks["on_Debug_mode_Change"](Debug_mode)
    
    def render_session_stats(self, stats: Dict[str, Any]):
        """세션 통계 표시
        
        Args:
            stats: 세션 통계 Data
        """
        with st.expander("📊 Session Stats", expanded=False):
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Messages", stats.get("Messages_count", 0))
                st.metric("Events", stats.get("events_count", 0))
            with col2:
                st.metric("Steps", stats.get("steps_count", 0))
                st.metric("Time", f"{stats.get('elapsed_time', 0)}s")
    
    def render_Debug_info(self, Debug_info: Dict[str, Any]):
        """Debug 정보 표시
        
        Args:
            Debug_info: Debug 정보 Data
        """
        if not st.session_state.get('Debug_mode'):
            return
        
        with st.expander("🔍 Debug Info", expanded=False):
            st.markdown("**Session Info:**")
            session_info = {
                "user_id": Debug_info.get("user_id", "Not set"),
                "thread_id": Debug_info.get("thread_id", "Not set")[:8] + "..." if len(Debug_info.get("thread_id", "")) > 8 else Debug_info.get("thread_id", "Not set"),
            }
            st.json(session_info)
            
            if "Logging" in Debug_info:
                st.markdown("**Logging Info:**")
                st.json(Debug_info["Logging"])
    
    def render_complete_Sidebar(
        self,
        Model_info: Optional[Dict[str, Any]] = None,
        active_Agent: Optional[str] = None,
        Completed_Agents: Optional[List[str]] = None,
        session_stats: Optional[Dict[str, Any]] = None,
        Debug_info: Optional[Dict[str, Any]] = None,
        callbacks: Optional[Dict[str, Callable]] = None
    ):
        """완전한 Sidebar 렌더링
        
        Args:
            Model_info: Model 정보
            active_Agent: 활성 Agent
            Completed_Agents: Completed된 Agent 목록
            session_stats: 세션 통계
            Debug_info: Debug 정보
            callbacks: 콜백 Function들
        """
        with st.Sidebar:
            # Agent Status
            Agents_container = st.container()
            self.render_Agent_Status(Agents_container, active_Agent, Completed_Agents)
            
            st.divider()
            
            self.render_Model_info(Model_info)
            st.divider()
            
            self.render_navigation_Buttons(callbacks)
            
            st.divider()
            
            self.render_settings_section(callbacks)
            
            if session_stats:
                self.render_session_stats(session_stats)
            
            if Debug_info:
                self.render_Debug_info(Debug_info)
    
    def hide_Sidebar(self):
        """Sidebar 숨기기 (CSS 사용)"""
        st.markdown("""
        <style>
            [Data-testid="stSidebarNav"] {
                display: none;
            }
            
            section[Data-testid="stSidebar"] {
                display: none !important;
            }
            
            /* 메인 컨텐트를 전체 화면에 확장 */
            .main .block-container {
                padding-left: 1rem;
                padding-right: 1rem;
                max-width: none;
            }
        </style>
        """, unsafe_allow_html=True)
    
    def show_back_Button(self, callback: Callable = None, text: str = "← Back"):
        """뒤로가기 Button 표시
        
        Args:
            callback: 클릭 콜백 Function
            text: Button 텍스트
            
        Returns:
            bool: Button이 클릭되었는지 여부
        """
        if st.Button(text, use_container_width=True):
            if callback:
                callback()
                return True
            return True
        return False
