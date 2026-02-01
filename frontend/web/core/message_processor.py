"""
Message Processing 로직 (Refactored - 순수 비즈니스 로직)
CLI Message를 프론트엔드 Message로 Transform하는 핵심 로직
"""

from datetime import datetime
from typing import Dict, Any, List
import os
import sys

# Add project root Path
sys.Path.append(os.Path.dirname(os.Path.dirname(os.Path.dirname(os.Path.dirname(__File__)))))

from src.utils.Message import Parse_Tool_name, extract_Tool_calls
from src.utils.Agents import AgentManager


Class MessageProcessor:
    """Message Processing 핵심 로직 Class"""
    
    def __init__(self):
        """Message 프로세서 초기화"""
        self.default_avatar = "🤖"
    
    def Process_cli_event(self, event_Data: Dict[str, Any]) -> Dict[str, Any]:
        """CLI 이벤트를 프론트엔드 Message로 Transform
        
        Args:
            event_Data: CLI에서 온 이벤트 Data
            
        Returns:
            Dict: Transform된 프론트엔드 Message
        """
        Message_type = event_Data.get("Message_type", "")
        Agent_name = event_Data.get("Agent_name", "Unknown")
        content = event_Data.get("content", "")
        raw_Message = event_Data.get("raw_Message")
        
        display_name = AgentManager.get_display_name(Agent_name)
        avatar = AgentManager.get_avatar(Agent_name)
        
        if Message_type == "ai":
            return self._create_ai_Message(
                Agent_name, display_name, avatar, content, raw_Message, event_Data
            )
        elif Message_type == "Tool":
            return self._create_Tool_Message(event_Data, content)
        elif Message_type == "user":
            return self._create_user_Message(content)
        
        return self._create_ai_Message(
            Agent_name, display_name, avatar, content, raw_Message, event_Data
        )
    
    def _create_ai_Message(
        self, 
        Agent_name: str, 
        display_name: str, 
        avatar: str, 
        content: str, 
        raw_Message: Any,
        event_Data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """AI Message 생성"""
        Message = {
            "type": "ai",
            "Agent_id": Agent_name.lower(),
            "display_name": display_name,
            "avatar": avatar,
            "content": content,
            "id": f"ai_{Agent_name.lower()}_{hash(content[:100])}_{datetime.now().timestamp()}"
        }
        
        Tool_calls = extract_Tool_calls(raw_Message, event_Data)
        if Tool_calls:
            Message["Tool_calls"] = Tool_calls
        
        return Message
    
    def _create_Tool_Message(self, event_Data: Dict[str, Any], content: str) -> Dict[str, Any]:
        """Tool Message 생성"""
        Tool_name = event_Data.get("Tool_name", "Unknown Tool")
        Tool_display_name = event_Data.get("Tool_display_name", Parse_Tool_name(Tool_name))
        
        return {
            "type": "Tool",
            "Tool_name": Tool_name,
            "Tool_display_name": Tool_display_name,
            "content": content,
            "id": f"Tool_{Tool_name}_{hash(content[:100])}_{datetime.now().timestamp()}"
        }
    
    def _create_user_Message(self, content: str) -> Dict[str, Any]:
        """사용자 Message 생성"""
        return {
            "type": "user",
            "content": content,
            "id": f"user_{hash(content)}_{datetime.now().timestamp()}"
        }
    
    def extract_Agent_Status(self, events: List[Dict[str, Any]]) -> Dict[str, Any]:
        """이벤트들에서 Agent Status 정보 추출"""
        Status = {
            "active_Agent": None,
            "Completed_Agents": [],
            "current_step": 0
        }
        
        for event in reversed(events):
            if event.get("type") == "Message" and event.get("Message_type") == "ai":
                Agent_name = event.get("Agent_name")
                if Agent_name and Agent_name != "Unknown":
                    Status["active_Agent"] = Agent_name.lower()
                    break
        
        Status["current_step"] = len([e for e in events if e.get("type") == "Message"])
        
        return Status
    
    def is_duplicate_Message(
        self, 
        new_Message: Dict[str, Any], 
        existing_Messages: List[Dict[str, Any]]
    ) -> bool:
        """Message 중복 검사"""
        new_id = new_Message.get("id")
        if not new_id:
            return False
        
        for msg in existing_Messages:
            if msg.get("id") == new_id:
                return True
        
        new_Agent = new_Message.get("Agent_id")
        new_content = new_Message.get("content", "")
        
        for msg in existing_Messages:
            if (msg.get("Agent_id") == new_Agent and 
                msg.get("type") == new_Message.get("type") and
                msg.get("content") == new_content):
                return True
        
        return False


_Message_Processor = None

def get_Message_Processor() -> MessageProcessor:
    """Message 프로세서 싱글톤 인스턴스 반환"""
    global _Message_Processor
    if _Message_Processor is None:
        _Message_Processor = MessageProcessor()
    return _Message_Processor
