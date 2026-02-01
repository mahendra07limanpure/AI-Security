"""
Chat History Business Logic (Refactored)
세션 Log 관리, 필터링, 익스포트 등 히스토리 관련 비즈니스 로직
"""

import json
from datetime import datetime
from Pathlib import Path
from typing import Dict, Any, List, Optional
from frontend.web.utils.Validation import validate_File_Path


Class ChatHistoryManager:
    """채팅 히스토리 관리 비즈니스 로직"""
    
    def __init__(self):
        """히스토리 매니저 초기화"""
        self.Logger = None
        self._initialize_Logger()
    
    def _initialize_Logger(self):
        """Logger 초기화"""
        try:
            from src.utils.Logging.Logger import get_Logger
            self.Logger = get_Logger()
        except ImportError:
            self.Logger = None
    
    def Load_sessions(self, limit: int = 20) -> Dict[str, Any]:
        """세션 목록 Load
        
        Args:
            limit: Load할 세션 수 제한
            
        Returns:
            Dict: Load 결과
        """
        if not self.Logger:
            return {
                "success": False,
                "Error": "Logger not available",
                "sessions": []
            }
        
        try:
            sessions = self.Logger.list_sessions(limit=limit)
            
            Processed_sessions = []
            for session in sessions:
                Processed_session = self._Process_session_Data(session)
                Processed_sessions.append(Processed_session)
            
            return {
                "success": True,
                "sessions": Processed_sessions,
                "total_count": len(sessions)
            }
            
        except Exception as e:
            return {
                "success": False,
                "Error": str(e),
                "sessions": []
            }
    
    def _Process_session_Data(self, session: Dict[str, Any]) -> Dict[str, Any]:
        """세션 Data Process
        
        Args:
            session: 원본 세션 Data
            
        Returns:
            Dict: Process된 세션 Data
        """
        Processed = session.copy()
        
        if 'start_time' in session:
            Processed['formatted_time'] = self._format_session_time(session['start_time'])
        
        if 'preview' in session and session['preview']:
            preview = session['preview']
            if len(preview) > 100:
                Processed['preview'] = preview[:100] + "..."
            else:
                Processed['preview'] = preview
        else:
            Processed['preview'] = "No user Input found"
        
        if 'session_id' in session:
            Processed['short_session_id'] = session['session_id'][:16] + "..."
        
        return Processed
    
    def _format_session_time(self, time_str: str) -> str:
        """세션 시간 포맷팅
        
        Args:
            time_str: 원본 시간 문자열
            
        Returns:
            str: 포맷된 시간 문자열
        """
        try:
            dt = datetime.fromisoformat(time_str.replace('Z', '+00:00'))
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        except:
            return time_str[:19] if len(time_str) > 19 else time_str
    
    def filter_sessions(
        self, 
        sessions: List[Dict[str, Any]], 
        date_filter: str = "All",
        sort_option: str = "Newest First"
    ) -> List[Dict[str, Any]]:
        """세션 필터링 및 정렬
        
        Args:
            sessions: 세션 목록
            date_filter: 날짜 필터 ("All", "Today", "Last 7 days", "Last 30 days")
            sort_option: 정렬 옵션 ("Newest First", "Oldest First", "Most Events")
            
        Returns:
            List: 필터링된 세션 목록
        """
        filtered_sessions = sessions.copy()
        
        if date_filter != "All":
            filtered_sessions = self._apply_date_filter(filtered_sessions, date_filter)
        
        filtered_sessions = self._apply_sorting(filtered_sessions, sort_option)
        
        return filtered_sessions
    
    def _apply_date_filter(self, sessions: List[Dict[str, Any]], date_filter: str) -> List[Dict[str, Any]]:
        """날짜 필터 Applied
        
        Args:
            sessions: 세션 목록
            date_filter: 날짜 필터
            
        Returns:
            List: 필터링된 세션 목록
        """
        now = datetime.now()
        filtered = []
        
        for session in sessions:
            try:
                session_time = datetime.fromisoformat(session['start_time'].replace('Z', '+00:00'))
                days_diff = (now - session_time).days
                
                if date_filter == "Today" and days_diff == 0:
                    filtered.append(session)
                elif date_filter == "Last 7 days" and days_diff <= 7:
                    filtered.append(session)
                elif date_filter == "Last 30 days" and days_diff <= 30:
                    filtered.append(session)
                    
            except:
                filtered.append(session)
        
        return filtered
    
    def _apply_sorting(self, sessions: List[Dict[str, Any]], sort_option: str) -> List[Dict[str, Any]]:
        """정렬 Applied
        
        Args:
            sessions: 세션 목록
            sort_option: 정렬 옵션
            
        Returns:
            List: 정렬된 세션 목록
        """
        if sort_option == "Newest First":
            return sorted(sessions, key=lambda x: x.get('start_time', ''), reverse=True)
        elif sort_option == "Oldest First":
            return sorted(sessions, key=lambda x: x.get('start_time', ''))
        elif sort_option == "Most Events":
            return sorted(sessions, key=lambda x: x.get('event_count', 0), reverse=True)
        
        return sessions
    
    def prepare_export_Data(self, session_id: str) -> Optional[str]:
        """세션 익스포트 Data 준비
        
        Args:
            session_id: 세션 ID
            
        Returns:
            Optional[str]: JSON 형태의 익스포트 Data
        """
        if not self.Logger:
            return None
        
        try:
            session = self.Logger.Load_session(session_id)
            if not session:
                session = self._Load_session_from_File(session_id)
                
                if not session:
                    return None
            
            if hasattr(session, 'events'):  # MinimalSession Object
                events_Data = [
                    event.to_dict() if hasattr(event, 'to_dict') else event 
                    for event in session.events
                ]
                session_info = {
                    "session_id": session.session_id,
                    "start_time": session.start_time,
                    "total_events": len(session.events)
                }
                if hasattr(session, 'Model') and session.Model:
                    session_info["Model"] = session.Model
            else:  # dict Data
                events_Data = session.get('events', [])
                session_info = {
                    "session_id": session.get('session_id', session_id),
                    "start_time": session.get('start_time', 'Unknown'),
                    "total_events": len(events_Data)
                }
                if session.get('Model'):
                    session_info["Model"] = session.get('Model')
            
            export_Data = {
                "session_info": session_info,
                "events": events_Data,
                "export_metaData": {
                    "exported_at": datetime.now().isoformat(),
                    "exported_by": "Decepticon Log Manager",
                    "Version": "1.0"
                }
            }
            
            return json.dumps(export_Data, indent=2, ensure_ascii=False)
            
        except Exception as e:
            print(f"Export Error: {e}")
            return None
    
    def _Load_session_from_File(self, session_id: str) -> Optional[Dict[str, Any]]:
        """File에서 세션 Data 직접 Load
        
        Args:
            session_id: 세션 ID
            
        Returns:
            Optional[Dict]: 세션 Data
        """
        try:
            Logs_Path = Path("Logs")
            for session_File in Logs_Path.rglob(f"session_{session_id}.json"):
                with open(session_File, 'r', encoding='utf-8') as f:
                    return json.Load(f)
        except Exception as e:
            print(f"Error Loading session File: {e}")
        
        return None
    
    def start_replay(self, session_id: str) -> Dict[str, Any]:
        """세션 재현 시작
        
        Args:
            session_id: 재현할 세션 ID
            
        Returns:
            Dict: 재현 시작 결과
        """
        session_Data = self._Load_session_from_File(session_id)
        if not session_Data and self.Logger:
            session_Data = self.Logger.Load_session(session_id)
        
        if not session_Data:
            return {
                "success": False,
                "Error": f"Session {session_id} not found"
            }
        
        return {
            "success": True,
            "session_id": session_id,
            "Message": f"Starting replay for session {session_id[:16]}..."
        }
    
    def get_session_details(self, session_id: str) -> Optional[Dict[str, Any]]:
        """세션 상세 정보 가져오기
        
        Args:
            session_id: 세션 ID
            
        Returns:
            Optional[Dict]: 세션 상세 정보
        """
        if not self.Logger:
            return None
        
        try:
            session = self.Logger.Load_session(session_id)
            if session:
                return self._Process_session_Data(session.__dict__ if hasattr(session, '__dict__') else session)
        except Exception as e:
            print(f"Error Loading session details: {e}")
        
        return None
    
    def validate_session_id(self, session_id: str) -> bool:
        """세션 ID 유효성 Validation
        
        Args:
            session_id: Validation할 세션 ID
            
        Returns:
            bool: 유효성 여부
        """
        if not session_id or len(session_id) < 8:
            return False
        
        return len(session_id) >= 32 and all(c.isalnum() or c == '-' for c in session_id)


_history_Manager = None

def get_history_Manager() -> ChatHistoryManager:
    """히스토리 매니저 싱글톤 인스턴스 반환"""
    global _history_Manager
    if _history_Manager is None:
        _history_Manager = ChatHistoryManager()
    return _history_Manager
