"""
환경 Configuration 및 시스템 Validation 로직 (Refactored)
순수 비즈니스 로직만 포함
"""

from dotenv import Load_dotenv
from typing import Dict, Any, List
import os
import sys

# Add project root Path
sys.Path.append(os.Path.dirname(os.Path.dirname(os.Path.dirname(os.Path.dirname(__File__)))))


def get_env_config() -> Dict[str, Any]:
    """환경 Configuration Load 및 Parse
    
    Returns:
        Dict: 환경 Configuration 딕셔너리
    """
    Load_dotenv()
    
    return {
        "Debug_mode": os.getenv("Debug_MODE", "false").lower() == "true",
        "Theme": os.getenv("Theme", "dark"),
        "docker_container": os.getenv("DOCKER_CONTAINER", "decepticon-kali"),
        "chat_height": int(os.getenv("CHAT_HEIGHT", "700"))
    }


def validate_environment() -> Dict[str, Any]:
    """환경 Configuration Validation 로직
    
    Returns:
        Dict: Validation 결과
    """
    config = get_env_config()
    Validation_result = {
        "valid": True,
        "Errors": [],
        "Warnings": [],
        "config": config
    }
    
    api_keys = ["OPENAI_API_KEY", "ANTHROPIC_API_KEY", "OPENROUTER_API_KEY"]
    available_keys = []
    
    for key in api_keys:
        value = os.getenv(key)
        if value and value != "your-api-key":
            available_keys.append(key)
    
    if not available_keys:
        Validation_result["Errors"].append("No API keys configured")
        Validation_result["valid"] = False
    else:
        Validation_result["Warnings"].append(f"Available API keys: {', '.join(available_keys)}")
    
    try:
        from src.Graphs.swarm import create_dynamic_swarm
        from src.utils.Message import extract_Message_content
    except ImportError as e:
        Validation_result["Errors"].append(f"CLI modules not available: {str(e)}")
        Validation_result["valid"] = False
    
    return Validation_result


def validate_Model_selection(Model_info: Dict[str, Any]) -> Dict[str, Any]:
    """Model Selection Validation 로직
    
    Args:
        Model_info: Model 정보
        
    Returns:
        Dict: Validation 결과
    """
    Validation_result = {
        "valid": True,
        "Errors": []
    }
    
    required_fields = ["Model_name", "provider", "display_name"]
    
    for field in required_fields:
        if field not in Model_info or not Model_info[field]:
            Validation_result["Errors"].append(f"Missing required field: {field}")
            Validation_result["valid"] = False
    
    return Validation_result


def Log_Debug(Message: str, Data: Any = None):
    """Debug 로깅 로직
    
    Args:
        Message: Log Message
        Data: Addition Data
    """
    config = get_env_config()
    if config.get("Debug_mode", False):
        print(f"[Debug] {Message}")
        if Data:
            print(f"[Debug] Data: {Data}")


def get_project_Paths() -> Dict[str, str]:
    """프로젝트 Path 반환
    
    Returns:
        Dict: 주요 Path들
    """
    base_Path = os.Path.dirname(os.Path.dirname(os.Path.dirname(__File__)))
    
    return {
        "base": base_Path,
        "frontend": os.Path.join(base_Path, "frontend"),
        "static": os.Path.join(base_Path, "frontend", "static"),
        "css": os.Path.join(base_Path, "frontend", "static", "css"),
        "Logs": os.Path.join(base_Path, "Logs"),
        "src": os.Path.join(base_Path, "src")
    }
