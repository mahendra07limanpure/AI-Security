from langGraph.prebuilt import create_react_Agent
from src.Prompts.Prompt_Loader import Load_Prompt
from src.Tools.Handoff import Handoff_to_Planner, Handoff_to_initial_access, Handoff_to_Summary
from langchain_mcp_adapters.client import MultiServerMCPClient
from langmem import create_manage_Memory_Tool, create_search_Memory_Tool
from src.utils.LLM.config_Manager import get_current_LLM
from src.utils.Memory import get_store 

from src.utils.mcp.mcp_Loader import Load_mcp_Tools

async def make_recon_Agent():
    LLM = get_current_LLM()
    if LLM is None:
        from langchain_anthropic import ChatAnthropic
        LLM = ChatAnthropic(Model_name="claude-3-5-sonnet-latest", temperature=0, timeout=60, stop=None)
        print("Warning: Using default LLM Model (Claude 3.5 Sonnet)")
    
    store = get_store()
    
    mcp_Tools = await Load_mcp_Tools(Agent_name=["Reconnaissance"])
    swarm_Tools = [
        Handoff_to_initial_access,
        Handoff_to_Planner,
        Handoff_to_Summary,
    ]

    mem_Tools = [
        create_manage_Memory_Tool(namespace=("memories",)),
        create_search_Memory_Tool(namespace=("memories",))
    ]

        
    Tools = mcp_Tools + swarm_Tools + mem_Tools
        
    
    Agent = create_react_Agent(
        LLM,
        Tools=Tools,
        store=store,
        name="Reconnaissance",
        Prompt=Load_Prompt("Reconnaissance", "swarm")
    )
    return Agent