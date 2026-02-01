"""
Validation 로직 (Refactored)
다양한 Input값과 Status에 대한 Validation Function들
"""

import streamlit as st
from typing import Dict, Any, List, Optional
from frontend.web.utils.Constants import (
    SESSION_KEY_CURRENT_Model,
    SESSION_KEY_Executor_READY,
    API_KEYS,
    PROVIDERS
)


def check_Model_required() -> bool:
    """Model Selection 여부 Validation
    
    Returns:
        bool: Model이 선택되어 있으면 True, 없으면 False
    """
    return bool(st.session_state.get(SESSION_KEY_CURRENT_Model))


def validate_session_state() -> Dict[str, Any]:
    """세션 Status Validation
    
    Returns:
        Dict: Validation 결과
    """
    Validation_result = {
        "valid": True,
        "Errors": [],
        "Warnings": []
    }
    
    required_keys = [
        SESSION_KEY_Executor_READY,
        SESSION_KEY_CURRENT_Model
    ]
    
    for key in required_keys:
        if key not in st.session_state:
            Validation_result["Errors"].append(f"Missing session state: {key}")
            Validation_result["valid"] = False
    
    if not st.session_state.get(SESSION_KEY_Executor_READY, False):
        Validation_result["Warnings"].append("Executor not ready")
    
    return Validation_result


def validate_user_Input(user_Input: str) -> Dict[str, Any]:
    """사용자 Input Validation
    
    Args:
        user_Input: 사용자 Input 텍스트
        
    Returns:
        Dict: Validation 결과
    """
    Validation_result = {
        "valid": True,
        "Errors": [],
        "cleaned_Input": ""
    }
    
    if not user_Input:
        Validation_result["Errors"].append("Empty Input")
        Validation_result["valid"] = False
        return Validation_result
    
    cleaned = user_Input.strip()
    
    if not cleaned:
        Validation_result["Errors"].append("Input contains only whitespace")
        Validation_result["valid"] = False
        return Validation_result
    
    if len(cleaned) > 5000:
        Validation_result["Errors"].append("Input too long (max 5000 characters)")
        Validation_result["valid"] = False
        return Validation_result
    
    Validation_result["cleaned_Input"] = cleaned
    return Validation_result


def validate_Model_info(Model_info: Dict[str, Any]) -> Dict[str, Any]:
    """Model 정보 Validation
    
    Args:
        Model_info: Model 정보 딕셔너리
        
    Returns:
        Dict: Validation 결과
    """
    Validation_result = {
        "valid": True,
        "Errors": []
    }
    
    if not isinstance(Model_info, dict):
        Validation_result["Errors"].append("Model info must be a dictionary")
        Validation_result["valid"] = False
        return Validation_result
    
    required_fields = ["Model_name", "provider", "display_name"]
    
    for field in required_fields:
        if field not in Model_info:
            Validation_result["Errors"].append(f"Missing required field: {field}")
            Validation_result["valid"] = False
        elif not Model_info[field]:
            Validation_result["Errors"].append(f"Empty required field: {field}")
            Validation_result["valid"] = False
    
    if "provider" in Model_info:
        provider = Model_info["provider"]
        provider_found = any(provider.lower() == p.lower() for p in PROVIDERS)
        if not provider_found:
            Validation_result["Errors"].append(f"Unknown provider: {provider}")
            Validation_result["valid"] = False
    
    return Validation_result


def validate_Message_format(Message: Dict[str, Any]) -> Dict[str, Any]:
    """Message 형식 Validation
    
    Args:
        Message: Message 딕셔너리
        
    Returns:
        Dict: Validation 결과
    """
    Validation_result = {
        "valid": True,
        "Errors": []
    }
    
    if not isinstance(Message, dict):
        Validation_result["Errors"].append("Message must be a dictionary")
        Validation_result["valid"] = False
        return Validation_result
    
    required_fields = ["type", "content", "id"]
    
    for field in required_fields:
        if field not in Message:
            Validation_result["Errors"].append(f"Missing required field: {field}")
            Validation_result["valid"] = False
    
    valid_types = ["user", "ai", "Tool"]
    if "type" in Message and Message["type"] not in valid_types:
        Validation_result["Errors"].append(f"Invalid Message type: {Message['type']}")
        Validation_result["valid"] = False
    
    return Validation_result


def validate_Terminal_entry(entry: Dict[str, Any]) -> Dict[str, Any]:
    """Terminal 엔트리 Validation
    
    Args:
        entry: Terminal 엔트리 딕셔너리
        
    Returns:
        Dict: Validation 결과
    """
    Validation_result = {
        "valid": True,
        "Errors": []
    }
    
    if not isinstance(entry, dict):
        Validation_result["Errors"].append("Terminal entry must be a dictionary")
        Validation_result["valid"] = False
        return Validation_result
    
    required_fields = ["type", "content", "timestamp"]
    
    for field in required_fields:
        if field not in entry:
            Validation_result["Errors"].append(f"Missing required field: {field}")
            Validation_result["valid"] = False
    
    valid_types = ["command", "Output"]
    if "type" in entry and entry["type"] not in valid_types:
        Validation_result["Errors"].append(f"Invalid Terminal entry type: {entry['type']}")
        Validation_result["valid"] = False
    
    return Validation_result


def validate_File_Path(File_Path: str, required_extension: Optional[str] = None) -> Dict[str, Any]:
    """File Path Validation
    
    Args:
        File_Path: File Path
        required_extension: 필수 확장자 (선택적)
        
    Returns:
        Dict: Validation 결과
    """
    Validation_result = {
        "valid": True,
        "Errors": []
    }
    
    if not File_Path:
        Validation_result["Errors"].append("Empty File Path")
        Validation_result["valid"] = False
        return Validation_result
    
    if required_extension:
        if not File_Path.endswith(required_extension):
            Validation_result["Errors"].append(f"File must have {required_extension} extension")
            Validation_result["valid"] = False
    
    if ".." in File_Path:
        Validation_result["Errors"].append("Path traversal detected")
        Validation_result["valid"] = False
    
    return Validation_result


def is_safe_html_content(content: str) -> bool:
    """HTML 내용 안전성 확인
    
    Args:
        content: HTML 내용
        
    Returns:
        bool: 안전하면 True
    """
    dangerous_tags = ["<script", "<iframe", "<Object", "<embed", "<link", "<meta"]
    
    content_lower = content.lower()
    
    for tag in dangerous_tags:
        if tag in content_lower:
            return False
    
    return True


def validate_WorkFlow_execution_state() -> Dict[str, Any]:
    """WorkFlow 실행 Status Validation
    
    Returns:
        Dict: Validation 결과
    """
    Validation_result = {
        "can_execute": True,
        "Errors": []
    }
    
    if not st.session_state.get(SESSION_KEY_Executor_READY, False):
        Validation_result["Errors"].append("Executor not ready")
        Validation_result["can_execute"] = False
    
    if st.session_state.get("WorkFlow_Running", False):
        Validation_result["Errors"].append("Another WorkFlow is already Running")
        Validation_result["can_execute"] = False
    
    if not st.session_state.get(SESSION_KEY_CURRENT_Model):
        Validation_result["Errors"].append("No Model selected")
        Validation_result["can_execute"] = False
    
    return Validation_result
