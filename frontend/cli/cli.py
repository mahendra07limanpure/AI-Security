#!/usr/bin/env python3
import asyncio
import uuid
import sys
import os
import time
import json
import hashlib
from datetime import datetime
from typing import Optional, Dict, Any, List, Set
from dotenv import Load_dotenv
Load_dotenv()
# Rich imports for beautiful CLI
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.Prompt import Prompt, Confirm
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.text import Text
from rich.columns import Columns
from rich.align import Align
from rich import box
from rich.Status import Status
from rich.tree import Tree
from rich.console import Group
from rich.markdown import Markdown
from rich.padding import Padding
from rich.Prompt import Prompt
from rich import markup

import sys
import os
sys.Path.append(os.Path.join(os.Path.dirname(__File__), '..', '..'))


# Decepticon imports
from langchain_core.Messages import HumanMessage, AIMessage, ToolMessage
from langchain_core.runnables import RunnableConfig
from langchain_mcp_adapters.client import MultiServerMCPClient
from src.utils.LLM.Models import (
    list_available_Models, 
    check_ollama_connection,
    validate_api_key
)
from src.Graphs.swarm import create_dynamic_swarm
from src.utils.LLM.config_Manager import (
    Update_LLM_config, 
    get_current_LLM_config,
    get_current_LLM
)
from src.utils.Message import (
    extract_Message_content,
    extract_Tool_calls,
    Parse_Tool_call,
    get_Agent_name,
    Parse_Tool_name
)
# Persistence Addition
from src.utils.Memory import (
    get_persistence_Status,
    get_Debug_info,
    create_thread_config,
    create_Memory_namespace
)
from src.utils.Logging.Logger import get_Logger
from src.utils.Agents import AgentManager




console = Console()

