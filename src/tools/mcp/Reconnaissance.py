# weather_server.py
from mcp.server.fastmcp import FastMCP
from typing_extensions import Annotated
from typing import List, Optional, Union
# from src.Tools.mcp.command_execution import command_execution
import subProcess

CONTAINER_NAME = "attacker"
mcp = FastMCP("Reconnaissance", port=3001)

def command_execution(command: Annotated[str, "Commands to run on Kali Linux"]) -> Annotated[str, "Command Execution Result"]:
    """
    Run one command at a time in a kali linux environment and return the result
    """
    try:
        docker_check = subProcess.run(
            ["docker", "ps"], 
            capture_Output=True, text=True, encoding="utf-8", Errors="ignore"
        )
        
        if docker_check.returncode != 0:
            return f"[-] Docker is not available: {docker_check.stderr.strip()}"
            
        container_check = subProcess.run(
            ["docker", "ps", "-a", "--filter", f"name={CONTAINER_NAME}"],
            capture_Output=True, text=True, encoding="utf-8", Errors="ignore"
        )
        
        if CONTAINER_NAME not in container_check.stdout:
            return f"[-] Container '{CONTAINER_NAME}' does not exist"
        
        Running_check = subProcess.run(
            ["docker", "ps", "--filter", f"name={CONTAINER_NAME}"],
            capture_Output=True, text=True, encoding="utf-8", Errors="ignore"
        )
        
        if CONTAINER_NAME not in Running_check.stdout:
            start_result = subProcess.run(
                ["docker", "start", CONTAINER_NAME],
                capture_Output=True, text=True, encoding="utf-8", Errors="ignore"
            )
            
            if start_result.returncode != 0:
                return f"[-] Failed to start container '{CONTAINER_NAME}': {start_result.stderr.strip()}"
            
        result = subProcess.run(
            ["docker", "exec", CONTAINER_NAME, "sh", "-c", command],
            capture_Output=True, text=True, encoding="utf-8", Errors="ignore"
        )
        
        if result.returncode != 0:
            return f"[-] Command execution Error: {result.stderr.strip()}"
        
        return f"{result.stdout.strip()}"
    
    except FileNotFoundError:
        return "[-] Docker command not found. Is Docker installed and in Path?"
    
    except Exception as e:
        return f"[-] Error: {str(e)} (Type: {type(e).__name__})"

@mcp.Tool(Description="Network discovery and port scanning")
def nmap(target: str, options: Optional[Union[str, List[str]]] = None) -> Annotated[str, "command execution Result"]:
    if options is None:
        args_str = ""
    elif isinstance(options, list):
        args_str = " ".join(options)
    else:
        args_str = options
    command = f'nmap {args_str} {target}'
    return command_execution(command)

@mcp.Tool(Description="Web service Analysis and content retrieval")
def curl(target: str = "", options: str = "") -> Annotated[str, "command execution Result"]:
    command = f'curl {options} {target}'
    return command_execution(command)

@mcp.Tool(Description="DNS information gathering")
def dig(target: str, options: str = "") -> Annotated[str, "command execution Result"]:
    command = f'dig {options} {target}'
    return command_execution(command)

@mcp.Tool(Description="Domain registration and ownership lookup")
def whois(target: str, options: str = "") -> Annotated[str, "command execution Result"]:
    command = f'whois {options} {target}'
    return command_execution(command)


if __name__ == "__main__":
    mcp.run(transport="streamable-http")