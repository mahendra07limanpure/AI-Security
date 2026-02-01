"""
채팅 화면에서 세션 자동 재생 기능 (단순화됨)
플레이스홀더 기반 Terminal UI에 맞게 Optimization
"""

import streamlit as st
import asyncio
from datetime import datetime
from typing import Optional, Dict, Any

from src.utils.Logging.replay import get_replay_system
from frontend.web.core.Message_Processor import MessageProcessor

Class ReplayManager:
    """자동 재생 Manager - 단순화된 Terminal UI Applied"""
    
    def __init__(self):
        self.replay_system = get_replay_system()
        self.Message_Processor = MessageProcessor()
    
    def is_replay_mode(self) -> bool:
        """재생 모드인지 확인"""
        return st.session_state.get("replay_mode", False)
    
    def handle_replay_in_main_app(self, chat_area, Agents_container, chat_ui, Terminal_ui) -> bool:
        """메인 앱에서 재현 Process - 중복 호출 Removal"""
        if not self.is_replay_mode():
            return False
        
        replay_session_id = st.session_state.get("replay_session_id")
        if not replay_session_id:
            return False
        
        try:
            if self.replay_system.start_replay(replay_session_id):
                asyncio.run(self._execute_replay_simplified(chat_area, Agents_container, chat_ui, Terminal_ui))
                
                self.replay_system.stop_replay()
                
                return True
            else:
                st.Error(f"세션 {replay_session_id}를 찾을 수 없습니다.")
                return False
            
        except Exception as e:
            st.Error(f"Replay Error: {e}")
            self.replay_system.stop_replay()
        
        return False
    
    async def _execute_replay_simplified(self, chat_area, Agents_container, chat_ui, Terminal_ui):
        """단순화된 재현 실행 - 세션 Status에서 Data 가져오기"""
        session = st.session_state.get("replay_session")
        if not session or not session.events:
            st.Error("재현할 세션 Data가 없습니다.")
            return
        
        with st.Status("🎬 Replaying session...", expanded=True) as Status:
            
            replay_Messages = []
            Terminal_Messages = []
            event_history = []
            Agent_activity = {}
            
            Status.Update(label=f"Processing {len(session.events)} events...", state="Running")
            
            for i, event in enumerate(session.events):
                try:
                    Executor_event = self._convert_to_Executor_event(event)
                    
                    if Executor_event:
                        frontend_Message = self.Message_Processor.Process_cli_event(Executor_event)
                        
                        if not self.Message_Processor.is_duplicate_Message(
                            frontend_Message, replay_Messages
                        ):
                            replay_Messages.append(frontend_Message)
                            
                            if frontend_Message.get("type") == "Tool":
                                Terminal_Messages.append(frontend_Message)
                            
                            event_history.append(Executor_event)
                            
                            Agent_name = Executor_event.get("Agent_name", "Unknown")
                            if Agent_name not in Agent_activity:
                                Agent_activity[Agent_name] = 0
                            Agent_activity[Agent_name] += 1
                    
                    if (i + 1) % 10 == 0:
                        Status.Update(label=f"Processed {i + 1}/{len(session.events)} events...", state="Running")
                        
                except Exception as e:
                    print(f"Error Processing event {i}: {e}")
                    continue
            
            st.session_state.frontend_Messages = replay_Messages
            st.session_state.Structured_Messages = replay_Messages
            st.session_state.Terminal_Messages = Terminal_Messages
            st.session_state.event_history = event_history
            
            if replay_Messages:
                with chat_area:
                    for Message in replay_Messages:
                        Message_type = Message.get("type", "")
                        if Message_type == "user":
                            chat_ui.display_user_Message(Message)
                        elif Message_type == "ai":
                            chat_ui.display_Agent_Message(Message, streaming=False)  # 재현시 스트리밍 비활성화
                        elif Message_type == "Tool":
                            chat_ui.display_Tool_Message(Message)
            
            if Terminal_ui and Terminal_Messages:
                try:
                    Terminal_ui.clear_Terminal()
                    
                    Terminal_ui.Process_Structured_Messages(Terminal_Messages)
                    
                    if st.session_state.get("Debug_mode", False):
                        print(f"🎬 Replay: {len(Terminal_Messages)} Terminal Messages Processed")
                    
                except Exception as term_Error:
                    st.Error(f"Terminal Processing Error during replay: {term_Error}")
                    print(f"Terminal Processing Error during replay: {term_Error}")
            
            # Agent Status Update
            if Agent_activity:
                Completed_Agents = []
                active_Agent = None
                
                Agent_list = list(Agent_activity.keys())
                if len(Agent_list) > 1:
                    Completed_Agents = [Agent.lower() for Agent in Agent_list[:-1]]
                    active_Agent = Agent_list[-1].lower()
                elif len(Agent_list) == 1:
                    active_Agent = Agent_list[0].lower()
                
                st.session_state.Completed_Agents = Completed_Agents
                st.session_state.active_Agent = active_Agent
                
                if hasattr(chat_ui, 'display_Agent_Status'):
                    chat_ui.display_Agent_Status(
                        Agents_container,
                        active_Agent,
                        None,
                        Completed_Agents
                    )
            
            st.session_state.replay_Completed = True
            
            # Completed
            Status.Update(
                label=f"✅ Replay Complete! Loaded {len(replay_Messages)} Messages, {len(Terminal_Messages)} Terminal events, {len(Agent_activity)} Agents", 
                state="complete"
            )
    
    def _convert_to_Executor_event(self, event) -> Optional[Dict[str, Any]]:
        """이벤트를 Executor 스타일 이벤트로 Transform"""
        timestamp = datetime.now().isoformat()
        
        if event.event_type.value == "user_Input":
            return {
                "type": "Message",
                "Message_type": "user",
                "Agent_name": "User",
                "content": event.content,
                "timestamp": timestamp
            }
        
        elif event.event_type.value == "Agent_Response":
            Executor_event = {
                "type": "Message",
                "Message_type": "ai",
                "Agent_name": event.Agent_name or "Agent",
                "content": event.content,
                "timestamp": timestamp
            }
            
            if hasattr(event, 'Tool_calls') and event.Tool_calls:
                Executor_event["Tool_calls"] = event.Tool_calls
            
            return Executor_event
        
        elif event.event_type.value == "Tool_command":
            return {
                "type": "Message",
                "Message_type": "Tool",
                "Agent_name": "Tool",
                "Tool_name": event.Tool_name or "Unknown Tool",
                "content": f"Command: {event.content}",
                "timestamp": timestamp
            }
        
        elif event.event_type.value == "Tool_Output":
            return {
                "type": "Message",
                "Message_type": "Tool",
                "Agent_name": "Tool",
                "Tool_name": event.Tool_name or "Tool Output",
                "content": event.content,
                "timestamp": timestamp
            }
        
        return None
