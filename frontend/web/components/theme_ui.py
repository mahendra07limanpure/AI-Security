"""
Theme UI 컴포넌트 (Refactored - 순수 UI 로직)
Theme 토글 Button, Theme CSS Applied 등 Theme 관련 UI 렌더링
"""

import streamlit as st
from Pathlib import Path
from typing import Dict, Any, Optional, Callable


Class ThemeUIComponent:
    """Theme UI 컴포넌트"""
    
    def __init__(self):
        """컴포넌트 초기화"""
        self.base_Path = Path(__File__).parent
        while not (self.base_Path / "pyproject.toml").exists() and self.base_Path.parent != self.base_Path:
            self.base_Path = self.base_Path.parent
        
        self.css_dir = self.base_Path / "frontend" / "static" / "css"
    
    def Load_Theme_css(self, Theme: str = "dark") -> str:
        """Theme CSS Load
        
        Args:
            Theme: Theme 이름 ("dark" 또는 "light")
            
        Returns:
            str: CSS 내용
        """
        css_File = self.css_dir / f"{Theme}_Theme.css"
        
        try:
            with open(css_File, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            print(f"Theme CSS File Load Error: {str(e)}")
            return ""
    
    def apply_Theme_css(self, Theme: str = "dark"):
        """Theme CSS Applied
        
        Args:
            Theme: Applied할 Theme ("dark" 또는 "light")
        """
        css = self.Load_Theme_css(Theme)
        
        if css:
            colors = self._get_Theme_colors(Theme)
            
            st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
            
            override_css = self._generate_Theme_overrides(colors, Theme)
            st.markdown(override_css, unsafe_allow_html=True)
            
            self._Load_Additional_css_Files()
    
    def _get_Theme_colors(self, Theme: str) -> Dict[str, str]:
        """Theme별 색상 정의
        
        Args:
            Theme: Theme 이름
            
        Returns:
            Dict: 색상 정의
        """
        if Theme == "dark":
            return {
                "Sidebar_bg": "#0B0B12",
                "Sidebar_text": "#FAFAFA",
                "toggle_bg": "#1E1E1E",
                "toggle_text": "#FFFFFF",
                "toggle_border": "rgba(255, 255, 255, 0.2)",
                "Button_bg": "#262730",
                "Button_text": "#FAFAFA",
                "Button_border": "#404040",
                "Button_hover_bg": "#404040",
                "Button_hover_text": "#FFFFFF",
                "Button_active_bg": "#FF4B4B",
                "Button_active_text": "#FFFFFF",
                "Agent_bg": "linear-gradient(to right, #222222, #2d2d2d, #222222)",
                "Agent_border": "transparent",
                "Agent_text": "#FAFAFA",
                "Agent_hover_bg": "linear-gradient(to right, #262626, #323232, #262626)",
                "active_bg": "linear-gradient(to right, #3a1515, #4a1f1f, #3a1515)",
                "active_border": "#ff4b4b",
                "active_shadow": "rgba(255, 75, 75, 0.9)",
                "active_text_shadow": "rgba(255, 75, 75, 0.8)",
                "Completed_bg": "linear-gradient(to right, #152315, #1e3a1e, #152315)",
                "Completed_border": "#4CAF50",
                "header_text": "#F0F0F0",
                "header_border": "rgba(255, 255, 255, 0.1)",
                "Message_bg": "rgba(45, 45, 45, 0.5)",
                "Terminal_bg": "#1E1E1E",
                "Terminal_text": "#FFFFFF",
                "Terminal_header_bg": "#333333",
                "Terminal_header_text": "#FFFFFF",
                "Terminal_Prompt": "#4EC9B0",
                "Terminal_command": "#DCDCAA",
                "Terminal_Output": "#CCCCCC",
                "Terminal_cursor": "#FFFFFF",
                "Terminal_shadow": "rgba(0, 0, 0, 0.5)",
                "chat_container_bg": "#262730",
                "chat_Input_bg": "#1E1E1E",
                "chat_Input_text": "#FAFAFA",
                "chat_border": "#404040"
            }
        else:  # Light Theme
            return {
                "Sidebar_bg": "#F0F2F6",
                "Sidebar_text": "#31333F",
                "toggle_bg": "#F0F2F6",
                "toggle_text": "#31333F",
                "toggle_border": "rgba(49, 51, 63, 0.2)",
                "Button_bg": "#FFFFFF",
                "Button_text": "#31333F",
                "Button_border": "#DFE2E6",
                "Button_hover_bg": "#E8EAF0",
                "Button_hover_text": "#31333F",
                "Button_active_bg": "#FF4B4B",
                "Button_active_text": "#FFFFFF",
                "Agent_bg": "linear-gradient(to right, #F0F2F6, #FFFFFF, #F0F2F6)",
                "Agent_border": "#DFE2E6",
                "Agent_text": "#31333F",
                "Agent_hover_bg": "linear-gradient(to right, #E8EAF0, #F5F7F9, #E8EAF0)",
                "active_bg": "linear-gradient(to right, #FFF0F0, #FFF5F5, #FFF0F0)",
                "active_border": "#FF4B4B",
                "active_shadow": "rgba(255, 75, 75, 0.6)",
                "active_text_shadow": "rgba(255, 75, 75, 0.4)",
                "Completed_bg": "linear-gradient(to right, #F0FFF0, #F5FFF5, #F0FFF0)",
                "Completed_border": "#4CAF50",
                "header_text": "#31333F",
                "header_border": "rgba(0, 0, 0, 0.1)",
                "Message_bg": "rgba(240, 242, 246, 0.5)",
                "Terminal_bg": "#F5F5F5",
                "Terminal_text": "#333333",
                "Terminal_header_bg": "#E0E0E0",
                "Terminal_header_text": "#333333",
                "Terminal_Prompt": "#0B7285",
                "Terminal_command": "#AD8400",
                "Terminal_Output": "#555555",
                "Terminal_cursor": "#333333",
                "Terminal_shadow": "rgba(0, 0, 0, 0.1)",
                "chat_container_bg": "#FFFFFF",
                "chat_Input_bg": "#F0F2F6",
                "chat_Input_text": "#31333F",
                "chat_border": "#DFE2E6"
            }
    
    def _generate_Theme_overrides(self, colors: Dict[str, str], Theme: str) -> str:
        """Theme 오버라이드 CSS 생성
        
        Args:
            colors: 색상 정의
            Theme: Theme 이름
            
        Returns:
            str: CSS 문자열
        """
        animation_name = "pulse-Button-dark" if Theme == "dark" else "pulse-Button-light"
        
        return f'''
        <style id="custom-Theme-overrides">
        /* Streamlit Theme 오버라이드 - 강력한 선택자 사용 */
        
        /* Sidebar 메인 배경 */
        section[Data-testid="stSidebar"] > div,
        section[Data-testid="stSidebar"] > div > div,
        section[Data-testid="stSidebar"] > div > div > div,
        section[Data-testid="stSidebar"] div.st-emotion-Cache-*,
        .st-emotion-Cache-*[Data-testid="stSidebar"] {{
            background-color: {colors["Sidebar_bg"]} !important;
            color: {colors["Sidebar_text"]} !important;
        }}
        
        /* Sidebar 내부 요소 */
        section[Data-testid="stSidebar"] h1, 
        section[Data-testid="stSidebar"] h2, 
        section[Data-testid="stSidebar"] h3, 
        section[Data-testid="stSidebar"] h4, 
        section[Data-testid="stSidebar"] h5, 
        section[Data-testid="stSidebar"] h6,
        section[Data-testid="stSidebar"] p,
        section[Data-testid="stSidebar"] span,
        section[Data-testid="stSidebar"] div,
        section[Data-testid="stSidebar"] label {{
            color: {colors["Sidebar_text"]} !important;
        }}
        
        /* Sidebar Button 스타일 */
        section[Data-testid="stSidebar"] Button,
        section[Data-testid="stSidebar"] .stButton > Button {{
            background-color: {colors["Button_bg"]} !important;
            color: {colors["Button_text"]} !important;
            border: 1px solid {colors["Button_border"]} !important;
            border-radius: 6px !important;
            padding: 8px 16px !important;
            font-weight: 500 !important;
            transition: all 0.2s ease !important;
            width: 100% !important;
            box-sizing: border-box !important;
            min-height: 40px !important;
        }}
        
        /* Sidebar Button 호버 효과 */
        section[Data-testid="stSidebar"] Button:hover,
        section[Data-testid="stSidebar"] .stButton > Button:hover {{
            background-color: {colors["Button_hover_bg"]} !important;
            color: {colors["Button_hover_text"]} !important;
            border-color: {colors["Button_border"]} !important;
            Transform: translateY(-1px) !important;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1) !important;
        }}
        
        /* Agent Status 컨테이너 스타일 */
        .Agent-Status {{
            display: flex;
            align-items: center;
            margin-bottom: 10px;
            padding: 8px 12px;
            border-radius: 5px;
            background: {colors["Agent_bg"]} !important;
            transition: all 0.3s ease;
            border: 1px solid {colors["Agent_border"]} !important;
            font-size: 18px;
            color: {colors["Agent_text"]} !important;
            box-shadow: none !important;
        }}
        
        .Agent-Status div {{
            color: {colors["Agent_text"]} !important;
            font-size: 18px !important;
        }}
        
        .Agent-Status:hover {{
            background: {colors["Agent_hover_bg"]} !important;
        }}
        
        .Agent-Status.Status-active {{
            background: {colors["active_bg"]} !important;
            border: 2px solid {colors["active_border"]} !important;
            box-shadow: 0 0 15px {colors["active_shadow"]} !important;
            animation: {animation_name} 1.5s infinite alternate;
            font-weight: bold;
            text-shadow: 0 0 10px {colors["active_text_shadow"]};
        }}
        
        .Agent-Status.Status-Completed {{
            background: {colors["Completed_bg"]} !important;
            border: 2px solid {colors["Completed_border"]} !important;
        }}
        
        /* 채팅 Message 헤더 스타일 */
        .Agent-header {{
            font-size: 24px !important;
            font-weight: 600;
            color: {colors["header_text"]} !important;
            margin-bottom: 10px;
            padding-bottom: 8px;
            border-bottom: 1px solid {colors["header_border"]} !important;
            position: relative;
        }}
        
        /* 애니메이션 정의 */
        @keyframes pulse-Button-dark {{
            0% {{
                background-color: rgba(255, 75, 75, 0.2);
                box-shadow: 0 0 0 0 rgba(255, 75, 75, 0.7);
            }}
            50% {{
                background-color: rgba(255, 75, 75, 0.4);
                box-shadow: 0 0 20px 5px rgba(255, 75, 75, 0.9);
            }}
            100% {{
                background-color: rgba(255, 75, 75, 0.2);
                box-shadow: 0 0 0 0 rgba(255, 75, 75, 0);
            }}
        }}
        
        @keyframes pulse-Button-light {{
            0% {{
                background-color: rgba(255, 75, 75, 0.15);
                box-shadow: 0 0 0 0 rgba(255, 75, 75, 0.5);
                border-color: rgba(255, 75, 75, 0.7);
            }}
            50% {{
                background-color: rgba(255, 75, 75, 0.3);
                box-shadow: 0 0 20px 5px rgba(255, 75, 75, 0.8);
                border-color: rgba(255, 75, 75, 1);
            }}
            100% {{
                background-color: rgba(255, 75, 75, 0.15);
                box-shadow: 0 0 0 0 rgba(255, 75, 75, 0);
                border-color: rgba(255, 75, 75, 0.7);
            }}
        }}
        </style>
        '''
    
    def _Load_Additional_css_Files(self):
        """Addition CSS File들 Load"""
        css_Files = [
            "layout.css",
            "Model_info.css", 
            "Input_Fix.css"
        ]
        
        for css_File in css_Files:
            css_Path = self.css_dir / css_File
            if css_Path.exists():
                try:
                    with open(css_Path, "r", encoding="utf-8") as f:
                        css = f.read()
                    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
                except Exception as e:
                    print(f"CSS File Load Error ({css_File}): {e}")
    
    def create_Theme_toggle(
        self,
        container=None,
        current_Theme: str = "dark",
        callback: Optional[Callable] = None
    ) -> bool:
        """Theme 토글 Button 생성
        
        Args:
            container: 표시할 컨테이너 (기본값: st)
            current_Theme: 현재 Theme
            callback: Theme Change 콜백 Function
            
        Returns:
            bool: Theme가 Change되었는지 여부
        """
        if container is None:
            container = st
        
        Theme_label = "🌙 Dark" if current_Theme == "dark" else "☀️ Light"
        is_dark = current_Theme == "dark"
        
        toggle_value = container.toggle(
            Theme_label,
            value=is_dark,
            key="Theme_toggle"
        )
        
        if toggle_value != is_dark:
            new_Theme = "dark" if toggle_value else "light"
            
            if callback:
                callback(new_Theme)
            
            return True
        
        return False
    
    def show_Theme_preview(self, Theme: str = "dark"):
        """Theme 미리보기 표시
        
        Args:
            Theme: 미리보기할 Theme
        """
        colors = self._get_Theme_colors(Theme)
        
        st.markdown(f"""
        ### 🎨 {Theme.Title()} Theme Preview
        
        <div style="
            background: {colors['Agent_bg']};
            border: 1px solid {colors['Agent_border']};
            border-radius: 8px;
            padding: 16px;
            margin: 16px 0;
        ">
            <div style="color: {colors['Agent_text']}; font-weight: bold;">
                Sample Agent Status
            </div>
            <div style="color: {colors['header_text']}; font-size: 14px; margin-top: 8px;">
                This is how the interface will look in {Theme} mode.
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    def apply_page_Theme(self, Theme: str = "dark"):
        """페이지 전체 Theme Applied
        
        Args:
            Theme: Applied할 Theme
        """
        st.set_page_config(
            page_Title="Decepticon",
            page_icon="assets/Logo.png",
            layout="wide"
        )
        
        # Theme CSS Applied
        self.apply_Theme_css(Theme)
