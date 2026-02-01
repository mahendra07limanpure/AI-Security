"""
Model Selection UI 컴포넌트 (Refactored - 순수 UI 로직)
Model Selection 인터페이스 렌더링만 담당
"""

import streamlit as st
import time
from typing import Dict, Any, List, Optional, Tuple, Callable
from frontend.web.utils.Constants import PROVIDERS


Class ModelSelectionComponent:
    """Model Selection UI 컴포넌트"""
    
    def __init__(self):
        """컴포넌트 초기화"""
        pass
    
    def get_provider_info(self, provider: str) -> Dict[str, str]:
        """프로바이더 정보 반환
        
        Args:
            provider: 프로바이더 이름
            
        Returns:
            Dict: 프로바이더 정보
        """
        provider_info = {
            "Anthropic": {"name": "Anthropic"},
            "OpenAI": {"name": "OpenAI"},
            "DeepSeek": {"name": "DeepSeek"},
            "Gemini": {"name": "Gemini"},
            "Groq": {"name": "Groq"},
            "Ollama": {"name": "Ollama"}
        }
        return provider_info.get(provider, {"name": provider})
    
    def display_Loading_state(self, Message: str = "Loading available Models..."):
        """로딩 Status 표시
        
        Args:
            Message: 로딩 Message
        """
        with st.spinner(Message):
            time.sleep(0.1)  # 최소 표시 시간
    
    def display_Error_state(self, Error_msg: str, info_msg: str = None):
        """에러 Status 표시
        
        Args:
            Error_msg: 에러 Message
            info_msg: Addition 정보 Message
        """
        st.Error(Error_msg)
        if info_msg:
            st.info(info_msg)
    
    def display_success_Message(self, Message: str):
        """성공 Message 표시
        
        Args:
            Message: 성공 Message
        """
        st.success(Message)
    
    def render_page_header(self):
        """페이지 헤더 렌더링"""
        st.markdown("### Select AI Model")
        st.markdown("Choose the AI Model for your red team operations")
    
    def render_current_Model_info(self, current_Model: Optional[Dict[str, Any]] = None):
        """현재 선택된 Model 정보 표시
        
        Args:
            current_Model: 현재 Model 정보
            
        Returns:
            bool: Model Change Button이 클릭되었는지 여부
        """
        if current_Model:
            Model_name = current_Model.get('display_name', 'Unknown')
            st.success(f"✅ Current Model: {Model_name}")
            
            if st.Button("🔄 Change Model", use_container_width=True):
                return True
            
            st.divider()
        
        return False
    
    def render_provider_selection(
        self, 
        providers: List[str], 
        default_index: int = 0
    ) -> str:
        """프로바이더 선택 UI 렌더링
        
        Args:
            providers: 사용 가능한 프로바이더 목록
            default_index: 기본 선택 인덱스
            
        Returns:
            str: 선택된 프로바이더
        """
        provider_options = []
        provider_mapping = {}
        
        for provider_key in providers:
            provider_info = self.get_provider_info(provider_key)
            display_text = provider_info['name']
            provider_options.append(display_text)
            provider_mapping[display_text] = provider_key
        
        selected_provider_display = st.selectbox(
            "Provider",
            options=provider_options,
            index=default_index,
            help="Choose your service provider",
            key="provider_selection"
        )
        
        return provider_mapping[selected_provider_display]
    
    def render_Model_selection(
        self,
        Models: List[Dict[str, Any]],
        selected_provider: str,
        default_index: int = 0
    ) -> Optional[str]:
        """Model Selection UI 렌더링
        
        Args:
            Models: 사용 가능한 Model 목록
            selected_provider: 선택된 프로바이더
            default_index: 기본 선택 인덱스
            
        Returns:
            Optional[str]: 선택된 Model 표시 이름
        """
        if not Models:
            st.Warning(f"No Models available for {selected_provider}")
            return None
        
        Model_options = []
        Model_mapping = {}
        
        for Model in Models:
            # Clean Model name - remove provider preFix and simplify
            display_name = Model.get('display_name', 'Unknown Model')
            
            # Clean up display name
            for preFix in [f"[{selected_provider}]", f"[{selected_provider.lower()}]", 
                         f"{selected_provider}", f"{selected_provider.lower()}"]:
                if preFix in display_name:
                    display_name = display_name.replace(f"{preFix} ", "").replace(preFix, "")
            
            Model_options.append(display_name)
            Model_mapping[display_name] = Model
        
        selected_Model_display = st.selectbox(
            "Model",
            options=Model_options,
            index=default_index,
            help="Choose the specific Model variant",
            key="Model_selection"
        )
        
        return selected_Model_display
    
    def render_initialize_Button(self) -> bool:
        """초기화 Button 렌더링
        
        Returns:
            bool: Button이 클릭되었는지 여부
        """
        return st.Button("Initialize AI Agents", type="primary", use_container_width=True)
    
    def render_complete_selection_ui(
        self,
        providers_Data: Dict[str, List[Dict[str, Any]]],
        current_Model: Optional[Dict[str, Any]] = None,
        default_provider: Optional[str] = None,
        default_Model: Optional[Dict[str, Any]] = None,
        callbacks: Optional[Dict[str, Callable]] = None
    ) -> Optional[Dict[str, Any]]:
        """완전한 Model Selection UI 렌더링
        
        Args:
            providers_Data: 프로바이더별 Model Data
            current_Model: 현재 선택된 Model
            default_provider: 기본 프로바이더
            default_Model: 기본 Model
            callbacks: 콜백 Function들
            
        Returns:
            Optional[Dict]: 선택된 Model 정보
        """
        if callbacks is None:
            callbacks = {}
        
        self.render_page_header()
        
        if self.render_current_Model_info(current_Model):
            if "on_Model_Change" in callbacks:
                callbacks["on_Model_Change"]()
            return None
        
        providers = list(providers_Data.keys())
        
        default_provider_index = 0
        if default_provider and default_provider in providers:
            default_provider_index = providers.index(default_provider)
        
        selected_provider = self.render_provider_selection(providers, default_provider_index)
        
        # Model Selection
        if selected_provider in providers_Data:
            Models = providers_Data[selected_provider]
            
            default_Model_index = 0
            if default_Model and Models:
                for idx, Model in enumerate(Models):
                    if Model.get('Model_name') == default_Model.get('Model_name'):
                        default_Model_index = idx
                        break
            
            # Model Selection UI
            selected_Model_display = self.render_Model_selection(
                Models, selected_provider, default_Model_index
            )
            
            if selected_Model_display:
                selected_Model = None
                for Model in Models:
                    display_name = Model.get('display_name', 'Unknown Model')
                    for preFix in [f"[{selected_provider}]", f"[{selected_provider.lower()}]", 
                                 f"{selected_provider}", f"{selected_provider.lower()}"]:
                        if preFix in display_name:
                            display_name = display_name.replace(f"{preFix} ", "").replace(preFix, "")
                    
                    if display_name == selected_Model_display:
                        selected_Model = Model
                        break
                
                if self.render_initialize_Button():
                    return selected_Model
        
        return None
    
    def show_Loading_screen(self, Model_info: Dict[str, Any]):
        """로딩 화면 표시
        
        Args:
            Model_info: Model 정보
        """
        provider_info = self.get_provider_info(Model_info.get('provider', 'Unknown'))
        
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            st.markdown(f"""
            <div style="text-align: center; padding: 60px 0;">
                <h2>Setting up {Model_info.get('display_name', 'Model')}</h2>
                <p style="opacity: 0.7;">Initializing AI Agents for red team operations...</p>
            </div>
            """, unsafe_allow_html=True)
            
            progress_bar = st.progress(0)
            for i in range(100):
                time.sleep(0.01)
                progress_bar.progress(i + 1)
        
        return st.empty()
    
    def render_initialization_ui(
        self, 
        Model_info: Dict[str, Any],
        Status: str = "initializing",
        Error_Message: str = None
    ):
        """초기화 UI 렌더링
        
        Args:
            Model_info: Model 정보
            Status: 초기화 Status ("initializing", "success", "Error")
            Error_Message: 에러 Message (에러 Status인 경우)
            
        Returns:
            str: 사용자 액션 ("retry", "back", None)
        """
        Model_name = Model_info.get('display_name', 'Model')
        
        if Status == "initializing":
            with st.spinner(f"Initializing {Model_name}..."):
                time.sleep(0.1)
        
        elif Status == "success":
            st.success(f"✅ {Model_name} initialized successfully!")
            time.sleep(1.0)
            return "success"
        
        elif Status == "Error":
            st.Error(f"❌ Initialization failed: {Error_Message or 'Unknown Error'}")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.Button("🔄 Retry", use_container_width=True):
                    return "retry"
            with col2:
                if st.Button("⬅️ Back", use_container_width=True):
                    return "back"
        
        return None
    
    def display_provider_Status(self, Status_info: Dict[str, Any]):
        """프로바이더 Status 정보 표시
        
        Args:
            Status_info: Status 정보
        """
        if Status_info.get("type") == "success" and "ollama_Message" in Status_info:
            st.success(Status_info["ollama_Message"])
