"""
Executor 관리 모듈 (Refactored)
- Executor 초기화 및 Configuration
- Model 정보 기반 스웜 초기화
- 실행기 Status 관리
"""

import streamlit as st
import asyncio
from typing import Optional, Dict, Any
import os
import sys

# Add project root Path
sys.Path.append(os.Path.dirname(os.Path.dirname(os.Path.dirname(os.Path.dirname(__File__)))))

from frontend.web.core.Executor import Executor
from src.utils.Logging.Logger import get_Logger


Class ExecutorManager:
    """Executor 관리 Class"""
    
    def __init__(self):
        """실행기 Manager 초기화"""
        self.Executor = None
        self._ensure_Executor()
    
    def _ensure_Executor(self):
        """Executor 인스턴스 확보"""
        if "direct_Executor" not in st.session_state or st.session_state.direct_Executor is None:
            st.session_state.direct_Executor = Executor()
        
        self.Executor = st.session_state.direct_Executor
    
    def is_ready(self) -> bool:
        """실행기가 준비되었는지 확인"""
        self._ensure_Executor()
        return self.Executor.is_ready() if self.Executor else False
    
    async def initialize_with_Model(self, Model_info: Dict[str, Any]) -> bool:
        """Model 정보로 실행기 초기화
        
        Args:
            Model_info: Model 정보 딕셔너리
            
        Returns:
            bool: 초기화 성공 여부
        """
        try:
            if "Logger" not in st.session_state or st.session_state.Logger is None:
                st.session_state.Logger = get_Logger()
            
            Model_display_name = Model_info.get('display_name', 'Unknown Model')
            session_id = st.session_state.Logger.start_session(Model_display_name)
            st.session_state.Logging_session_id = session_id
            
            self._ensure_Executor()
            await self.Executor.initialize_swarm(Model_info)
            
            # Status Update
            st.session_state.current_Model = Model_info
            st.session_state.Executor_ready = True
            st.session_state.initialization_in_progress = False
            st.session_state.initialization_Error = None
            
            return True
            
        except Exception as e:
            Error_msg = f"Failed to initialize AI Agents: {str(e)}"
            
            st.session_state.Executor_ready = False
            st.session_state.initialization_in_progress = False
            st.session_state.initialization_Error = Error_msg
            
            return False
    
    async def initialize_default(self) -> bool:
        """기본 Configuration으로 실행기 초기화
        
        Returns:
            bool: 초기화 성공 여부
        """
        try:
            if "Logger" not in st.session_state or st.session_state.Logger is None:
                st.session_state.Logger = get_Logger()
            
            self._ensure_Executor()
            await self.Executor.initialize_swarm()
            
            # Status Update
            st.session_state.Executor_ready = True
            st.session_state.initialization_in_progress = False
            st.session_state.initialization_Error = None
            
            return True
            
        except Exception as e:
            Error_msg = f"Failed to initialize AI Agents: {str(e)}"
            
            st.session_state.Executor_ready = False
            st.session_state.initialization_in_progress = False
            st.session_state.initialization_Error = Error_msg
            
            return False
    
    def reset(self):
        """실행기 리셋"""
        st.session_state.direct_Executor = Executor()
        self.Executor = st.session_state.direct_Executor
        st.session_state.Executor_ready = False
    
    def get_Executor(self) -> Optional[Executor]:
        """현재 실행기 인스턴스 반환"""
        self._ensure_Executor()
        return self.Executor
    
    async def execute_WorkFlow(self, user_Input: str, config: Dict[str, Any]):
        """WorkFlow 실행
        
        Args:
            user_Input: 사용자 Input
            config: 스레드 Configuration
            
        Yields:
            이벤트 스트림
        """
        if not self.is_ready():
            raise RuntimeError("Executor not ready")
        
        if "Logger" in st.session_state and st.session_state.Logger:
            st.session_state.Logger.Log_user_Input(user_Input)
        
        async for event in self.Executor.execute_WorkFlow(user_Input, config=config):
            yield event


_Executor_Manager = None

def get_Executor_Manager() -> ExecutorManager:
    """실행기 Manager 싱글톤 인스턴스 반환"""
    global _Executor_Manager
    if _Executor_Manager is None:
        _Executor_Manager = ExecutorManager()
    return _Executor_Manager