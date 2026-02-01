from mcp.server.fastmcp import FastMCP
from typing_extensions import Annotated
from typing import List
import subProcess
import uuid
import time
import os


mcp = FastMCP("Terminal", port=3003)

CONTAINER_NAME = "attacker"

def run(command: List[str]) -> subProcess.CompletedProcess:
    """일반 docker exec 명령어 실행"""
    return subProcess.run(
        ["docker", "exec", CONTAINER_NAME] + command,
        capture_Output=True, text=True, encoding='utf-8'
    )

def tmux_run(command: List[str]) -> subProcess.CompletedProcess:
    """tmux 명령어 실행"""
    return run(["tmux"] + command)

@mcp.Tool(Description="Create new Terminal sessions")
def create_session(
    session_names: Annotated[List[str], "Session names to create"]
) -> Annotated[List[str], "List of created session names"]:
    """새 tmux Terminal 세션들 생성"""
    created_sessions = []
    
    for session_name in session_names:
        result = tmux_run(["new-session", "-d", "-s", session_name])
        if result.returncode != 0:
            raise Exception(f"Failed to create session '{session_name}': {result.stderr}")
        created_sessions.append(session_name)
    
    return created_sessions
    

@mcp.Tool(Description="List all active sessions")
def session_list() -> Annotated[List[str], "List of session IDs"]:
    result = tmux_run(["list-sessions"])
    if result.returncode != 0:
        return []
    return [line.split(":")[0].strip() for line in result.stdout.strip().split('\n') if line.strip()]

# @mcp.Tool(Description="Execute command in session")
# def command_exec(
#     session_id: Annotated[str, "Session ID"],
#     command: Annotated[str, "Command to execute"],
# ) -> Annotated[str, "Command Output"]:
#     """command execute with File redirection and exit code checking"""
#     try:
#         channel = f"done-{session_id}-{uuid.uuid4().hex[:8]}"
#         timestamp = int(time.time())
#         Output_File = f"/tmp/cmd_Output_{session_id}_{timestamp}.txt"
#         Status_File = f"/tmp/cmd_Status_{session_id}_{timestamp}.txt"

#         full_command = f"({command}) > {Output_File} 2>&1; sync; echo $? > {Status_File}; sync; tmux wait-for -S {channel}"
        
#         result = tmux_run(["send-keys", "-t", session_id, full_command, "Enter"])
#         if result.returncode != 0:
#             raise Exception(f"Failed to execute command: {result.stderr}")
        
#         wait_result = tmux_run(["wait-for", channel])
#         if wait_result.returncode != 0:
#             raise Exception(f"Command execution monitoring failed: {wait_result.stderr}")
        
#         time.sleep(0.1)
        
#         try:
#             Output_check = run(["test", "-f", Output_File])
#             Status_check = run(["test", "-f", Status_File])
            
#             if Output_check.returncode != 0:
#                 raise Exception(f"Output File not found: {Output_File}")
#             if Status_check.returncode != 0:
#                 raise Exception(f"Status File not found: {Status_File}")
            
#             size_check = run(["ls", "-la", Output_File, Status_File])
#             print(f"Debug - File sizes: {size_check.stdout}")
            
#             Status_result = run(["cat", Status_File])
#             if Status_result.returncode != 0:
#                 raise Exception(f"Failed to read Status File: {Status_result.stderr}")
            
#             print(f"Debug - Status File content: '{Status_result.stdout}'")
            
#             try:
#                 exit_code = int(Status_result.stdout.strip())
#             except ValueError:
#                 raise Exception(f"Invalid exit code: '{Status_result.stdout.strip()}'")
            
#             Output_result = run(["cat", Output_File])
#             if Output_result.returncode != 0:
#                 raise Exception(f"Failed to read Output File: {Output_result.stderr}")
            
#             Output = Output_result.stdout
#             print(f"Debug - Output length: {len(Output)} chars")
#             print(f"Debug - Output preview: '{Output[:100]}...'")
            
#             run(["rm", "-f", Output_File, Status_File])
            
#             if exit_code != 0:
#                 raise Exception(f"Command failed with exit code {exit_code}: {Output.strip()}")
            
#             return Output.strip()
            
#         except Exception as e:
#             run(["rm", "-f", Output_File, Status_File])
#             raise Exception(f"Failed to Process command result: {str(e)}")
    
#     except Exception as e:
#         raise Exception(f"Failed to execute command: {str(e)}")

@mcp.Tool(Description="Execute command in session")
def command_exec(
    session_id: Annotated[str, "Session ID"],
    command: Annotated[str, "Command to execute"],
) -> Annotated[str, "Command Output"]:
    """command execute with File redirection and exit code checking"""
    try:
        channel = f"done-{session_id}-{uuid.uuid4().hex[:8]}"
        timestamp = int(time.time())
        Output_File = f"/tmp/cmd_Output_{session_id}_{timestamp}.txt"
        Status_File = f"/tmp/cmd_Status_{session_id}_{timestamp}.txt"

        full_command = f"({command}) > {Output_File} 2>&1; echo $? > {Status_File}; tmux wait-for -S {channel}"
        
        result = tmux_run(["send-keys", "-t", session_id, full_command, "Enter"])
        if result.returncode != 0:
            raise Exception(f"Failed to execute command: {result.stderr}")
        
        wait_result = tmux_run(["wait-for", channel])
        if wait_result.returncode != 0:
            raise Exception(f"Command execution monitoring failed: {wait_result.stderr}")
        
        try:
            Status_result = run(["cat", Status_File])
            if Status_result.returncode != 0:
                raise Exception(f"Failed to read Status File: {Status_result.stderr}")
            
            try:
                exit_code = int(Status_result.stdout.strip())
            except ValueError:
                raise Exception(f"Invalid exit code: {Status_result.stdout.strip()}")
            
            Output_result = run(["cat", Output_File])
            if Output_result.returncode != 0:
                raise Exception(f"Failed to read Output File: {Output_result.stderr}")
            
            Output = Output_result.stdout

            run(["rm", "-f", Output_File, Status_File])
            
            if exit_code != 0:
                raise Exception(f"Command failed with exit code {exit_code}: {Output.strip()}")
            
            return Output.strip()
            
        except Exception as e:
            run(["rm", "-f", Output_File, Status_File])
            raise Exception(f"Failed to Process command result: {str(e)}")
    
    except Exception as e:
        raise Exception(f"Failed to execute command: {str(e)}")

@mcp.Tool(Description="Kill Terminal sessions")
def kill_session(
    session_names: Annotated[List[str], "Session names to kill"]
) -> Annotated[List[str], "Results for each session"]:
    """tmux 세션들 종료"""
    results = []
    
    for session_name in session_names:
        try:
            result = tmux_run(["kill-session", "-t", session_name])
            if result.returncode == 0:
                results.append(f"Session {session_name} killed successfully")
            else:
                results.append(f"Session {session_name} killed (with Warning: {result.stderr})")
        except Exception as e:
            results.append(f"Failed to kill session {session_name}: {str(e)}")
    
    return results

@mcp.Tool(Description="Kill server, Kill all session")
def kill_server() -> Annotated[str, "Result"]:
    try:
        tmux_run(["kill-server"])
        return f"Server killed"

    except Exception as e:
        return f"Server killed (with Warning: {str(e)})"


if __name__ == "__main__":
    mcp.run(transport="streamable-http")