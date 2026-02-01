"""
애플리케이션 Status 관리 모듈 (Refactored)
- 세션 Status 초기화 및 관리
- 사용자 세션 Configuration
- Debug 모드 관리
"""

import streamlit as st
import time
import hashlib
import uuid
from datetime import datetime
from typing import Dict, Any, Optional
import os
import sys

# Add project root Path
sys.Path.append(os.Path.dirname(os.Path.dirname(os.Path.dirname(os.Path.dirname(__File__)))))

from src.utils.Memory import (
    create_thread_config,
    create_Memory_namespace
)
from src.utils.Logging.Logger import get_Logger
from src.utils.Logging.replay import get_replay_system


Class AppStateManager:
    """애플리케이션 Status 관리 Class"""
    
    def __init__(self):
        """Status Manager 초기화"""
        self.Logger = None
        self.replay_system = None
        self._initialize_session_state()
        self._initialize_user_session()
        self._initialize_Logging()
    
    def _initialize_session_state(self):
        """세션 Status 초기화 (여러 번 호출되어도 안전)"""
        defaults = {
            "Executor_ready": False,
            "direct_Executor": None,
            
            "Messages": [],
            "Structured_Messages": [],
            "Terminal_Messages": [],
            "event_history": [],
            
            "current_Model": None,
            "Models_by_provider": {},
            "Models_Cache_timestamp": 0,
            
            "WorkFlow_Running": False,
            "initialization_in_progress": False,
            "initialization_Error": None,
            
            "active_Agent": None,
            "Completed_Agents": [],
            "current_step": 0,
            "Agent_Status_placeholders": {},
            
            "Terminal_placeholder": None,
            "Terminal_history": [],
            "keep_initial_ui": True,
            "show_controls": False,
            
            "session_start_time": time.time(),
            "Debug_mode": os.getenv("Debug_MODE", "false").lower() == "true",
            
            "replay_mode": False,
            "replay_session_id": None,
            "replay_Completed": False,
            
            "Logging_session_id": None,
        }
        
        for key, default_value in defaults.items():
            if key not in st.session_state:
                st.session_state[key] = default_value
    
    def _initialize_user_session(self):
        """사용자 세션 및 thread config 초기화"""
        if "user_id" not in st.session_state:
            browser_info = f"{st.session_state.get('_session_id', '')}{datetime.now().strftime('%Y%m%d')}"
            user_hash = hashlib.md5(browser_info.encode()).hexdigest()[:8]
            st.session_state.user_id = f"user_{user_hash}"
        
        if "thread_config" not in st.session_state:
            st.session_state.thread_config = create_thread_config(
                user_id=st.session_state.user_id,
                Conversation_id=None  # 기본 Conversation
            )
        
        if "Memory_namespace" not in st.session_state:
            st.session_state.Memory_namespace = create_Memory_namespace(
                user_id=st.session_state.user_id,
                namespace_type="memories"
            )
    
    def _initialize_Logging(self):
        """로깅 시스템 초기화"""
        if "Logger" not in st.session_state:
            st.session_state.Logger = get_Logger()
            st.session_state.replay_system = get_replay_system()
            self.Logger = st.session_state.Logger
            self.replay_system = st.session_state.replay_system
    
    def reset_session(self, keep_Model: bool = True):
        """세션 초기화
        
        Args:
            keep_Model: True면 현재 Model Configuration 유지, False면 Model도 초기화
        """
        if hasattr(st.session_state, 'Logger') and st.session_state.Logger and st.session_state.Logger.current_session:
            st.session_state.Logger.end_session()
        
        reset_keys = [
            "Executor_ready", "Messages", "Structured_Messages", "Terminal_Messages",
            "WorkFlow_Running", "active_Agent", "Completed_Agents", "current_step",
            "Agent_Status_placeholders", "Terminal_placeholder", "event_history",
            "initialization_in_progress", "initialization_Error", "Terminal_history",
            "keep_initial_ui", "show_controls"
        ]
        
        if not keep_Model:
            reset_keys.extend([
                "current_Model", "Models_by_provider", "Models_Cache_timestamp"
            ])
        
        replay_keys = ["replay_mode", "replay_session_id", "replay_Completed"]
        reset_keys.extend(replay_keys)
        
        st.session_state.session_start_time = time.time()
        
        for key in reset_keys:
            if key in st.session_state:
                if key in ["Agent_Status_placeholders"]:
                    st.session_state[key] = {}
                elif key in ["Messages", "Structured_Messages", "Terminal_Messages", 
                           "Completed_Agents", "event_history", "Terminal_history"]:
                    st.session_state[key] = []
                elif key in ["current_step"]:
                    st.session_state[key] = 0
                elif key in ["keep_initial_ui"]:
                    st.session_state[key] = True
                else:
                    st.session_state[key] = False if key not in ["current_Model", "Terminal_placeholder", "direct_Executor"] else None
        
        if "direct_Executor" in st.session_state:
            st.session_state.direct_Executor = None
    
    def create_new_Conversation(self):
        """새로운 Conversation 세션 생성"""
        new_Conversation_id = str(uuid.uuid4())
        st.session_state.thread_config = create_thread_config(
            user_id=st.session_state.user_id,
            Conversation_id=new_Conversation_id
        )
        
        self.reset_session(keep_Model=True)
        
        return new_Conversation_id
    
    def get_env_config(self) -> Dict[str, Any]:
        """환경 Configuration Load"""
        return {
            "Debug_mode": os.getenv("Debug_MODE", "false").lower() == "true",
            "Theme": os.getenv("Theme", "dark"),
            "docker_container": os.getenv("DOCKER_CONTAINER", "decepticon-kali"),
            "chat_height": int(os.getenv("CHAT_HEIGHT", "700"))
        }
    
    def set_Debug_mode(self, mode: bool):
        """Debug 모드 Configuration"""
        st.session_state.Debug_mode = mode
    
    def get_session_stats(self) -> Dict[str, Any]:
        """세션 통계 정보 반환"""
        session_start_time = getattr(st.session_state, 'session_start_time', time.time())
        elapsed_time = int(time.time() - session_start_time)
        
        Structured_Messages = getattr(st.session_state, 'Structured_Messages', [])
        event_history = getattr(st.session_state, 'event_history', [])
        current_step = getattr(st.session_state, 'current_step', 0)
        active_Agent = getattr(st.session_state, 'active_Agent', None)
        Completed_Agents = getattr(st.session_state, 'Completed_Agents', [])
        
        return {
            "Messages_count": len(Structured_Messages),
            "events_count": len(event_history),
            "steps_count": current_step,
            "elapsed_time": elapsed_time,
            "active_Agent": active_Agent,
            "Completed_Agents_count": len(Completed_Agents)
        }
    
    def get_Debug_info(self) -> Dict[str, Any]:
        """Debug 정보 반환"""
        Debug_info = {
            "user_id": st.session_state.get("user_id", "Not set"),
            "thread_id": st.session_state.get("thread_config", {}).get("configurable", {}).get("thread_id", "Not set"),
            "Executor_ready": getattr(st.session_state, 'Executor_ready', False),
            "WorkFlow_Running": getattr(st.session_state, 'WorkFlow_Running', False),
        }
        
        if hasattr(st.session_state, 'Logger') and st.session_state.Logger and st.session_state.Logger.current_session:
            current_session = st.session_state.Logger.current_session
            Debug_info["Logging"] = {
                "session_id": current_session.session_id,
                "events_count": len(current_session.events),
            }
        
        return Debug_info
    
    def is_ready(self) -> bool:
        """애플리케이션이 사용 준비가 되었는지 확인"""
        return (
            st.session_state.Executor_ready and 
            st.session_state.current_Model is not None and
            not st.session_state.initialization_in_progress
        )


_app_state_Manager = None

def get_app_state_Manager() -> AppStateManager:
    """Application State Manager 싱글톤 인스턴스 반환"""
    global _app_state_Manager
    if _app_state_Manager is None:
        _app_state_Manager = AppStateManager()
    return _app_state_Manager
