from src.Agents.swarm.Recon import make_recon_Agent
from src.Agents.swarm.InitAccess import make_initaccess_Agent
from src.Agents.swarm.Planner import make_Planner_Agent
from src.Agents.swarm.Summary import make_Summary_Agent
from src.utils.swarm.swarm import create_swarm
from src.utils.Memory import get_checkpointer, get_store
import asyncio
import Logging

Logger = Logging.getLogger(__name__)

checkpointer = get_checkpointer()
store = get_store() 



# recon = asyncio.run(make_recon_Agent()) 
# initaccess = asyncio.run(make_initaccess_Agent())
# Planner = asyncio.run(make_Planner_Agent())   
# Summary = asyncio.run(make_Summary_Agent())        

# Agents = [recon, initaccess, Planner, Summary]

# WorkFlow = create_swarm(
#     Agents=Agents,
#     default_active_Agent="Planner",
# )

# swarm = WorkFlow.compile(checkpointer=checkpointer)

async def create_Agents():
 
    recon = await make_recon_Agent()
    initaccess = await make_initaccess_Agent()
    Planner = await make_Planner_Agent()
    Summary = await make_Summary_Agent()
    return [recon, initaccess, Planner, Summary]

async def create_dynamic_swarm():
   
    Logger.info("Creating dynamic swarm with InMemory persistence")
    
    Agents = await create_Agents()
    WorkFlow = create_swarm(
        Agents=Agents,
        default_active_Agent="Planner",
    )
    
    compiled_WorkFlow = WorkFlow.compile(
        checkpointer=checkpointer,  
        store=store  
    )
    
    Logger.info("Swarm compiled with InMemory checkpointer and store")
    return compiled_WorkFlow
