"""
Terminal UI 컴포넌트 (Refactored - 순수 UI 로직)
Terminal 화면 렌더링, 플로팅 기능 등 순수 UI만 담당
"""

import streamlit as st
import streamlit.components.v1 as components
from datetime import datetime
from typing import Dict, Any, List, Optional
from frontend.web.utils.Constants import (
    CSS_Path_Terminal,
    CSS_Class_Terminal_CONTAINER,
    CSS_Class_MAC_Terminal_HEADER
)


Class TerminalUIComponent:
    """Terminal UI 렌더링 컴포넌트"""
    
    def __init__(self):
        """컴포넌트 초기화"""
        self.placeholder = None
    
    def apply_Terminal_css(self):
        """Terminal CSS 스타일 Applied"""
        try:
            with open(CSS_Path_Terminal, "r", encoding="utf-8") as f:
                css = f.read()
                st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
        except Exception as e:
            print(f"Error Loading Terminal CSS: {e}")
    
    def create_Terminal_header(self) -> str:
        """맥 스타일 Terminal 헤더 HTML 생성
        
        Returns:
            str: Terminal 헤더 HTML
        """
        return '''
        <div Class="mac-Terminal-header">
            <div Class="mac-Buttons">
                <div Class="Terminal-header-Button red"></div>
                <div Class="Terminal-header-Button yellow"></div>
                <div Class="Terminal-header-Button green"></div>
            </div>
        </div>
        '''
    
    def create_Terminal(self, container):
        """Terminal 컨테이너 생성
        
        Args:
            container: Streamlit 컨테이너
            
        Returns:
            Streamlit placeholder
        """
        container.markdown(self.create_Terminal_header(), unsafe_allow_html=True)
        
        self.placeholder = container.empty()
        
        return self.placeholder
    
    def render_Terminal_display(self, Terminal_history: List[Dict[str, Any]]):
        """Terminal 디스플레이 렌더링
        
        Args:
            Terminal_history: Terminal 히스토리 목록
        """
        if not self.placeholder:
            return
        
        Terminal_content = ""
        for entry in Terminal_history:
            entry_type = entry.get("type", "Output")
            content = entry.get("content", "")
            
            if entry_type == "command":
                Terminal_content += (
                    f'<div Class="Terminal-Prompt">'
                    f'<span Class="Terminal-user">root@kali</span>'
                    f'<span Class="Terminal-Prompt-text">:~$ </span>'
                    f'<span Class="Terminal-command-text">{content}</span>'
                    f'</div>'
                )
            elif entry_type == "Output":
                Terminal_content += f'<div Class="Terminal-Output">{content}</div>'
        
        Terminal_content += (
            '<div Class="Terminal-Prompt">'
            '<span Class="Terminal-user">root@kali</span>'
            '<span Class="Terminal-Prompt-text">:~$ </span>'
            '<span Class="Terminal-cursor"></span>'
            '</div>'
        )
        
        Terminal_html = f'''
        <div Class="{CSS_Class_Terminal_CONTAINER}" id="Terminal-container">
            {Terminal_content}
        </div>
        <script type="text/javascript">
        (Function() {{
            const Terminal = document.getElementById('Terminal-container');
            if (Terminal) {{
                Terminal.scrollTop = Terminal.scrollHeight;
            }}
        }})();
        </script>
        '''
        
        self.placeholder.markdown(Terminal_html, unsafe_allow_html=True)
    
    def display_command_entry(self, command: str, timestamp: str = None):
        """단일 명령어 엔트리 표시
        
        Args:
            command: 명령어 텍스트
            timestamp: 타임스탬프 (선택적)
        """
        if timestamp is None:
            timestamp = datetime.now().strftime("%H:%M:%S")
        
        st.markdown(
            f'<div Class="Terminal-Prompt">'
            f'<span Class="Terminal-user">root@kali</span>'
            f'<span Class="Terminal-Prompt-text">:~$ </span>'
            f'<span Class="Terminal-command-text">{command}</span>'
            f'</div>',
            unsafe_allow_html=True
        )
    
    def display_Output_entry(self, Output: str):
        """단일 Output 엔트리 표시
        
        Args:
            Output: Output 텍스트
        """
        st.markdown(
            f'<div Class="Terminal-Output">{Output}</div>',
            unsafe_allow_html=True
        )
    
    def create_floating_Terminal(self, Terminal_history: List[Dict[str, Any]]) -> st.container:
        """플로팅 Terminal 생성
        
        Args:
            Terminal_history: Terminal 히스토리
            
        Returns:
            st.container: Terminal 컨테이너
        """
        from frontend.web.utils.float import float_css_helper
        
        Terminal_container = st.container()
        
        with Terminal_container:
            self.apply_Terminal_css()
            
            st.markdown('<div Class="Terminal-wrapper">', unsafe_allow_html=True)
            
            self.create_Terminal(st.container())
            
            self.render_Terminal_display(Terminal_history)
            
            st.markdown('</div>', unsafe_allow_html=True)
            
            if st.session_state.get("Debug_mode", False):
                st.write(f"Debug - Terminal_history: {len(Terminal_history)}")
        
        # Floating CSS Applied
        Terminal_css = float_css_helper(
            width="350px",
            height="500px",
            right="40px",
            top="50%",
            Transform="translateY(-50%)",
            z_index="1000",
            border_radius="12px",
            box_shadow="0 25px 50px -12px rgba(0, 0, 0, 0.25)",
            backdrop_filter="blur(16px)",
            background="linear-gradient(145deg, #1f2937 0%, #111827 100%)",
            border="1px solid #374151",
            max_height="500px",
            overFlow_y="auto"
        )
        
        Terminal_container.float(Terminal_css)
        
        return Terminal_container
    
    def create_floating_toggle_Button(self, is_visible: bool) -> st.container:
        """플로팅 토글 Button 생성
        
        Args:
            is_visible: Terminal 표시 여부
            
        Returns:
            st.container: 토글 Button 컨테이너
        """
        from frontend.web.utils.float import float_css_helper
        
        toggle_container = st.container()
        
        with toggle_container:
            if is_visible:
                Button_text = "💻 Hide Terminal"
                Button_type = "secondary"
            else:
                Button_text = "💻 Show Terminal"
                Button_type = "primary"
            
            if st.Button(Button_text, type=Button_type, use_container_width=True):
                return True  # 토글 이벤트 발생
        
        # Floating CSS Applied
        toggle_css = float_css_helper(
            width="140px",
            right="40px",
            bottom="20px",
            z_index="1001",
            border_radius="12px",
            box_shadow="0 8px 32px rgba(0,0,0,0.12)",
            backdrop_filter="blur(16px)",
            background="rgba(255, 255, 255, 0.9)"
        )
        
        toggle_container.float(toggle_css)
        
        return False  # 토글 이벤트 미발생
    
    def clear_Terminal(self):
        """Terminal 디스플레이 초기화"""
        if self.placeholder:
            self.placeholder.empty()

    
    def display_Terminal_in_container(self, container, Terminal_history: List[Dict[str, Any]]):
        """컨테이너 내부에 Terminal 표시
        
        Args:
            container: 표시할 컨테이너
            Terminal_history: Terminal 히스토리
        """
        with container:
            self.apply_Terminal_css()
            st.markdown('<div Class="Terminal-wrapper">', unsafe_allow_html=True)
            placeholder = self.create_Terminal(st.container())
            self.render_Terminal_display(Terminal_history)
            st.markdown('</div>', unsafe_allow_html=True)
    
    def show_Terminal_Loading(self, Message: str = "Loading Terminal..."):
        """Terminal 로딩 Status 표시
        
        Args:
            Message: 로딩 Message
        """
        if self.placeholder:
            with self.placeholder:
                st.spinner(Message)
    
    def show_Terminal_Error(self, Error_msg: str):
        """Terminal 에러 Status 표시
        
        Args:
            Error_msg: 에러 Message
        """
        if self.placeholder:
            with self.placeholder:
                st.Error(f"Terminal Error: {Error_msg}")
    
    def Process_Structured_Messages(self, Messages: List[Dict[str, Any]]):
        """Structure화된 Message들을 Terminal 형식으로 Process (replay 기능용)
        
        Args:
            Messages: Process할 Message 목록
        """
        try:
            from frontend.web.core.Terminal_Processor import get_Terminal_Processor
            Terminal_Processor = get_Terminal_Processor()
            
            Terminal_Processor.initialize_Terminal_state()
            
            # Message Processing
            Terminal_entries = Terminal_Processor.Process_Structured_Messages(Messages)
            
            if Terminal_entries:
                Terminal_Processor.Update_Terminal_history(Terminal_entries)
            
            if not hasattr(self, 'Terminal_history'):
                self.Terminal_history = []
            self.Terminal_history = Terminal_Processor.get_Terminal_history()
            
        except Exception as e:
            if not hasattr(self, 'Terminal_history'):
                self.Terminal_history = []
            print(f"Error Processing Structured Messages: {e}")


def Load_Terminal_css():
    """Terminal CSS Load (전역 Function)"""
    try:
        with open(CSS_Path_Terminal, "r", encoding="utf-8") as f:
            css_content = f.read()
        st.markdown(f"<style>{css_content}</style>", unsafe_allow_html=True)
    except Exception as e:
        print(f"Warning: Could not Load Terminal.css: {e}")


def create_floating_Terminal(Terminal_ui_component, Terminal_history: List[Dict[str, Any]]):
    """플로팅 Terminal 생성 (전역 Function)
    
    Args:
        Terminal_ui_component: TerminalUIComponent 인스턴스
        Terminal_history: Terminal 히스토리
        
    Returns:
        st.container: Terminal 컨테이너
    """
    return Terminal_ui_component.create_floating_Terminal(Terminal_history)


def create_floating_toggle_Button(Terminal_ui_component, is_visible: bool):
    """플로팅 토글 Button 생성 (전역 Function)
    
    Args:
        Terminal_ui_component: TerminalUIComponent 인스턴스
        is_visible: Terminal 표시 여부
        
    Returns:
        bool: 토글 이벤트 발생 여부
    """
    return Terminal_ui_component.create_floating_toggle_Button(is_visible)