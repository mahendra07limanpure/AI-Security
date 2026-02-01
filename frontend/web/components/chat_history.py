"""
채팅 히스토리 UI 컴포넌트 (Refactored - 순수 UI 로직)
세션 목록 표시, 재현 Button, 익스포트 등 히스토리 UI 렌더링
"""

import streamlit as st
import json
from datetime import datetime
from typing import Dict, Any, List, Optional, Callable
from frontend.web.utils.Constants import ICON, ICON_TEXT, COMPANY_LINK
import time

Class ChatHistoryComponent:
    """채팅 히스토리 UI 컴포넌트"""
    
    def __init__(self):
        """컴포넌트 초기화"""
        pass
    
    def render_page_header(self):
        """페이지 헤더 렌더링"""
        st.Logo(ICON_TEXT, icon_image=ICON, size="large", link=COMPANY_LINK)
        st.Title("📊 :red[Session Logs]")
    
    def render_back_Button(self, callback: Callable = None) -> bool:
        """뒤로가기 Button 렌더링
        
        Args:
            callback: 클릭 콜백 Function
            
        Returns:
            bool: Button이 클릭되었는지 여부
        """
        col1, col2 = st.columns([1, 4])
        with col1:
            if st.Button("← Back", use_container_width=True):
                if callback:
                    callback()
                return True
        return False
    
    def render_empty_state(self):
        """세션이 없을 때의 Status 렌더링
        
        Returns:
            bool: 새 채팅 Button이 클릭되었는지 여부
        """
        st.info("📭 No chat sessions found")
        st.markdown("""
        Start a new Conversation to see your Chat History here.
        """)
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.Button("🚀 Start New Chat", use_container_width=True, type="primary"):
                return True
        return False
    
    def render_sessions_header(self, session_count: int, total_count: int = None):
        """세션 목록 헤더 렌더링
        
        Args:
            session_count: 표시할 세션 수
            total_count: 전체 세션 수 (선택적)
        """
        st.subheader("📋 Recent Sessions")
        if total_count and total_count > session_count:
            st.caption(f"Showing {session_count} of {total_count} sessions")
        else:
            st.caption(f"Showing {session_count} recent sessions")
    
    def render_filter_options(self) -> Dict[str, str]:
        """필터 옵션 렌더링
        
        Returns:
            Dict: 선택된 필터 옵션들
        """
        with st.expander("🔍 Filter Options", expanded=False):
            col1, col2 = st.columns(2)
            
            with col1:
                date_filter = st.selectbox(
                    "Filter by Date",
                    options=["All", "Today", "Last 7 days", "Last 30 days"],
                    index=0
                )
            
            with col2:
                sort_option = st.selectbox(
                    "Sort by",
                    options=["Newest First", "Oldest First", "Most Events"],
                    index=0
                )
        
        return {
            "date_filter": date_filter,
            "sort_option": sort_option
        }
    
    def format_session_time(self, session_time: str) -> str:
        """세션 시간 포맷팅
        
        Args:
            session_time: 원본 시간 문자열
            
        Returns:
            str: 포맷된 시간 문자열
        """
        try:
            dt = datetime.fromisoformat(session_time.replace('Z', '+00:00'))
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        except:
            return session_time[:19] if len(session_time) > 19 else session_time
    
    def render_session_card(
        self, 
        session: Dict[str, Any], 
        index: int,
        callbacks: Optional[Dict[str, Callable]] = None
    ) -> Optional[str]:
        """세션 카드 렌더링
        
        Args:
            session: 세션 Data
            index: 세션 인덱스
            callbacks: 콜백 Function들
            
        Returns:
            Optional[str]: 발생한 액션 ("replay", "details", "export")
        """
        if callbacks is None:
            callbacks = {}
        
        session_id = session.get('session_id', 'Unknown')
        
        with st.container():
            col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
            
            with col1:
                time_str = self.format_session_time(session.get('start_time', ''))
                st.markdown(f"**🕒 {time_str}**")
                st.caption(f"Session: {session_id[:16]}...")
                
                preview_text = session.get('preview', "No user Input found")
                if len(preview_text) > 100:
                    preview_text = preview_text[:100] + "..."
                st.caption(f"💬 {preview_text}")
                
                Model_info = session.get('Model')
                if Model_info:
                    st.caption(f"🤖 Model: {Model_info}")
            
            with col2:
                st.metric("Events", session.get('event_count', 0))
            
            with col3:
                if st.Button("📄 Details", key=f"details_{index}", use_container_width=True):
                    return "details"
            
            with col4:
                if st.Button("🎬 Replay", key=f"replay_{index}", use_container_width=True, type="primary"):
                    if "on_replay" in callbacks:
                        callbacks["on_replay"](session_id)
                    return "replay"
            
            col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
            with col4:
                export_Filename = f"session_{session_id[:8]}_{datetime.now().strftime('%Y%m%d')}.json"
                
                if "get_export_Data" in callbacks:
                    export_Data = callbacks["get_export_Data"](session_id)
                    if export_Data:
                        st.downLoad_Button(
                            label="💾 Export",
                            Data=export_Data,
                            File_name=export_Filename,
                            mime="application/json",
                            key=f"export_{index}",
                            use_container_width=True
                        )
                    else:
                        st.Button("❌ Export", disabled=True, key=f"export_disabled_{index}", use_container_width=True)
            
            st.divider()
        
        return None
    
    def render_session_details(self, session: Dict[str, Any]):
        """세션 상세 정보 렌더링
        
        Args:
            session: 세션 Data
        """
        session_id = session.get('session_id', 'Unknown')
        
        with st.expander(f"Session Details - {session_id[:16]}...", expanded=True):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Session Info:**")
                session_info = {
                    "Session ID": session_id,
                    "Start Time": session.get('start_time', 'Unknown'),
                    "Event Count": session.get('event_count', 0),
                    "Model": session.get('Model', 'Unknown')
                }
                st.json(session_info)
            
            with col2:
                st.markdown("**Preview:**")
                preview = session.get('preview', 'No preview available')
                st.text_area("Content", value=preview, height=100, disabled=True)
    
    def render_sessions_list(
        self, 
        sessions: List[Dict[str, Any]], 
        callbacks: Optional[Dict[str, Callable]] = None
    ):
        """세션 목록 렌더링
        
        Args:
            sessions: 세션 목록
            callbacks: 콜백 Function들
        """
        filter_options = self.render_filter_options()
        
        filtered_sessions = sessions  # 필터링된 세션들
        
        st.divider()
        
        for i, session in enumerate(filtered_sessions):
            action = self.render_session_card(session, i, callbacks)
            
            if action == "details":
                self.render_session_details(session)
    
    def render_complete_history_page(
        self,
        sessions: List[Dict[str, Any]] = None,
        callbacks: Optional[Dict[str, Callable]] = None
    ):
        """완전한 히스토리 페이지 렌더링
        
        Args:
            sessions: 세션 목록
            callbacks: 콜백 Function들
        """
        self.hide_Sidebar()
        
        self.render_page_header()
        
        if self.render_back_Button():
            if callbacks and "on_back" in callbacks:
                callbacks["on_back"]()
        
        if not sessions:
            if self.render_empty_state():
                if callbacks and "on_new_chat" in callbacks:
                    callbacks["on_new_chat"]()
        else:
            self.render_sessions_header(len(sessions))
            
            self.render_sessions_list(sessions, callbacks)
    
    def hide_Sidebar(self):
        """Sidebar 숨기기"""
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
    
    def show_Loading_state(self, Message: str = "Loading sessions..."):
        """로딩 Status 표시
        
        Args:
            Message: 로딩 Message
        """
        with st.spinner(Message):
            time.sleep(0.1)
    
    def show_Error_state(self, Error_msg: str):
        """에러 Status 표시
        
        Args:
            Error_msg: 에러 Message
            
        Returns:
            bool: 재시도 Button이 클릭되었는지 여부
        """
        st.Error(f"Error Loading sessions: {Error_msg}")
        
        if st.Button("🔄 Retry", use_container_width=True):
            return True
        return False
    
    def show_replay_start_Message(self, session_id: str):
        """재현 시작 Message 표시 (Removal됨 - 바로 재현)
        
        Args:
            session_id: 세션 ID
        """
        pass
