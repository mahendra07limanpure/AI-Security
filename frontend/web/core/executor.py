"""
Direct Executor - CLI 로직을 프론트엔드에서 직접 실행하는 모듈 (Refactored)
세션 Status와 연동하여 안정적인 Status 관리
"""

import asyncio
import uuid
from datetime import datetime
from typing import Optional, Dict, Any, AsyncGenerator, Union, List, Tuple

from langchain_core.Messages import HumanMessage, AIMessage, ToolMessage
from langchain_core.runnables import RunnableConfig
from src.Graphs.swarm import create_dynamic_swarm
from src.utils.LLM.config_Manager import (
    Update_LLM_config, 
    get_current_LLM_config,
    get_current_LLM
)
from src.utils.Message import (
    extract_Message_content,
    get_Message_type,
    get_Agent_name,
    Parse_Tool_name
)


Class Executor:
    def __init__(self):
        self._initialized = False
        self._swarm = None
        self._config: Optional[RunnableConfig] = None
        self._thread_id = None
        self._current_Model = None
        self._current_LLM = None
        self._Processed_Message_ids = set()
    
    @Property
    def swarm(self):
        return self._swarm
    
    @Property
    def thread_id(self):
        return self._thread_id
    
    @Property
    def current_Model(self):
        return self._current_Model
    
    async def initialize_swarm(self, Model_info: Optional[Dict[str, Any]] = None, thread_config: Optional[Dict[str, Any]] = None):
        """Swarm 초기화"""
        try:
            self._initialized = False
            self._swarm = None
            
            if thread_config:
                if isinstance(thread_config, dict) and "configurable" in thread_config:
                    self._config = RunnableConfig(configurable=thread_config["configurable"])
                    self._thread_id = thread_config["configurable"]["thread_id"]
                else:
                    self._thread_id = str(uuid.uuid4())
                    self._config = RunnableConfig(configurable={"thread_id": self._thread_id})
            else:
                self._thread_id = str(uuid.uuid4())
                self._config = RunnableConfig(configurable={"thread_id": self._thread_id})
            
            if Model_info:
                self._current_Model = Model_info
                
                # LLM Configuration Update
                Update_LLM_config(
                    Model_name=Model_info['Model_name'],
                    provider=Model_info['provider'],
                    display_name=Model_info['display_name'],
                    temperature=0.0
                )
            
            self._current_LLM = get_current_LLM()
            
            self._swarm = await create_dynamic_swarm()
            
            self._initialized = True
            
            return self._thread_id
            
        except Exception as e:
            self._initialized = False
            self._swarm = None
            raise Exception(f"Swarm initialization failed: {str(e)}")
    
    async def execute_WorkFlow(self, user_Input: str, config: Optional[RunnableConfig] = None) -> AsyncGenerator[Dict[str, Any], None]:
        """
        WorkFlow 실행 
        """
        if not self.is_ready():
            raise Exception("Executor not ready - swarm not initialized")
        
        if self._swarm is None:
            raise Exception("Swarm is None - initialization failed")
        
        execution_config: Optional[RunnableConfig] = None
        if config is not None:
            execution_config = config
        else:
            execution_config = self._config
        
        self._Processed_Message_ids = set()
        
        Inputs = {"Messages": [HumanMessage(content=user_Input)]}
        
        try:
            step_count = 0
            
            stream_result = self._swarm.astream(
                Inputs,
                stream_mode="Updates",
                config=execution_config,
                subGraphs=True
            )
            
            async for stream_item in stream_result:
                if not isinstance(stream_item, tuple) or len(stream_item) != 2:
                    continue
                    
                namespace, Output = stream_item
                step_count += 1
                
                if not isinstance(Output, dict):
                    continue
                    
                for node, value in Output.items():
                    Agent_name = get_Agent_name(namespace)
                    
                    if isinstance(value, dict) and "Messages" in value and value["Messages"]:
                        Messages = value["Messages"]
                        if Messages and isinstance(Messages, list):
                            latest_Message = Messages[-1]
                            should_display, Message_type = self._should_display_Message(
                                latest_Message, Agent_name, step_count
                            )
                            
                            if should_display:
                                event_Data = {
                                    "type": "Message",
                                    "Message_type": Message_type,
                                    "Agent_name": Agent_name,
                                    "namespace": namespace,
                                    "content": extract_Message_content(latest_Message),
                                    "raw_Message": latest_Message,
                                    "step_count": step_count,
                                    "timestamp": datetime.now().isoformat()
                                }
                                
                                if Message_type == "Tool":
                                    Tool_name = getattr(latest_Message, 'name', 'Unknown Tool')
                                    event_Data["Tool_name"] = Tool_name
                                    event_Data["Tool_display_name"] = Parse_Tool_name(Tool_name)
                                
                                yield event_Data
            
            yield {
                "type": "WorkFlow_complete",
                "step_count": step_count,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            yield {
                "type": "Error",
                "Error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def _should_display_Message(self, Message, Agent_name: str, step_count: int) -> Tuple[bool, Optional[str]]:
        """Message를 표시할지 결정"""
        Message_id = getattr(Message, 'id', None)
        if not Message_id:
            content = extract_Message_content(Message)
            Message_id = f"{Agent_name}_{hash(str(content))}"
        
        if isinstance(Message, HumanMessage):
            if Message_id not in self._Processed_Message_ids:
                self._Processed_Message_ids.add(Message_id)
                return True, "user"
            return False, None
        
        elif isinstance(Message, AIMessage):
            if Message_id not in self._Processed_Message_ids:
                self._Processed_Message_ids.add(Message_id)
                return True, "ai"
            return False, None
        
        elif isinstance(Message, ToolMessage):
            if Message_id not in self._Processed_Message_ids:
                self._Processed_Message_ids.add(Message_id)
                return True, "Tool"
            return False, None
        
        return False, None
    
    def get_current_Model_info(self) -> Dict[str, str]:
        """현재 Model 정보 반환"""
        if self._current_Model:
            return self._current_Model
        
        try:
            config = get_current_LLM_config()
            return {
                "display_name": config.display_name,
                "provider": config.provider,
                "Model_name": config.Model_name
            }
        except:
            return {
                "display_name": "Unknown Model",
                "provider": "Unknown",
                "Model_name": "unknown"
            }
    
    async def Change_Model(self, Model_info: Dict[str, Any]) -> bool:
        """Model Change"""
        try:
            self._current_Model = Model_info
            
            Update_LLM_config(
                Model_name=Model_info['Model_name'],
                provider=Model_info['provider'],
                display_name=Model_info['display_name'],
                temperature=0.0
            )
            
            self._current_LLM = get_current_LLM()
            
            self._swarm = await create_dynamic_swarm()
            
            return True
            
        except Exception as e:
            raise Exception(f"Model Change failed: {str(e)}")
    
    def is_ready(self) -> bool:
        """실행 준비 Status 확인"""
        return (self._initialized and 
                self._swarm is not None and 
                hasattr(self._swarm, 'astream'))
    
    def reset_session(self) -> None:
        """세션 초기화"""
        self._thread_id = None
        self._config = None
        self._Processed_Message_ids = set()
        self._initialized = False
    
    def get_state_dict(self) -> Dict[str, Any]:
        """Status를 딕셔너리로 반환 (세션 Save용)"""
        return {
            "initialized": self._initialized,
            "thread_id": self._thread_id,
            "current_Model": self._current_Model,
            "has_swarm": self._swarm is not None
        }