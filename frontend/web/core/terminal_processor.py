"""
Terminal Data Process 로직 (Refactored - 순수 비즈니스 로직)
Terminal Message의 Transform, 정리, Process 로직
"""

import re
from datetime import datetime
from typing import Dict, Any, List
import streamlit as st


Class TerminalProcessor:
    """Terminal Data Process 핵심 로직"""
    
    def __init__(self):
        """Terminal 프로세서 초기화"""
        self.Processed_Messages = set()  # Process된 Message Trace
    
    def clean_command(self, command: str) -> str:
        """명령어 정리 로직
        
        Args:
            command: 원본 명령어
            
        Returns:
            str: 정리된 명령어
        """
        if not isinstance(command, str):
            command = str(command)
        
        command = command.strip()
        
        if '\n' in command:
            command = command.split('\n')[0].strip()
        
        preFixes_to_remove = [
            'Running command:',
            'Executing:',
            'Command:',
            'Execute:',
            '$',
            '# '
        ]
        
        for preFix in preFixes_to_remove:
            if command.startswith(preFix):
                command = command[len(preFix):].strip()
        
        return command
    
    def sanitize_Output(self, Output: str) -> str:
        """Output 내용 정리 로직
        
        Args:
            Output: 원본 Output
            
        Returns:
            str: 정리된 Output
        """
        if not isinstance(Output, str):
            Output = str(Output)
        
        Output = Output.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        
        Output = Output.replace("\n", "<br>")
        
        return Output
    
    def extract_command_from_line(self, line: str) -> str:
        """라인에서 실제 명령어 추출
        
        Args:
            line: 명령어가 포함된 라인
            
        Returns:
            str: 추출된 명령어
        """
        line = line.strip()
        
        patterns = [
            r'(?:command|executing|Running):\s*(.+)',
            r'\$\s*(.+)',
            r'#\s*(.+)',
            r'^(.+?)\s*$'  # 마지막으로 전체 라인 사용
        ]
        
        for pattern in patterns:
            match = re.search(pattern, line, re.IGNORECASE)
            if match:
                command = match.group(1).strip()
                if command:
                    return command
        
        return line
    
    def Process_frontend_Messages(self, frontend_Messages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """프론트엔드 Message를 Terminal 히스토리로 Process
        
        Args:
            frontend_Messages: Process할 Message 목록
            
        Returns:
            List[Dict]: Terminal 히스토리 엔트리 목록
        """
        Terminal_entries = []
        
        if not frontend_Messages:
            return Terminal_entries
        
        for Message in frontend_Messages:
            Message_id = Message.get("id")
            
            if Message_id in self.Processed_Messages:
                continue
                
            Message_type = Message.get("type")
            
            # Tool Message Processing
            if Message_type == "Tool":
                Tool_display_name = Message.get("Tool_display_name", "Tool")
                content = Message.get("content", "")
                
                is_Terminal_Tool = self._is_Terminal_Tool(Tool_display_name)
                
                if is_Terminal_Tool:
                    entries = self._Process_Terminal_Tool_Message(Tool_display_name, content)
                    Terminal_entries.extend(entries)
                else:
                    if content and content.strip():
                        Terminal_entries.append({
                            "type": "command",
                            "content": Tool_display_name,
                            "timestamp": datetime.now().strftime("%H:%M:%S")
                        })
                        Terminal_entries.append({
                            "type": "Output",
                            "content": self.sanitize_Output(content),
                            "timestamp": datetime.now().strftime("%H:%M:%S")
                        })
                
                self.Processed_Messages.add(Message_id)
        
        return Terminal_entries
    
    def _is_Terminal_Tool(self, Tool_display_name: str) -> bool:
        """Terminal Tool인지 확인
        
        Args:
            Tool_display_name: Tool 표시 이름
            
        Returns:
            bool: Terminal Tool 여부
        """
        return (
            "Terminal" in Tool_display_name.lower() or 
            "command" in Tool_display_name.lower() or
            "exec" in Tool_display_name.lower() or
            "shell" in Tool_display_name.lower()
        )
    
    def _Process_Terminal_Tool_Message(self, Tool_display_name: str, content: str) -> List[Dict[str, Any]]:
        """Terminal Tool Message Processing
        
        Args:
            Tool_display_name: Tool 표시 이름
            content: Message 내용
            
        Returns:
            List[Dict]: Terminal 엔트리 목록
        """
        entries = []
        
        lines = content.split('\n') if content else []
        
        command_found = False
        for i, line in enumerate(lines):
            line = line.strip()
            if any(indicator in line.lower() for indicator in ['$', '#', 'command:', 'executing:', 'Running:']):
                cleaned_command = self.extract_command_from_line(line)
                if cleaned_command:
                    entries.append({
                        "type": "command",
                        "content": self.clean_command(cleaned_command),
                        "timestamp": datetime.now().strftime("%H:%M:%S")
                    })
                    command_found = True
                    
                    remaining_Output = '\n'.join(lines[i+1:])
                    if remaining_Output.strip():
                        entries.append({
                            "type": "Output",
                            "content": self.sanitize_Output(remaining_Output.strip()),
                            "timestamp": datetime.now().strftime("%H:%M:%S")
                        })
                    break
        
        if not command_found and content.strip():
            entries.append({
                "type": "command",
                "content": self.clean_command(f"{Tool_display_name.lower()}"),
                "timestamp": datetime.now().strftime("%H:%M:%S")
            })
            entries.append({
                "type": "Output",
                "content": self.sanitize_Output(content),
                "timestamp": datetime.now().strftime("%H:%M:%S")
            })
        
        return entries
    
    def Process_Structured_Messages(self, Structured_Messages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Structure화된 Message를 Terminal 히스토리로 Process
        
        Args:
            Structured_Messages: Structure화된 Message 목록
            
        Returns:
            List[Dict]: Terminal 히스토리 엔트리 목록
        """
        Terminal_entries = []
        
        if not Structured_Messages:
            return Terminal_entries
        
        for Message in Structured_Messages:
            Message_id = Message.get("id")
            
            if Message_id in self.Processed_Messages:
                continue
                
            Message_type = Message.get("type")
            
            # Tool Message Processing
            if Message_type == "Tool":
                Tool_display_name = Message.get("Tool_display_name", "Tool")
                content = Message.get("content", "")
                
                if Tool_display_name and content:
                    Terminal_entries.append({
                        "type": "command",
                        "content": self.clean_command(Tool_display_name),
                        "timestamp": datetime.now().strftime("%H:%M:%S")
                    })
                    # Output Addition
                    Terminal_entries.append({
                        "type": "Output",
                        "content": self.sanitize_Output(content),
                        "timestamp": datetime.now().strftime("%H:%M:%S")
                    })
                    
                    self.Processed_Messages.add(Message_id)
        
        return Terminal_entries
    
    def initialize_Terminal_state(self):
        """Terminal Status 초기화"""
        if "Terminal_history" not in st.session_state:
            st.session_state.Terminal_history = []
    
    def clear_Terminal_state(self):
        """Terminal Status 완전 초기화"""
        self.Processed_Messages = set()
        st.session_state.Terminal_history = []
    
    def get_Terminal_history(self) -> List[Dict[str, Any]]:
        """현재 Terminal 히스토리 반환"""
        return st.session_state.get("Terminal_history", [])
    
    def Update_Terminal_history_realtime(self, new_entries: List[Dict[str, Any]]):
        """Terminal 히스토리 실시간 Update (더 이상 사용 안함)
        
        Args:
            new_entries: 새로 Addition할 Terminal 엔트리
        """
        self.Update_Terminal_history(new_entries)
    
    def Update_Terminal_history(self, new_entries: List[Dict[str, Any]]):
        """Terminal 히스토리 Update (기본 Version)
        
        Args:
            new_entries: 새로 Addition할 Terminal 엔트리
        """
        if "Terminal_history" not in st.session_state:
            st.session_state.Terminal_history = []
        
        st.session_state.Terminal_history.extend(new_entries)
    
    def _trigger_Terminal_ui_Update(self):
        """Terminal UI 실시간 Update 트리거 (더 이상 사용 안함)"""
        pass


_Terminal_Processor = None

def get_Terminal_Processor() -> TerminalProcessor:
    """Terminal 프로세서 싱글톤 인스턴스 반환"""
    global _Terminal_Processor
    if _Terminal_Processor is None:
        _Terminal_Processor = TerminalProcessor()
    return _Terminal_Processor
