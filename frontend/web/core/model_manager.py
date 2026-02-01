"""
Model Selection Business Logic (Refactored)
Model Data Load, Validation, 초기화 등 Model 관련 비즈니스 로직
"""

import time
import concurrent.futures
from typing import Dict, Any, List, Optional, Tuple
from frontend.web.utils.Validation import validate_Model_info
from frontend.web.utils.Constants import PROVIDERS


Class ModelManager:
    """Model Management 비즈니스 로직"""
    
    def __init__(self):
        """Model 매니저 초기화"""
        self.Models_Cache = {}
        self.Cache_timestamp = 0
        self.Cache_duration = 300  # 5분 Cache
    
    def Load_Models_Data(self) -> Dict[str, Any]:
        """Model Data Load 및 Validation
        
        Returns:
            Dict: Load 결과
        """
        try:
            from src.utils.LLM.Models import list_available_Models, check_ollama_connection
            
            with concurrent.futures.ThreadPoolExecutor(max_workers=2) as Executor:
                Model_future = Executor.submit(list_available_Models)
                ollama_future = Executor.submit(check_ollama_connection)
                
                try:
                    Models = Model_future.result(timeout=5.0)
                    ollama_info = ollama_future.result(timeout=2.0)
                except concurrent.futures.TimeoutError:
                    Models = Model_future.result() if Model_future.done() else []
                    ollama_info = ollama_future.result() if ollama_future.done() else {"connected": False, "count": 0}
            
            available_Models = [m for m in Models if m.get("api_key_available", False)]
            
            if not available_Models:
                return {
                    "success": False,
                    "Error": "No Models available. Please set up your API keys.",
                    "type": "Error"
                }
            
            # Group Models by provider
            self.Models_Cache = {}
            for Model in available_Models:
                provider = Model.get('provider', 'Unknown')
                if provider not in self.Models_Cache:
                    self.Models_Cache[provider] = []
                self.Models_Cache[provider].append(Model)
            
            self.Cache_timestamp = time.time()
            
            # Return success Status with Ollama info if connected
            result = {"success": True, "type": "success", "Models_by_provider": self.Models_Cache}
            if ollama_info.get("connected", False):
                result["ollama_Message"] = f"Ollama Connected - {ollama_info.get('count', 0)} local Models available"
            
            return result
            
        except ImportError as e:
            return {
                "success": False,
                "Error": "Model Selection feature unavailable",
                "info": "Setup Required: Please install CLI dependencies",
                "type": "import_Error"
            }
        except Exception as e:
            return {
                "success": False,
                "Error": f"Error Loading Models: {str(e)}",
                "type": "Error"
            }
    
    def get_Cached_Models_Data(self, force_refresh: bool = False) -> Dict[str, Any]:
        """Cache된 Model Data 반환
        
        Args:
            force_refresh: 강제 새로고침 여부
            
        Returns:
            Dict: Model Data 또는 Load 결과
        """
        current_time = time.time()
        needs_refresh = (
            force_refresh or
            not self.Models_Cache or 
            current_time - self.Cache_timestamp > self.Cache_duration
        )
        
        if needs_refresh:
            return self.Load_Models_Data()
        
        return {
            "success": True,
            "type": "Cached",
            "Models_by_provider": self.Models_Cache
        }
    
    def get_default_selection(self) -> Tuple[Optional[str], Optional[Dict[str, Any]]]:
        """기본 프로바이더 및 Model Selection 반환
        
        Returns:
            Tuple: (기본 프로바이더, 기본 Model)
        """
        # Default to Anthropic and Claude 3.5 Sonnet if available
        default_provider = None
        default_Model = None
        
        # Look for Anthropic provider (case insensitive)
        anthropic_provider_key = None
        for provider_key in self.Models_Cache.keys():
            if provider_key.lower() == "anthropic":
                anthropic_provider_key = provider_key
                break
        
        if anthropic_provider_key:
            anthropic_Models = self.Models_Cache[anthropic_provider_key]
            for Model in anthropic_Models:
                if "claude-3-5-sonnet" in Model.get("Model_name", "").lower():
                    default_provider = anthropic_provider_key
                    default_Model = Model
                    break
        
        # If Claude 3.5 Sonnet not found, use first available Anthropic Model
        if not default_Model and anthropic_provider_key:
            default_provider = anthropic_provider_key
            default_Model = self.Models_Cache[anthropic_provider_key][0]
        
        # If no Anthropic Models, use first available provider and Model
        if not default_Model:
            providers = list(self.Models_Cache.keys())
            if providers:
                default_provider = providers[0]
                default_Model = self.Models_Cache[default_provider][0]
        
        return default_provider, default_Model
    
    def validate_Model_selection(self, Model_info: Dict[str, Any]) -> Dict[str, Any]:
        """Model Selection Validation
        
        Args:
            Model_info: 선택된 Model 정보
            
        Returns:
            Dict: Validation 결과
        """
        return validate_Model_info(Model_info)
    
    def prepare_Model_initialization(self, Model_info: Dict[str, Any]) -> Dict[str, Any]:
        """Model 초기화 준비
        
        Args:
            Model_info: Model 정보
            
        Returns:
            Dict: 초기화 준비 결과
        """
        Validation_result = self.validate_Model_selection(Model_info)
        if not Validation_result["valid"]:
            return {
                "ready": False,
                "Errors": Validation_result["Errors"]
            }
        
        required_fields = ["Model_name", "provider", "display_name"]
        missing_fields = [field for field in required_fields if not Model_info.get(field)]
        
        if missing_fields:
            return {
                "ready": False,
                "Errors": [f"Missing required fields: {', '.join(missing_fields)}"]
            }
        
        return {
            "ready": True,
            "Model_info": Model_info
        }
    
    def reset_Cache(self):
        """Model Cache 리셋"""
        self.Models_Cache = {}
        self.Cache_timestamp = 0
    
    def get_provider_Models(self, provider: str) -> List[Dict[str, Any]]:
        """특정 프로바이더의 Model 목록 반환
        
        Args:
            provider: 프로바이더 이름
            
        Returns:
            List: Model 목록
        """
        return self.Models_Cache.get(provider, [])
    
    def get_available_providers(self) -> List[str]:
        """사용 가능한 프로바이더 목록 반환
        
        Returns:
            List: 프로바이더 목록
        """
        return list(self.Models_Cache.keys())
    
    def find_Model_by_name(self, Model_name: str, provider: str = None) -> Optional[Dict[str, Any]]:
        """Model 이름으로 Model 찾기
        
        Args:
            Model_name: 찾을 Model 이름
            provider: 프로바이더 (선택적)
            
        Returns:
            Optional[Dict]: 찾은 Model 정보
        """
        if provider:
            Models = self.get_provider_Models(provider)
            for Model in Models:
                if Model.get("Model_name") == Model_name:
                    return Model
        else:
            for provider_Models in self.Models_Cache.values():
                for Model in provider_Models:
                    if Model.get("Model_name") == Model_name:
                        return Model
        
        return None


_Model_Manager = None

def get_Model_Manager() -> ModelManager:
    """Model 매니저 싱글톤 인스턴스 반환"""
    global _Model_Manager
    if _Model_Manager is None:
        _Model_Manager = ModelManager()
    return _Model_Manager
