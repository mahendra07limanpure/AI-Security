"""
WorkFlow 실행 Process 모듈 (Refactored - 순수 비즈니스 로직)
- 사용자 Input Process
- WorkFlow 이벤트 스트림 관리
- Message Processing 로직
- UI는 콜백으로 분리됨
"""

import streamlit as st
import asyncio
from typing import Dict, Any, List, Optional, Callable
import os
import sys

# Add project root Path
sys.Path.append(os.Path.dirname(os.Path.dirname(os.Path.dirname(os.Path.dirname(__File__)))))

from frontend.web.core.Message_Processor import MessageProcessor
from frontend.web.core.Executor_Manager import get_Executor_Manager


Class WorkFlowHandler:
    """WorkFlow 실행 핸들러 - 순수 비즈니스 로직"""
    
    def __init__(self):
        """WorkFlow 핸들러 초기화"""
        self.Message_Processor = MessageProcessor()
        self.Executor_Manager = get_Executor_Manager()
    
    def validate_execution_state(self) -> Dict[str, Any]:
        """실행 가능한 Status인지 Validation
        
        Returns:
            Dict: {"can_execute": bool, "Error_Message": str}
        """
        if not self.Executor_Manager.is_ready():
            return {
                "can_execute": False,
                "Error_Message": "AI Agents not ready. Please initialize first."
            }
        
        if st.session_state.WorkFlow_Running:
            return {
                "can_execute": False,
                "Error_Message": "Another WorkFlow is already Running. Please wait."
            }
        
        return {"can_execute": True, "Error_Message": ""}
    
    def prepare_user_Input(self, user_Input: str) -> Dict[str, Any]:
        """사용자 Input을 WorkFlow용으로 준비
        
        Args:
            user_Input: 사용자 Input 텍스트
            
        Returns:
            Dict: Process된 사용자 Message
        """
        user_Message = self.Message_Processor._create_user_Message(user_Input)
        st.session_state.Structured_Messages.append(user_Message)
        return user_Message
    
    async def execute_WorkFlow_Logic(
        self, 
        user_Input: str,
        ui_callbacks: Dict[str, Callable] = None,
        Terminal_ui = None
    ) -> Dict[str, Any]:
        """WorkFlow 실행 핵심 로직
        
        Args:
            user_Input: 사용자 Input 텍스트
            ui_callbacks: UI 콜백 Function들
            
        Returns:
            Dict: 실행 결과
        """
        if ui_callbacks is None:
            ui_callbacks = {}
        
        st.session_state.WorkFlow_Running = True
        
        execution_result = {
            "success": False,
            "event_count": 0,
            "Agent_activity": {},
            "Error_Message": "",
            "Terminal_ui": Terminal_ui  # Terminal UI 인스턴스 Save
        }
        
        try:
            event_count = 0
            Agent_activity = {}
            
            async for event in self.Executor_Manager.execute_WorkFlow(
                user_Input,
                config=st.session_state.thread_config
            ):
                event_count += 1
                st.session_state.event_history.append(event)
                
                try:
                    success = await self._Process_event_Logic(
                        event, 
                        Agent_activity,
                        ui_callbacks,
                        Terminal_ui
                    )
                    
                    if not success:
                        break
                    
                    self._Update_Agent_Status_Logic()
                    
                except Exception as e:
                    if st.session_state.Debug_mode:
                        execution_result["Error_Message"] = f"Event Processing Error: {str(e)}"
            
            execution_result.Update({
                "success": True,
                "event_count": event_count,
                "Agent_activity": Agent_activity
            })
        
        except Exception as e:
            execution_result["Error_Message"] = f"WorkFlow execution Error: {str(e)}"
        
        finally:
            st.session_state.WorkFlow_Running = False
            if "Logger" in st.session_state and st.session_state.Logger:
                st.session_state.Logger.Save_session()
        
        return execution_result
    
    async def _Process_event_Logic(
        self,
        event: Dict[str, Any],
        Agent_activity: Dict[str, int],
        ui_callbacks: Dict[str, Callable],
        Terminal_ui = None
    ) -> bool:
        """이벤트 Process 순수 로직
        
        Args:
            event: Process할 이벤트
            Agent_activity: Agent 활동 Trace
            ui_callbacks: UI 콜백 Function들
            
        Returns:
            bool: Process 성공 여부
        """
        event_type = event.get("type", "")
        
        if event_type == "Message":
            return await self._Process_Message_event_Logic(
                event, Agent_activity, ui_callbacks, Terminal_ui
            )
        elif event_type == "WorkFlow_complete":
            if "on_WorkFlow_complete" in ui_callbacks:
                ui_callbacks["on_WorkFlow_complete"]()
            return True
        elif event_type == "Error":
            Error_msg = event.get("Error", "Unknown Error")
            if "on_Error" in ui_callbacks:
                ui_callbacks["on_Error"](Error_msg)
            return False
        
        return True
    
    async def _Process_Message_event_Logic(
        self,
        event: Dict[str, Any],
        Agent_activity: Dict[str, int],
        ui_callbacks: Dict[str, Callable],
        Terminal_ui = None
    ) -> bool:
        """Message 이벤트 Process 순수 로직"""
        # Message Transform
        frontend_Message = self.Message_Processor.Process_cli_event(event)
        
        if self.Message_Processor.is_duplicate_Message(
            frontend_Message, st.session_state.Structured_Messages
        ):
            return True
        
        # Message Save
        st.session_state.Structured_Messages.append(frontend_Message)
        
        self._Log_Message_event(event, frontend_Message)
        
        Agent_name = event.get("Agent_name", "Unknown")
        if Agent_name not in Agent_activity:
            Agent_activity[Agent_name] = 0
        Agent_activity[Agent_name] += 1
        
        if "on_Message_ready" in ui_callbacks:
            ui_callbacks["on_Message_ready"](frontend_Message)
        
        if frontend_Message.get("type") == "Tool" and Terminal_ui:
            try:
                Tool_name = frontend_Message.get("Tool_display_name", "Tool")
                content = frontend_Message.get("content", "")
                
                if Tool_name and content:
                    Terminal_ui.add_command(Tool_name)
                    Terminal_ui.add_Output(content)
                    
                    if st.session_state.get("Debug_mode", False):
                        print(f"Terminal direct Update: {Tool_name} -> {content[:100]}...")
                        
            except Exception as e:
                if st.session_state.get("Debug_mode", False):
                    print(f"Terminal direct Update Error: {e}")
        
        elif frontend_Message.get("type") == "Tool":
            self._Process_Terminal_Message_Logic(frontend_Message, ui_callbacks)
        
        return True
    
    def _Process_Terminal_Message_Logic(
        self, 
        frontend_Message: Dict[str, Any], 
        ui_callbacks: Dict[str, Callable]
    ):
        """Terminal Message Processing 순수 로직 (간소화된 Version)"""
        if "Terminal_Messages" not in st.session_state:
            st.session_state.Terminal_Messages = []
        
        # Terminal Message Save
        st.session_state.Terminal_Messages.append(frontend_Message)
        
        if "on_Terminal_Message" in ui_callbacks:
            Tool_name = frontend_Message.get("Tool_display_name", "Tool")
            content = frontend_Message.get("content", "")
            
            if Tool_name and content:
                ui_callbacks["on_Terminal_Message"](Tool_name, content)
    
    def _Log_Message_event(self, event: Dict[str, Any], frontend_Message: Dict[str, Any]):
        """Message 이벤트 로깅 로직"""
        if "Logger" not in st.session_state or not st.session_state.Logger:
            return
        
        Logger = st.session_state.Logger
        Agent_name = event.get("Agent_name", "Unknown")
        Message_type = event.get("Message_type", "unknown")
        content = event.get("content", "")
        
        if Message_type == "ai":
            Logger.Log_Agent_Response(
                Agent_name=Agent_name,
                content=content,
                Tool_calls=frontend_Message.get("Tool_calls")
            )
        elif Message_type == "Tool":
            Tool_name = event.get("Tool_name", "Unknown Tool")
            if "command" in event:  # Tool 명령
                Logger.Log_Tool_command(
                    Tool_name=Tool_name,
                    command=event.get("command", content)
                )
            else:  # Tool Output
                Logger.Log_Tool_Output(
                    Tool_name=Tool_name,
                    Output=content
                )
    
    def _Update_Agent_Status_Logic(self):
        """Agent Status Update 순수 로직"""
        active_Agent = None
        for event in reversed(st.session_state.event_history):
            if event.get("type") == "Message" and event.get("Message_type") == "ai":
                Agent_name = event.get("Agent_name")
                if Agent_name and Agent_name != "Unknown":
                    active_Agent = Agent_name.lower()
                    break
        
        if active_Agent and active_Agent != st.session_state.active_Agent:
            if st.session_state.active_Agent and st.session_state.active_Agent not in st.session_state.Completed_Agents:
                st.session_state.Completed_Agents.append(st.session_state.active_Agent)
            
            st.session_state.active_Agent = active_Agent
        
        if st.session_state.get("keep_initial_ui", True) and (
            st.session_state.active_Agent or st.session_state.Completed_Agents
        ):
            st.session_state.keep_initial_ui = False
    
    def get_Agent_Status(self) -> Dict[str, Any]:
        """현재 Agent Status 반환"""
        return {
            "active_Agent": st.session_state.active_Agent,
            "Completed_Agents": st.session_state.Completed_Agents,
            "keep_initial_ui": st.session_state.get("keep_initial_ui", True)
        }


_WorkFlow_handler = None

def get_WorkFlow_handler() -> WorkFlowHandler:
    """WorkFlow 핸들러 싱글톤 인스턴스 반환"""
    global _WorkFlow_handler
    if _WorkFlow_handler is None:
        _WorkFlow_handler = WorkFlowHandler()
    return _WorkFlow_handler