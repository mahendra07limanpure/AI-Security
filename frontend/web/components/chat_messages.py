"""
채팅 Message 렌더링 컴포넌트 (Refactored - 순수 UI 로직)
Message 표시, 타이핑 애니메이션 등 순수 UI 렌더링만 담당
"""

import streamlit as st
import re
import time
from datetime import datetime
from typing import Dict, Any, List, Optional
from frontend.web.utils.Constants import CSS_Path_CHAT_UI, CSS_Path_Agent_Status
from src.utils.Agents import AgentManager


Class ChatMessagesComponent:
    """채팅 Message 렌더링 컴포넌트"""
    
    def __init__(self):
        """컴포넌트 초기화"""
        self._setup_styles()
        if "Message_counter" not in st.session_state:
            st.session_state.Message_counter = 0
    
    def _setup_styles(self):
        """CSS 스타일 Configuration"""
        try:
            with open(CSS_Path_CHAT_UI, "r", encoding="utf-8") as f:
                chat_css = f.read()
            st.html(f"<style>{chat_css}</style>")
            
            # Agent Status CSS Load
            with open(CSS_Path_Agent_Status, "r", encoding="utf-8") as f:
                Agent_Status_css = f.read()
            st.html(f"<style>{Agent_Status_css}</style>")
            
        except Exception as e:
            print(f"Error Loading CSS: {e}")
    
    
    def simulate_typing(self, text: str, placeholder, speed: float = 0.005):
        """타이핑 애니메이션 시뮬레이션
        
        Args:
            text: 표시할 텍스트
            placeholder: Streamlit placeholder
            speed: 타이핑 속도
        """
        code_blocks = []
        code_block_pattern = r'```.*?```'
        for match in re.finditer(code_block_pattern, text, re.DOTALL):
            code_blocks.append((match.start(), match.end()))
        
        result = ""
        i = 0
        chars_per_Update = 5  # Performance Optimization
        
        while i < len(text):
            code_block_to_add = None
            
            for start, end in code_blocks:
                if i == start:
                    code_block_to_add = text[start:end]
                    break
                elif start < i < end:
                    i += 1
                    continue
            
            if code_block_to_add:
                result += code_block_to_add
                i = end
                placeholder.markdown(result)
                time.sleep(speed * 2)
            else:
                end_pos = min(i + chars_per_Update, len(text))
                
                for block_start, _ in code_blocks:
                    if block_start > i:
                        end_pos = min(end_pos, block_start)
                        break
                
                result += text[i:end_pos]
                i = end_pos
                
                placeholder.markdown(result)
                time.sleep(speed)
    
    def display_Messages(self, Structured_Messages: List[Dict[str, Any]], container=None):
        """Structure화된 Message 목록을 UI에 표시
        
        Args:
            Structured_Messages: 표시할 Message 목록
            container: 표시할 컨테이너 (기본값: st)
        """
        if container is None:
            container = st
            
        for Message in Structured_Messages:
            Message_type = Message.get("type", "")
            
            if Message_type == "user":
                self.display_user_Message(Message, container)
            elif Message_type == "ai":
                self.display_Agent_Message(Message, container, streaming=False)
            elif Message_type == "Tool":
                self.display_Tool_Message(Message, container)
    
    def display_user_Message(self, Message: Dict[str, Any], container=None):
        """사용자 Message UI 표시
        
        Args:
            Message: 사용자 Message Data
            container: 표시할 컨테이너
        """
        if container is None:
            container = st
            
        content = Message.get("content", "")
        
        with container.chat_Message("user"):
            st.markdown(f'<div style="text-align: left;">{content}</div>', unsafe_allow_html=True)
    
    def display_Agent_Message(self, Message: Dict[str, Any], container=None, streaming: bool = True):
        """AI Agent Message UI 표시
        
        Args:
            Message: Agent Message Data
            container: 표시할 컨테이너
            streaming: 스트리밍 모드 여부
        """
        if container is None:
            container = st
            
        display_name = Message.get("display_name", "Agent")
        avatar = Message.get("avatar", "🤖")
        
        if "Data" in Message and isinstance(Message["Data"], dict):
            content = Message["Data"].get("content", "")
            Tool_calls = Message.get("Tool_calls", [])
        else:
            content = Message.get("content", "")
            Tool_calls = Message.get("Tool_calls", [])
        
        namespace = Message.get("namespace", "")
        if namespace:
            if isinstance(namespace, str):
                namespace_list = [namespace]
            else:
                namespace_list = namespace
            
            from src.utils.Message import get_Agent_name
            Agent_name_for_color = get_Agent_name(namespace_list)
            if Agent_name_for_color == "Unknown":
                Agent_name_for_color = display_name
        else:
            Agent_name_for_color = display_name
        
        Agent_color = AgentManager.get_frontend_color(Agent_name_for_color)
        Agent_Class = AgentManager.get_css_Class(Agent_name_for_color)
        
        st.session_state.Message_counter += 1
        
        with container.chat_Message("assistant", avatar=avatar):
            st.markdown(
                f'<div Class="Agent-header {Agent_Class}"><strong style="color: {Agent_color}">{display_name}</strong></div>', 
                unsafe_allow_html=True
            )
            
            if content:
                text_placeholder = st.empty()
                
                is_replay_mode = st.session_state.get("replay_mode", False)
                if streaming and len(content) > 50 and not is_replay_mode:
                    self.simulate_typing(content, text_placeholder, speed=0.005)
                else:
                    text_placeholder.write(content)
            elif not Tool_calls:
                st.write("No content available")
            
            if Tool_calls:
                for i, Tool_call in enumerate(Tool_calls):
                    self._display_Tool_call(Tool_call)
    
    def _display_Tool_call(self, Tool_call: Dict[str, Any]):
        """Tool call 정보 표시
        
        Args:
            Tool_call: Tool call Data
        """
        Tool_name = Tool_call.get("name", "Unknown Tool")
        Tool_args = Tool_call.get("args", {})
        
        try:
            from src.utils.Message import Parse_Tool_call
            Tool_call_Message = Parse_Tool_call(Tool_call)
        except Exception as e:
            Tool_call_Message = f"Tool call Error: {str(e)}"
        
        with st.expander(f"**{Tool_call_Message}**", expanded=False):
            col1, col2 = st.columns([1, 3])
            
            with col1:
                st.markdown("**Tool:**")
                st.markdown("**ID:**")
                if Tool_args:
                    st.markdown("**Arguments:**")
            
            with col2:
                st.markdown(f"`{Tool_name}`")
                st.markdown(f"`{Tool_call.get('id', 'N/A')}`")
                if Tool_args:
                    import json
                    st.code(json.dumps(Tool_args, indent=2), Language="json")
                else:
                    st.markdown("`No arguments`")
    
    def display_Tool_Message(self, Message: Dict[str, Any], container=None):
        """Tool Message UI 표시
        
        Args:
            Message: Tool Message Data
            container: 표시할 컨테이너
        """
        if container is None:
            container = st
            
        Tool_display_name = Message.get("Tool_display_name", "Tool")
        content = Message.get("content", "")
        
        Tool_color = AgentManager.get_frontend_color("Tool")
        Tool_Class = "Tool-Message"
        
        st.session_state.Message_counter += 1
        
        with container.chat_Message("Tool", avatar="🔧"):
            st.markdown(
                f'<div Class="Agent-header {Tool_Class}"><strong style="color: {Tool_color}">{Tool_display_name}</strong></div>', 
                unsafe_allow_html=True
            )
            
            if content:
                if len(content) > 5000:
                    st.code(content[:5000] + "\n[Output truncated...]")
                    with st.expander("More.."):
                        st.text(content)
                else:
                    st.code(content)
    
    def show_Processing_Status(self, label: str = "Processing...", expanded: bool = True):
        """Process 중 Status 표시
        
        Args:
            label: Status 라벨
            expanded: 확장 여부
            
        Returns:
            Streamlit Status Object
        """
        return st.Status(label, expanded=expanded)
    
    def display_Loading_Message(self, Message: str = "Loading..."):
        """로딩 Message 표시
        
        Args:
            Message: 로딩 Message
        """
        with st.spinner(Message):
            time.sleep(0.1)  # 최소 표시 시간
    
    def display_Error_Message(self, Error_msg: str):
        """에러 Message 표시
        
        Args:
            Error_msg: 에러 Message
        """
        st.Error(Error_msg)
    
    def display_success_Message(self, success_msg: str):
        """성공 Message 표시
        
        Args:
            success_msg: 성공 Message
        """
        st.success(success_msg)
    
    def display_Warning_Message(self, Warning_msg: str):
        """Warning Message 표시
        
        Args:
            Warning_msg: Warning Message
        """
        st.Warning(Warning_msg)
    
    def display_info_Message(self, info_msg: str):
        """정보 Message 표시
        
        Args:
            info_msg: 정보 Message
        """
        st.info(info_msg)