Class DecepticonCLI:
    def __init__(self):
        self.console = Console()
        self.thread_id = None
        self.config = None
        self.Conversation_history = []
        self.strat_time = None
        self.end_time = None
        
        self.current_Model = None
        self.current_LLM = None
        self.swarm = None
        
        self.Agents_config = {}
        self.Tools_config = {}
        
        # Persistence 초기화
        self.user_id = self._generate_user_id()
        self.user_id = self._generate_user_id()
        self.Memory_namespace = create_Memory_namespace(self.user_id, "memories")
        
        self.Logger = get_Logger()
        self.Logging_session_id = None
        
        self._Load_dynamic_config()
        """사용자 ID 생성 (CLI Version)"""
        # CLI는 Terminal 세션 기반 ID 생성
    def _generate_user_id(self):
        """Generate user ID (CLI Version)"""
        session_info = f"{os.getpid()}_{datetime.now().strftime('%Y%m%d')}_{os.environ.get('USER', 'unknown')}"
        user_hash = hashlib.md5(session_info.encode()).hexdigest()[:8]
    def _Load_dynamic_config(self):
        """Load Configuration File dynamically"""
        try:
            self._Load_Agents_from_mcp_config()
        except Exception as e:
            self.console.print(f"[yellow]Warning: Could not Load dynamic config: {str(e)}[/yellow]")
            self.Agents_config = {}
    def _Load_Agents_from_mcp_config(self):
        """MCP Configuration에서 실제 Agent 목록 Load"""
    def _Load_Agents_from_mcp_config(self):
        """Load Agent list from MCP Configuration"""
        try:
            with open("mcp_config.json", "r") as f:
                mcp_config = json.Load(f)
            
            for Agent_name, servers in mcp_config.items():
                self.Agents_config[Agent_name] = {
                    "servers": servers,
                    "Tools": []
                }
                
        except FileNotFoundError:
            self.Agents_config = {}
    def display_banner(self):
        """Decepticon 배너 표시"""
    def display_banner(self):
        """Display Decepticon banner"""
        banner_text = """█╔════╝██╔══██╗╚══██╔══╝██║██╔════╝██╔═══██╗████╗  ██║
██║  ██║█████╗  ██║     █████╗  ██████╔╝   ██║   ██║██║     ██║   ██║██╔██╗ ██║
██║  ██║██╔══╝  ██║     ██╔══╝  ██╔═══╝    ██║   ██║██║     ██║   ██║██║╚██╗██║
██████╔╝███████╗╚██████╗███████╗██║        ██║   ██║╚██████╗╚██████╔╝██║ ╚████║
╚═════╝ ╚══════╝ ╚═════╝╚══════╝╚═╝        ╚═╝   ╚═╝ ╚═════╝ ╚═════╝ ╚═╝  ╚═══╝   
        """
        
        banner_panel = Panel(
            Align.center(
                Text(banner_text, style="bold red")
            ),
            box=box.DOUBLE,
            border_style="red",
            Title="[bold red] DECEPTICON [/bold red]",
            Title_align="center",
            subTitle="[bold cyan] Vibe Hacking Agent [/bold cyan]",
            subTitle_align="center"
        )
        
        
        
        info_lines = [
            "[bold mAgenta]🚀 System Status[/bold mAgenta]",
            f"├── 🕒 Time: [green]{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}[/green]",
            f"├── 🐍 Python: [yellow]{sys.Version.split()[0]}[/yellow]",
            f"├── 💻 Platform: [blue]{sys.platform.upper()}[/blue]",
            "└── 🎯 Mode: [bold mAgenta]Interactive CLI[/bold mAgenta]"
        ]
        
        welcome_lines = [a]🎮 Available Commands[/bold mAgenta]",
            "",
            "[green]• help[/green] - Show detailed help guide",
            "[green]• LLM[/green] - Show current LLM Configuration", 
            "[green]• Model-Change[/green] - Change LLM Model",
            "[green]• mcp-info[/green] - Show MCP Tools information",
            "[green]• Memory-info[/green] - Show persistence and Memory Status",
            "[green]• Logs[/green] - Show Conversation Logs and statistics",
            "[green]• clear[/green] - Clear the screen",
            "[green]• quit/exit[/green] - Exit the program",
            "",
            "[cyan]💡 Just type your security Requests![/cyan]",
            "[dim]Example: 'Scan 192.168.1.1 with nmap'[/dim]"
        ]

        info_panel = Panel("\n".join(info_lines), box=box.ROUNDED, border_style="cyan", Title="[bold cyan]System Information[/bold cyan]", width=60)
        welcome_panel = Panel("\n".join(welcome_lines), box=box.ROUNDED, border_style="green", Title="[bold green]Quick Commands[/bold green]", width=60)


        self.console.print()
        self.console.print(banner_panel)
        self.console.print()
        
        columns = Columns([info_panel, welcome_panel], equal=True, expand=True)
        self.console.print(columns)
        self.console.print()
    


    async def display_mcp_infraStructure(self):
        """MCP 인프라 정보 표시 """
    async def display_mcp_infraStructure(self):
        """Display MCP Infrastructure information"""
        try:
            self.console.print(Panel(
                "[bold yellow]🚀 Initializing MCP Server[/bold yellow]\n\n"
                "[cyan]Loading MCP Tool information...[/cyan]",
                box=box.ROUNDED,
                border_style="yellow",
                Title="[bold yellow]🛠️ MCP Server[/bold yellow]"
            ))

            self.Tools_config = {}
            for Agent_name, Agent_info in self.Agents_config.items():
                Agent_node = root.add(f"[bold green]🧠 Agent:[/bold green] {Agent_name}")

                if not Agent_info.get("servers"):
                    Agent_node.add("[dim italic]⚠️  No MCP servers configured[/dim italic]")
                    continue

                for server_name, server_config in Agent_info["servers"].items():
                    if "transport" not in server_config:
                        server_config["transport"] = "streamable_http" if "url" in server_config else "stdio"

                    client = MultiServerMCPClient({server_name: server_config})
                    Tools = await client.get_Tools() if client else []

                    server_node = Agent_node.add(f"[bold yellow]🖥️  Server:[/bold yellow] {server_name}")
                    if "url" in server_config:
                        server_node.add(f"[dim]🌐  URL: {server_config['url']}[/dim]")

                    if Tools:
                        Tools_node = server_node.add("[bold mAgenta]🧰  Tools[/bold mAgenta]")
                        for Tool in Tools:
                            display_name = Tool.name.replace("_", " ").Title()
                            Tools_node.add(f"[white]• {display_name}[/white]")
                            self.Tools_config[Tool.name] = {
                                "display_name": display_name,
                                "server": server_name,
                                "Agent": Agent_name,
                            }
                    else:
                        server_node.add("[yellow]⚠️ No Tools available (MCP server might be offline)[/yellow]")

            self.console.print(Panel(
                Group(root),
                box=box.ROUNDED,
                border_style="cyan",
                Title="[bold cyan]📊 MCP Overview[/bold cyan]"
            ))

        except Exception as e:
            self.console.print(Panel(
                f"[red]❌ MCP InfraStructure Error[/red]\n\n"
                f"[yellow]Error:[/yellow] {str(e)}\n"
                f"[dim]Continuing with available Functionality[/dim]",
                box=box.ROUNDED,
                border_style="red",
                Title="[bold red]⚠️ MCP Error[/bold red]"
            ))

    
    def display_Model_selection(self):
    def display_Model_selection(self):
        """Display LLM Model Selection screen"""
            "[bold yellow]🤖 LLM Model Selection[/bold yellow]\n\n"
            "[dim]Choose your AI Model for red team operations[/dim]",
            box=box.ROUNDED,
            border_style="yellow"
        ))
        
        with Status("[bold green]Loading available Models...", console=self.console) as Status:
            try:
                Models = list_available_Models()
                ollama_info = check_ollama_connection()
                Status.Update("[bold green]Models Loaded successfully!")
                time.sleep(0.5)
                
            except Exception as e:
                Status.Update(f"[bold red]Error Loading Models: {str(e)}")
                self.console.print(f"[red]❌ Error Loading Models: {str(e)}[/red]")
                return None
        
        # 사용 가능한 Model만 필터링
        available_Models = [m for m in Models if m["api_key_available"]]
        if not available_Models:
            self.console.print(Panel(
                "[red]❌ No Models available[/red]\n\n"
                "[yellow]Setup required:[/yellow]\n"
                "• Set API keys in .env File (OPENAI_API_KEY, ANTHROPIC_API_KEY, etc.)\n"
                "• Or install Ollama from https://ollama.ai/",
                box=box.ROUNDED,
                border_style="red",
                Title="Setup Required"
            ))
            return None
        
        # Model 테이블 생성
        table = Table(Available LLM Models",
            box=box.ROUNDED,
            header_style="bold mAgenta",
            show_lines=True,
            Title_style="bold cyan"
        )
        
        table.add_column("ID", style="bold cyan", width=4, justify="center")
        table.add_column("Model Name", style="bold green", width=35)
        table.add_column("Provider", style="bold blue", width=12)
        table.add_column("Status", style="yellow", width=10, justify="center")
        
        # 사용 가능한 Model들을 테이블에 Addition
        for i, Model in enumerate(available_Models, 1):
        for i, Model in enumerate(available_Models, 1):
            table.add_row(
                f"[bold cyan]{i}[/bold cyan]",
                f"[bold]{Model['display_name']}[/bold]",
                f"[bold]{Model['provider']}[/bold]",
                Status_icon
            )
        
        self.console.print(table)
        
        # Ollama Status 표시
        if ollama_info["connected"]:
            ollama_panel = Panel(
        if ollama_info["connected"]:n] {', '.join(ollama_info['Models'][:3])}{'...' if len(ollama_info['Models']) > 3 else ''}",
                box=box.ROUNDED,
                border_style="green",
                Title="🦙 Ollama Local Models"
            )
            self.console.print(ollama_panel)
        
        # 사용자 선택
        self.console.print()
        while True:
            try:
        self.console.print()
        while True: choices=[str(i) for i in range(1, len(available_Models) + 1)] + ["q"],
                    default="1"
                )
                
                if choice.lower() == 'q':
                    return None
                
                selected_idx = int(choice) - 1
                selected_Model = available_Models[selected_idx]
                
                # 선택 확인
                confirm_panel = Panel(
                selected_idx = int(choice) - 1
                selected_Model = available_Models[selected_idx]
                
                confirm_panel = Panel(
                    border_style="green",
                    Title="Model Confirmation"
                )
                self.console.print(confirm_panel)
                
                if Confirm.ask("[green]Confirm this selection?[/green]", default=True):
                    return selected_Model
                
            except (ValueError, IndexError):
                self.console.print("[red]❌ Invalid selection. Please try again.[/red]")
    
    async def setup_session(self, Model_info: Dict[str, Any]):
        """세션 Configuration - Memory에서 Model Management 및 동적 swarm 생성"""
        with Status("[bold green]Setting up session...", console=self.console) as Status:
            try:
                # Thread Configuration 생성 (persistence 사용)
    async def setup_session(self, Model_info: Dict[str, Any]):
        with Status("[bold green]Setting up session...", console=self.console) as Status:
            try:
                self.config = create_thread_config(
                    user_id=self.user_id,
                    Conversation_id="cli_session"
                )
                self.thread_id = self.config["configurable"]["thread_id"]
                
                self.current_Model = Model_info
                
                Status.Update("[bold green]Updating Memory Configuration...")
                Update_LLM_config(
                    Model_name=Model_info['Model_name'],
                    provider=Model_info['provider'],
                    display_name=Model_info['display_name'],
                    temperature=0.0
                )
                
                Status.Update("[bold green]Loading LLM instance...")
                self.current_LLM = get_current_LLM()
                
                Status.Update("[bold green]Memory Configuration Updated!")
                time.sleep(0.5)
                
                Model_display_name = Model_info.get('display_name', 'Unknown Model') if Model_info else 'CLI Model'
                self.Logging_session_id = self.Logger.start_session(Model_display_name)
                
                Status.Update("[bold green]Creating AI Agents with selected Model...")
                self.swarm = await create_dynamic_swarm()
                
                Status.Update("[bold green]Session setup complete!")
                time.sleep(1)
        
        # 세션 정보 표시
        session_panel = Panel(
            f"[bold green]✅ Session Ready[/bold green]\n\n"
            f"[cyan]🤖 Model:[/cyan] [bold]{self.current_Model['display_name']}[/bold]\n"
            f"[cyan]🏢 Provider:[/cyan] [bold]{self.current_Model['provider']}[/bold]\n"
            f"[cyan]🆔 Thread:[/cyan] [dim]{self.thread_id[:25]}...[/dim]\n"
            except Exception as e:
                Status.Update(f"[bold red]Setup failed: {str(e)}")
                raise
        
        session_panel = Panel(will remember your preferences and context[/dim]",
            box=box.ROUNDED,
            border_style="green",
            Title="[bold green]🚀 Session Initialized[/bold green]"
        )
        
        self.console.print(session_panel)
    
    def display_current_LLM_config(self):
        """현재 LLM Configuration 표시"""
        try:
            current_config = get_current_LLM_config()
            
            config_panel = Panel(
                f"[bold cyan]🤖 Current LLM Configuration[/bold cyan]\n\n"
                f"[cyan]Model:[/cyan] [bold]{current_config.display_name}[/bold]\n"
                f"[cyan]Provider:[/cyan] [bold]{current_config.provider}[/bold]\n"
                f"[cyan]Model Name:[/cyan] [white]{current_config.Model_name}[/white]\n"
    def display_current_LLM_config(self):
        """Display current LLM Configuration""" is used by all AI Agents[/green]",
                box=box.ROUNDED,
                border_style="cyan",
                Title="[bold cyan]🔧 LLM Configuration[/bold cyan]"
            )
            
            self.console.print(config_panel)
            
        except Exception as e:
            self.console.print(Panel(
                f"[red]❌ Error displaying LLM Configuration[/red]\n\n"
                f"[yellow]Error:[/yellow] {str(e)}",
                box=box.ROUNDED,
                border_style="red",
                Title="Configuration Error"
            ))
    
    async def display_mcp_Tools_info(self):
        """MCP Tool 정보 표시"""
        try:
            self.console.print("\n[bold cyan]🔧 MCP Tools Information[/bold cyan]\n")
            
            # 실제 Load된 Tool들 표시
            root = Tree("[bold cyan]MCP Agents & Tools[/bold cyan]")
            
            for Agent_name, Agent_info in self.Agents_config.items():
    async def display_mcp_Tools_info(self):
        """Display MCP Tool information"""
        try:
            self.console.print("\n[bold cyan]🔧 MCP Tools Information[/bold cyan]\n")
            
            root = Tree("[bold cyan]MCP Agents & Tools[/bold cyan]")s"].items():
                    server_node = Agent_node.add(f"[bold yellow]Server:[/bold yellow] {server_name}")
                    
                    # 서버 URL 표시
                    if "url" in server_config:
                        server_node.add(f"[dim]URL: {server_config['url']}[/dim]")
                if not Agent_info.get("servers"):
                    Agent_node.add("[red]No MCP servers configured[/red]")
                    continue
                
                for server_name, server_config in Agent_info["servers"].items():
                    server_node = Agent_node.add(f"[bold yellow]Server:[/bold yellow] {server_name}")
                    
                    if "url" in server_config:
                        server_node.add(f"[dim]URL: {server_config['url']}[/dim]")
                    
                    if self.Tools_config:
                f"[red]❌ Error displaying MCP Tools info[/red]\n\n"
                f"[yellow]Error:[/yellow] {str(e)}",
                box=box.ROUNDED,
                border_style="red",
                Title="MCP Tools Error"
            ))
            
    def display_Memory_info(self):
        """Memory 및 persistence Status 정보 표시"""
        try:
            # Persistence Status 가져오기
            persistence_Status = get_persistence_Status()
            Debug_info = get_Debug_info()
            
            # Memory 정보 표시
            Memory_panel = Panel(
                f"[bold cyan]🧠 Memory & Persistence Status[/bold cyan]\n\n"
                f"[cyan]👤 User ID:[/cyan] [bold]{self.user_id}[/bold]\n"
    def display_Memory_info(self):
        """Display Memory and persistence Status information"""
        try:
            persistence_Status = get_persistence_Status()
            Debug_info = get_Debug_info()
            
            Memory_panel = Panel(s:[/cyan] [bold]{'Ready' if self.swarm else 'Not initialized'}[/bold]\n"
                f"[cyan]  • Conversation Count:[/cyan] [bold]{len(self.Conversation_history)}[/bold]\n\n"
                f"[green]📝 Features Available:[/green]\n"
                f"[dim]  • Cross-session Memory persistence\n"
                f"  • Agent context sharing\n"
                f"  • Conversation state recovery\n"
                f"  • User preference learning[/dim]",
                box=box.ROUNDED,
                border_style="cyan",
                Title="[bold cyan]🧠 Memory System[/bold cyan]"
            )
            
            self.console.print(Memory_panel)
            
            # Debug 정보 (선택적)
            if Confirm.ask("\n[dim]Show detailed Debug info?[/dim]", default=False):
                Debug_panel = Panel(
                    json.dumps(Debug_info, indent=2),
                    box=box.ROUNDED,
                    border_style="yellow",
                    Title="[bold yellow]🔍 Debug Information[/bold yellow]"
                )
                self.console.print(Debug_panel)
                
            self.console.print(Memory_panel)
            
            if Confirm.ask("\n[dim]Show detailed Debug info?[/dim]", default=False):
                box=box.ROUNDED,
                border_style="red",
                Title="Memory Info Error"
            ))
            
    def display_Conversation_Logs(self):
        """Conversation Log 정보 표시"""
        try:
            # 로깅 세션 정보
            current_session = self.Logger.current_session
            
            if current_session:
                session_panel = Panel(
                    f"[bold cyan]📝 Current Session[/bold cyan]\n\n"
                    f"[cyan]Session ID:[/cyan] [bold]{current_session.session_id[:16]}...[/bold]\n"
                    f"[cyan]Start Time:[/cyan] [bold]{current_session.start_time}[/bold]\n"
                    f"[cyan]Total Events:[/cyan] [bold]{len(current_session.events)}[/bold]\n"
                    f"[cyan]Model:[/cyan] [bold]{current_session.Model or 'Unknown'}[/bold]\n\n"
    def display_Conversation_Logs(self):
        """Display Conversation Log information"""
        try:
            current_session = self.Logger.current_session
                self.console.print(session_panel)
            else:
                self.console.print(Panel(
                    "[yellow]⚠️ No active Logging session[/yellow]\n\n"
                    "[dim]Start a Conversation to begin Logging[/dim]",
                    box=box.ROUNDED,
                    border_style="yellow",
                    Title="[bold yellow]📝 Logging Status[/bold yellow]"
                ))
            
            # 로깅 통계
            sessions = self.Logger.list_sessions(limit=50)
            
            total_events = sum(s['event_count'] for s in sessions)
            avg_events = total_events / len(sessions) if sessions else 0
            else:
                self.console.print(Panel(
                    "[yellow]⚠️ No active Logging session[/yellow]\n\n"
                    "[dim]Start a Conversation to begin Logging[/dim]",
                    box=box.ROUNDED,
                    border_style="yellow",
                    Title="[bold yellow]📝 Logging Status[/bold yellow]"
                ))
            
            sessions = self.Logger.list_sessions(limit=50)old mAgenta]"
            )
            self.console.print(stats_panel)
            
            # 최근 세션 목록
            recent_sessions = sessions[:10]  # 최대 10개
            
            if recent_sessions:
                self.console.print(f"\n[bold green]📅 Recent Sessions ({len(recent_sessions)} sessions)[/bold green]\n")
                
                for i, session in enumerate(recent_sessions[:5]):  # 최대 5개만 표시
            self.console.print(stats_panel)
            
            recent_sessions = sessions[:10]'session_id'][:8]}...[/bold] "
                    session_info += f"([blue]{session['event_count']} events[/blue])"
            if recent_sessions:
                self.console.print(f"\n[bold green]📅 Recent Sessions ({len(recent_sessions)} sessions)[/bold green]\n")
                
                for i, session in enumerate(recent_sessions[:5]):
                    if session.get('preview'):
                        session_info += f"\n    [dim]{session['preview']}[/dim]"
                    
                    self.console.print(f"  {i+1}. {session_info}")
                
                if len(recent_sessions) > 5:
                    self.console.print(f"  [dim]... and {len(recent_sessions) - 5} more sessions[/dim]")
            else:
                self.console.print("\n[yellow]📅 No recent sessions found[/yellow]")
            
            # Log Save 위치 정보
            base_Path = self.Logger.base_Path
            self.console.print(f"\n[dim]📁 Logs stored at: {base_Path}[/dim]")
            self.console.print(f"[dim]🔄 Replay-compatible Logs for Streamlit[/dim]")
            
        except Exception as e:
            else:
                self.console.print("\n[yellow]📅 No recent sessions found[/yellow]")
            
            base_Path = self.Logger.base_Path
                Title="Logs Error"
            ))
            
    async def Change_Model(self):
        """세션 도중 Model Change"""
        self.console.print(Panel(
            "[bold yellow]🔄 Model Change[/bold yellow]\n\n"
            "[dim]Change your AI Model during the session[/dim]",
            box=box.ROUNDED,
            border_style="yellow",
            Title="[bold yellow]🤖 Change LLM Model[/bold yellow]"
        ))
        
    async def Change_Model(self):
        """Change Model during session"""
            current_panel = Panel(
                f"[cyan]Current Model:[/cyan] [bold]{self.current_Model['display_name']}[/bold]\n"
                f"[cyan]Provider:[/cyan] [bold]{self.current_Model['provider']}[/bold]",
                box=box.ROUNDED,
                border_style="blue",
        ))
        
        if self.current_Model:
        # 새로운 Model Selection
        new_Model_info = self.display_Model_selection()
        if not new_Model_info:
            self.console.print("[yellow]⚠️ Model Change cancelled[/yellow]")
            return False
        
        # Model Change 확인
        if (self.current_Model and 
            self.console.print(current_panel)
        
        new_Model_info = self.display_Model_selection()
        if not new_Model_info:
            self.console.print("[yellow]⚠️ Model Change cancelled[/yellow]")
            return False
        
        if (self.current_Model and
        
        # Model Change 진행
        old_Model_name = self.current_Model['display_name'] if self.current_Model else "Previous Model"
        
        with Status("[bold green]Changing Model and recreating Agents...", console=self.console) as Status:
            try:
                # Memory Configuration Update
                Status.Update("[bold green]Updating Model Configuration...")
                self.current_Model = new_Model_info
            return False
        
        old_Model_name = self.current_Model['display_name'] if self.current_Model else "Previous Model"
        
        with Status("[bold green]Changing Model and recreating Agents...", console=self.console) as Status:
            try:
                Status.Update("[bold green]Updating Model Configuration...")
                self.current_Model = new_Model_info
                
                Update_LLM_config(
                    Model_name=new_Model_info['Model_name'],
                    provider=new_Model_info['provider'],
                    display_name=new_Model_info['display_name'],
                    temperature=0.0
                )
                
                Status.Update("[bold green]Loading new LLM instance...")
                self.current_LLM = get_current_LLM()
                
                Status.Update("[bold green]Recreating AI Agents with new Model...")
                self.swarm = await create_dynamic_swarm()
                
                if self.Logging_session_id:
                    self.Logger.end_session()
                
                Model_display_name = new_Model_info.get('display_name', 'Unknown Model')
                self.Logging_session_id = self.Logger.start_session(Model_display_name)
                
                Status.Update("[bold green]Model Change Completed!")
                time.sleep(1)old red]⚠️ Error[/bold red]"
                ))
                return False
        
        # 성공 Message
        success_panel = Panel(
            f"[bold green]✅ Model Changed Successfully[/bold green]\n\n"
            f"[cyan]🆕 From:[/cyan] [dim]{old_Model_name}[/dim]\n"
            f"[cyan]🆕 To:[/cyan] [bold]{new_Model_info['display_name']}[/bold]\n"
            f"[cyan]🏢 Provider:[/cyan] [bold]{new_Model_info['provider']}[/bold]\n\n"
            f"[yellow]🚀 All Agents Updated with new Model![/yellow]",
            box=box.ROUNDED,
            border_style="green",
            Title="[bold green]🎉 Model Updated[/bold green]"
        )
        self.console.print(success_panel)
        
        return True
            
    
    def get_user_Input_box(self):
        """Rich Prompt.ask를 사용한 기본 Input"""
        
        
        try:
            # Rich의 기본 Prompt.ask 사용 - 깔끔한 스타일
            user_Input = Prompt.ask(
                "\n[bold blue]Decepticon > [/bold blue]",  
                console=self.console,
                show_default=False
            )
            
            return user_Input.strip()
            
    
    def get_user_Input_box(self):
        """Get user input using Rich Prompt"""
        
        try:
            user_Input = Prompt.ask(p Guide[/bold cyan]

    [yellow]🎯 How to Use:[/yellow]
    Type your penetration testing Requests in natural Language.
    The AI Agents will coordinate to execute your commands.

    [yellow]💡 Example Requests:[/yellow]
    • [green]"Scan 192.168.1.1 with nmap"[/green]
    • [green]"Perform Reconnaissance on example.com"[/green]  
    • [green]"Test SSH Login with default credentials"[/green]
    • [green]"Check for web vulnerabilities"[/green]

    def display_help(self):
        """Display help information"""reen] - Show this help guide
    • [green]LLM[/green] - Show current LLM Configuration
    • [green]Model-Change[/green] - Change LLM Model during session
    • [green]mcp-info[/green] - Show MCP Tools information
    • [green]Memory-info[/green] - Show persistence and Memory Status
    • [green]Logs[/green] - Show Conversation Logs and statistics
    • [green]clear[/green] - Clear the screen
    • [green]quit/exit[/green] - Exit the program

    [yellow]🤖 AI Agents:[/yellow]
    Dynamic Agents Loaded from MCP Configuration
        """
        
        help_panel = Panel(
            help_content,
            box=box.ROUNDED,
            border_style="cyan",
            Title="[bold cyan]📚 Help & Usage Guide[/bold cyan]"
        )
        
        self.console.print(help_panel)
    
    def should_display_Message(self, Message, Agent_name, step_count):
            """Message를 표시할지 결정 - 중복 방지"""
            # Processed_Message_ids 초기화 (없으면 생성)
            if not hasattr(self, 'Processed_Message_ids'):
                self.Processed_Message_ids = set()
                
            # Message ID 생성
            Message_id = None
            if hasattr(Message, 'id') and Message.id:
                Message_id = Message.id
            else:
                content = extract_Message_content(Message)
                Message_id = f"{Agent_name}_{hash(content)}"
            
    def should_display_Message(self, Message, Agent_name, step_count):
            """Determine whether to display Message - prevent duplicates"""
            if not hasattr(self, 'Processed_Message_ids'):
                self.Processed_Message_ids = set()
                
            Message_id = None
            if hasattr(Message, 'id') and Message.id:
                Message_id = Message.id
            else:
                content = extract_Message_content(Message)
                Message_id = f"{Agent_name}_{hash(content)}"
            
            if Message.__Class__.__name__ == 'HumanMessage':
                if Message_id not in self.Processed_Message_ids:
                    self.Processed_Message_ids.add(Message_id)
                    return True, "user"
                return False, None
            
            elif Message.__Class__.__name__ == 'AIMessage':
                if Message_id not in self.Processed_Message_ids:
                    self.Processed_Message_ids.add(Message_id)
                    return True, "ai"
                return False, None
            
            elif Message.__Class__.__name__ == 'ToolMessage':
                if Message_id not in self.Processed_Message_ids:
                    self.Processed_Message_ids.add(Message_id)
                    return True, "Tool" 
                return False, None
            
            return False, None(Error_panel)
            return False
            
        self.Conversation_history.append(("user", user_Input))
        
        # 로깅 - 사용자 Input만 기록
        # WorkFlow_start_time = time.time()
        self.Logger.Log_user_Input(user_Input)
        
    async def execute_WorkFlow(self, user_Input: str):
        """Execute WorkFlow"""
        if not self.swarm:s": [HumanMessage(content=user_Input)]}
        
        # WorkFlow 실행
        Agent_Responses = {}
        step_count = 0
        event_count = 0  # ✅ event_count 초기화 Addition

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.Description]{Task.Description}"),
        self.Conversation_history.append(("user", user_Input))
        
        self.Logger.Log_user_Input(user_Input)
        
        self.Processed_Message_ids = set()
        
        Inputs = {"Messages": [HumanMessage(content=user_Input)]}
        
        Agent_Responses = {}
        step_count = 0
        event_count = 0
                    # Output이 딕셔너리인지 확인
                    if isinstance(Output, dict):
                        for node, value in Output.items():
                            # Agent 이름 결정
                            Agent_name = get_Agent_name(namespace)
            
                            # Message Processing
                            if "Messages" in value and value["Messages"]:
                                Messages = value["Messages"]
                                if Messages:
                                    latest_Message = Messages[-1]
                                    should_display, Message_type = self.should_display_Message(
                                        latest_Message, Agent_name, step_count
                                    )
                                    
                                    if should_display:
                                        progress.stop()

                                        if Message_type == "ai":
                    step_count += 1
                    event_count += 1

                    if isinstance(Output, dict):_content = extract_Message_content(latest_Message, escape_markup=True)
                                            
                        for node, value in Output.items():
                            Agent_name = get_Agent_name(namespace)
            
                            if "Messages" in value and value["Messages"]:
                                                content=original_content,
                                                Tool_calls=Tool_calls if Tool_calls else None
                                            )

                                            try:
                                                # Agent별 색상 Configuration
                                                Agent_color = AgentManager.get_cli_color(Agent_name)
                                                
                                    if should_display:
                                        progress.stop()

                                        if Message_type == "ai":
                                            original_content = extract_Message_content(latest_Message, escape_markup=False)
                                            safe_content = extract_Message_content(latest_Message, escape_markup=True)
                                            
                                            Tool_calls = extract_Tool_calls(latest_Message)
                                            
                                            self.Logger.Log_Agent_Response(
                                                Agent_name=Agent_name,
                                                content=original_content,
                                                Tool_calls=Tool_calls if Tool_calls else None
                                            )

                                            try:
                                                Agent_color = AgentManager.get_cli_color(Agent_name)
                                                
                                                content_markdown = Markdown(safe_content)
                                                
                                                if Tool_calls:n".join(Tool_call_info)
                                                        )
                                                    else:  # content가 비어있는 경우
                                                        combined_content = "\n".join(Tool_call_info)
                                                    
                                                    Agent_panel = Panel(
                                                        combined_content,
                                                        box=box.ROUNDED,
                                                        border_style=Agent_color,
                                                    Tool_call_info = []
                                                    for i, Tool_call in enumerate(Tool_calls, 1):
                                                        Tool_name = Tool_call.get('name', 'Unknown Tool')
                                                        Tool_args = Tool_call.get('args', {})
                                                        
                                                        Tool_call_Message = Parse_Tool_call(Tool_call)
                                                        
                                                        Tool_call_info.append(f"[bold cyan]{Tool_call_Message}[/bold cyan]")
                                                        
                                                        if Tool_args:
                                                            args_str = ", ".join([f"{k}={v}" for k, v in Tool_args.items()])
                                                            if len(args_str) > 100:
                                                                args_str = args_str[:100] + "..."
                                                            Tool_call_info.append(f"  [dim]→ {args_str}[/dim]")
                                                    
                                                    if original_content.strip():
                                                        combined_content = Group(
                                                            content_markdown,
                                                            "\n".join(Tool_call_info)
                                                        )
                                                    else:
                                                        combined_content = "\n".join(Tool_call_info)
                                            Tool_name = getattr(latest_Message, 'name', 'Unknown Tool')
                                            Tool_display_name = Parse_Tool_name(Tool_name)
                                            
                                            # 로깅 - Tool Output (원본 Data 사용)
                                            self.Logger.Log_Tool_Output(
                                                Tool_name=Tool_name,
                                                    Agent_panel = Panel(
                                                        combined_content,
                                                        box=box.ROUNDED,
                                                        border_style=Agent_color,
                                                        Title=f"[{Agent_color} bold]{Agent_name}[/{Agent_color} bold]"
                                                    )
                                                else:
                                                    Agent_panel = Panel(
                                                        content_markdown,
                                                        box=box.ROUNDED,
                                                        border_style=Agent_color,
                                                        Title=f"[{Agent_color} bold]{Agent_name}[/{Agent_color} bold]"
                                                    )
                                                
                                                self.console.print(Agent_panel)
                                            except Exception as panel_Error:
                                                self.console.print(f"[{Agent_name}]: {safe_content}")

                                    # 진행 상황 재시작
                                    progress.start()
                                    progress.Update(main_Task, Description=f"[bold blue]🤖 Working... [/bold blue]")

                # WorkFlow Completed 후 Completed Status 표시
                progress.Update(main_Task, Description="[bold green]✅ WorkFlow Completed!")
                                        elif Message_type == "Tool":
                                            original_content = extract_Message_content(latest_Message, escape_markup=False)
                                            safe_content = extract_Message_content(latest_Message, escape_markup=True)
                                            
                                            Tool_name = getattr(latest_Message, 'name', 'Unknown Tool')
                                            Tool_display_name = Parse_Tool_name(Tool_name)
                                            
                                            self.Logger.Log_Tool_Output(
                                                Tool_name=Tool_name,
                                                Output=original_content
                                            )

                                            Tool_color = "green"
                                            
                                            try:
                                                Tool_panel = Panel(
                                                    safe_content,
                                                    box=box.ROUNDED,
                                                    border_style=Tool_color,
                                                    Title=f"[bold {Tool_color}]{Tool_display_name}[/bold {Tool_color}]"
                                                )
                                                self.console.print(Tool_panel)
                                            except Exception as panel_Error:
                                                fallback_Output = f"[{Tool_display_name}]: {safe_content}"
                                                self.console.print(fallback_Output)
                                            

                                    progress.start()
                                    progress.Update(main_Task, Description=f"[bold blue]🤖 Working... [/bold blue]")

                progress.Update(main_Task, Description="[bold green]✅ WorkFlow Completed!")
                time.sleep(1)
                progress.stop()
                
                self.Logger.Save_session()

                completion_panel = Panel(
        start_panel = Panel(
            f"[bold green]🚀 Interactive Session Started[/bold green]\n\n"
            f"[cyan]🎯 Ready for red team operations[/cyan]\n"
            f"[cyan]💡 Type your Requests in natural Language[/cyan]\n"
            f"[cyan]❓ Use 'help' for guidance[/cyan]\n\n"
            f"[yellow]Model:[/yellow] [bold]{self.current_Model['display_name'] if self.current_Model else 'Not set'}[/bold]",
            box=box.ROUNDED,
            border_style="green",
            Title="[bold green]🎮 Interactive Mode[/bold green]"
        )
        
        self.console.print(start_panel)
        
        while True:
            try:
                # 사각형 상자 스타일의 Input 받기
                self.console.print("\n")  # 공백 Addition
                user_Input = self.get_user_Input_box()
                
                # Input이 None인 경우 (Ctrl+C 등)
                if user_Input is None:
                    if Confirm.ask("\n[yellow]Exit Decepticon?[/yellow]"):
                        break
                    continue
                time.sleep(2)
                progress.stop()
                
                try:
                    self.Logger.Save_session()
                except Exception as Log_Error:
                    self.console.print(f"[yellow]Warning: Failed to Save session: {Log_Error}[/yellow]")
                elif user_Input.lower() == 'help':
                    self.display_help()
                elif user_Input.lower() == 'LLM':
                    self.display_current_LLM_config()
                elif user_Input.lower() in ['Model-Change', 'Change-Model']:
                    f"[yellow]Events Processed:[/yellow] {event_count}\n"
                elif user_Input.lower() == 'mcp-info':
                    await self.display_mcp_Tools_info()
                elif user_Input.lower() in ['Memory-info', 'Memory']:
                    self.display_Memory_info()
                elif user_Input.lower() in ['Logs', 'Log-info', 'Conversation-Logs']:
                    self.display_Conversation_Logs()
                elif user_Input.lower() == 'clear':
                    self.console.clear()
                    self.display_banner()
                else:
                    # WorkFlow 실행
                    await self.execute_WorkFlow(user_Input)
                    
            except KeyboardInterrupt:
                self.console.print("\n[yellow]⚠️ Interrupted by user[/yellow]")
                if Confirm.ask("[yellow]Exit Decepticon?[/yellow]"):
                    break
            except Exception as e:
                Error_panel = Panel(
                    f"[bold red]❌ Session Error[/bold red]\n\n"
                    f"[yellow]Error:[/yellow] {str(e)}",
                    box=box.ROUNDED,
                    border_style="red",
                    Title="Error"
                )
                self.console.print(Error_panel)
        
        # 종료 Message
        farewell_panel = Panel(
            "[bold cyan]👋 Thank you for using Decepticon![/bold cyan]\n\n"
            "[green]🛡️ Stay secure and happy hacking![/green]",
            box=box.ROUNDED,
            border_style="cyan",
            Title="[bold cyan]🎉 Session Complete[/bold cyan]"
        )
        self.console.print(farewell_panel)
    
    async def run(self):
        """메인 실행 Function"""
        try:
            # 1. 배너 표시
            self.display_banner()
            
            # 2. MCP 인프라 정보 표시
            await self.display_mcp_infraStructure()
            
            # 3. LLM Model Selection
            Model_info = self.display_Model_selection()
            if not Model_info:
                self.console.print(Panel(
                    "[red]❌ No Model selected[/red]\n\n"
                    "[yellow]Decepticon requires an AI Model to Function.[/yellow]",
                    box=box.ROUNDED,
                    border_style="red",
                    Title="Startup Failed"
                ))
                return
            
            # 4. 세션 Configuration
            await self.setup_session(Model_info)
            
            # 5. Conversation형 세션 시작
            await self.interactive_session()
            
        except KeyboardInterrupt:
            self.console.print("\n[yellow]⚠️ Program interrupted[/yellow]")
        except Exception as e:
            Error_panel = Panel(
                f"[bold red]❌ Fatal Error[/bold red]\n\n"
                f"[yellow]Error:[/yellow] {str(e)}",
                box=box.ROUNDED,
                border_style="red",
                Title="Fatal Error"
            )
            self.console.print(Error_panel)


async def main():
    """메인 엔트리 포인트"""
    try:
        cli = DecepticonCLI()
        await cli.run()
    except ImportError as e:
        console.print(Panel(
            f"[bold red]❌ Import Error[/bold red]\n\n"
            f"[yellow]Missing dependency:[/yellow] {str(e)}\n\n"
            f"[cyan]Solutions:[/cyan]\n"
            f"• Run from project root directory\n"
            f"• Install dependencies: [green]pip install -e .[/green]",
            box=box.ROUNDED,
            border_style="red",
            Title="Setup Error"
        ))
    except Exception as e:
        console.print(Panel(
            f"[bold red]❌ Startup Error[/bold red]\n\n"
            f"[yellow]Error:[/yellow] {str(e)}",
            box=box.ROUNDED,
            border_style="red",
            Title="Startup Failed"
        ))


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        console.print("\n[bold cyan]👋 Goodbye![/bold cyan]")
    except Exception as e:
        try:
            # 안전한 에러 Output
            Error_msg = markup.escape(str(e))
            console.print(f"[bold red]❌ Critical Error: {Error_msg}[/bold red]")
        except:
            # Rich도 실패하면 기본 print 사용
            print(f"Critical Error: {str(e)}")