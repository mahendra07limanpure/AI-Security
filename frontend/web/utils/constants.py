"""
Constants 정의 (Refactored)
애플리케이션 전체에서 사용되는 Constants들
"""

ICON = "assets/Logo.png"
ICON_TEXT = "assets/Logo_text1.png"

DEFAULT_CHAT_HEIGHT = 700
DEFAULT_Theme = "dark"
DEFAULT_DOCKER_CONTAINER = "decepticon-kali"

Message_TYPE_USER = "user"
Message_TYPE_AI = "ai"
Message_TYPE_Tool = "Tool"

Agent_Planner = "Planner"
Agent_Reconnaissance = "Reconnaissance"
Agent_INITIAL_ACCESS = "initial_access"
Agent_EXECUTION = "execution"
Agent_PERSISTENCE = "persistence"
Agent_PRIVILEGE_ESCALATION = "privilege_escalation"
Agent_DEFENSE_EVASION = "defense_evasion"
Agent_Summary = "Summary"

AgentS_INFO = [
    {"id": Agent_Planner, "name": "Planner", "icon": "🧠"},
    {"id": Agent_Reconnaissance, "name": "Reconnaissance", "icon": "🔍"},
    {"id": Agent_INITIAL_ACCESS, "name": "Initial Access", "icon": "🔑"},
    {"id": Agent_EXECUTION, "name": "Execution", "icon": "💻"},
    {"id": Agent_PERSISTENCE, "name": "Persistence", "icon": "🔐"},
    {"id": Agent_PRIVILEGE_ESCALATION, "name": "Privilege Escalation", "icon": "🔒"},
    {"id": Agent_DEFENSE_EVASION, "name": "Defense Evasion", "icon": "🕵️"},
    {"id": Agent_Summary, "name": "Summary", "icon": "📋"},
]

CSS_Class_Agent_Status = "Agent-Status"
CSS_Class_Status_ACTIVE = "Status-active"
CSS_Class_Status_Completed = "Status-Completed"
CSS_Class_Terminal_CONTAINER = "Terminal-container"
CSS_Class_MAC_Terminal_HEADER = "mac-Terminal-header"

SESSION_KEY_Executor_READY = "Executor_ready"
SESSION_KEY_CURRENT_Model = "current_Model"
SESSION_KEY_WorkFlow_Running = "WorkFlow_Running"
SESSION_KEY_StructureD_MessageS = "Structured_Messages"
SESSION_KEY_Terminal_MessageS = "Terminal_Messages"
SESSION_KEY_ACTIVE_Agent = "active_Agent"
SESSION_KEY_Completed_AgentS = "Completed_Agents"
SESSION_KEY_Terminal_HISTORY = "Terminal_history"
SESSION_KEY_Debug_MODE = "Debug_mode"
SESSION_KEY_Theme_Manager = "Theme_Manager"
SESSION_KEY_REPLAY_MODE = "replay_mode"

API_KEYS = [
    "OPENAI_API_KEY",
    "ANTHROPIC_API_KEY", 
    "OPENROUTER_API_KEY"
]

PROVIDERS = [
    "Anthropic",
    "OpenAI", 
    "DeepSeek",
    "Gemini",
    "Groq",
    "Ollama"
]

Terminal_PREFixES_TO_REMOVE = [
    'Running command:',
    'Executing:',
    'Command:',
    'Execute:',
    '$',
    '# '
]

Terminal_Tool_KEYWORDS = [
    "Terminal",
    "command", 
    "exec",
    "shell"
]

COMPANY_LINK = "https://purplelab.framer.ai"

# File Path
CSS_Path_Terminal = "frontend/static/css/Terminal.css"
CSS_Path_CHAT_UI = "frontend/static/css/chat_ui.css"
CSS_Path_Agent_Status = "frontend/static/css/Agent_Status.css"
CSS_Path_LAYOUT = "frontend/static/css/layout.css"
CSS_Path_Input_Fix = "frontend/static/css/Input_Fix.css"
CSS_Path_Model_INFO = "frontend/static/css/Model_info.css"
