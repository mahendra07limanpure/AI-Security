# DecepticonV2 LLM Module




- **OpenAI**: GPT-4o, GPT-4o Mini, O1 Preview, O1 Mini
- **Anthropic**: Claude 3.5 Sonnet, Claude 3.5 Haiku
- **Google**: Gemini 2.0 Flash, Gemini 1.5 Pro
- **Groq**: Llama 3.1 Model들 (고속 추론)
- **Mistral AI**: Mistral Large, Mistral Small
- **xAI (Grok)**: Grok Beta
- **Perplexity**: 온라인 검색 기능이 있는 Sonar Model들
- **DeepSeek**: DeepSeek V3, DeepSeek R1 (추론 Model)
- **Azure OpenAI**: Azure 환경의 OpenAI Model들
- **Ollama**: 로컬 Model들



```bash
pip install langchain langchain-core

pip install langchain-openai        # OpenAI
pip install langchain-anthropic     # Anthropic
pip install langchain-google-genai  # Google Gemini
pip install langchain-groq          # Groq
pip install langchain-mistralai     # Mistral AI
pip install langchain-xai           # xAI (Grok)
pip install langchain-perplexity    # Perplexity
pip install langchain-deepseek      # DeepSeek
pip install langchain-ollama        # Ollama
```


`.env` 
```env
# OpenAI
OPENAI_API_KEY=sk-...

# Anthropic
ANTHROPIC_API_KEY=sk-ant-...

# Google
GOOGLE_API_KEY=AIza...

# Groq
GROQ_API_KEY=gsk_...

# Mistral AI
MISTRAL_API_KEY=...

# xAI (Grok)
XAI_API_KEY=xai-...

# Perplexity
PPLX_API_KEY=pplx-...

# DeepSeek
DEEPSEEK_API_KEY=sk-...

AZURE_OPENAI_API_KEY=...
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT_NAME=your-deployment
OPENAI_API_Version=2024-02-15-preview
```



```bash
# Windows/Mac/Linux

curl -fsSL https://ollama.ai/install.sh | sh
```


```bash
ollama serve
```


```bash
ollama pull llama3.3:70b      # Meta의 최신 Model
ollama pull deepseek-r1:7b    # DeepSeek 추론 Model
ollama pull gemma3:27b        # Google Gemma 3
ollama pull phi4:14b          # Microsoft Phi-4
ollama pull qwen3:30b         # Alibaba Qwen 3

ollama list
```


```env
OLLAMA_HOST=localhost
OLLAMA_BASE_URL=http://localhost:11434
```



```python
from src.utils.LLM import Load_LLM

# Claude 3.5 Sonnet Load
LLM = Load_LLM("claude-3-5-sonnet-latest", "anthropic")

LLM = Load_LLM("gpt-4o", "openai", temperature=0.7)

# Ollama Model Load
LLM = Load_LLM("llama3.3:70b", "ollama")

LLM = Load_LLM("deepseek-reasoner", "deepseek")

LLM = Load_LLM(
    "gpt-4o-mini", 
    "openai",
    temperature=0.5,
    max_tokens=1000
)

Response = LLM.invoke("안녕하세요! 보안 테스트에 대해 Description해주세요.")
print(Response.content)
```


```python
from src.utils.LLM import Load_LLM

LLM = Load_LLM()

Response = LLM.invoke(
    
    config={
        "configurable": {
            "Model": "claude-3-5-sonnet-latest",
            "Model_provider": "anthropic"
        }
    }
)

Response = LLM.invoke(
   
    config={
        "configurable": {
            "Model": "gpt-4o",
            "Model_provider": "openai"
        }
    }
)
```


```python
from langGraph.prebuilt import create_react_Agent
from src.utils.LLM import Load_LLM

Agent = create_react_Agent(
    Load_LLM("claude-3-5-sonnet-latest", "anthropic"),
    Tools=your_Tools,
    name="SecurityAgent"
)
```



```python
from src.utils.LLM import list_available_Models, list_available_providers

Models = list_available_Models()
for Model in Models:
    Status = "✅" if Model["api_key_available"] else "❌"
    print(f"{Status} {Model['display_name']} - {Model['Description']}")

openai_Models = list_available_Models(provider="openai")

providers = list_available_providers()
for provider in providers:
    print(f"{provider['display_name']}: {provider['Model_count']} Models")
```

### 2. Model Selection UI

```python
from src.utils.LLM.selection import (
    create_Model_selection_menu,
    get_Model_from_selection,
    Load_Model_from_config
)

menu = create_Model_selection_menu()
for item in menu:
    print(f"{item['display']}: {item['Description']}")

selection = "anthropic:claude-3-5-sonnet-latest"
Model_info = get_Model_from_selection(selection)
LLM = Load_LLM(Model_info["Model_name"], Model_info["provider"])
```


```python
from src.utils.LLM import get_ollama_info, get_installed_ollama_Models, check_ollama_connection

Status = get_ollama_info()
print(f"Connected: {Status['connected']}")
print(f"URL: {Status['url']}")
print(f"Installed Models: {Status['installed_Models']}")

connection = check_ollama_connection()
if connection["connected"]:
    print("✅ Ollama is Running")
else:
    print(f"❌ Ollama Error: {connection['Error']}")

Models = get_installed_ollama_Models()
for Model in Models:
    print(f"  • {Model}")

if "llama3.3:70b" in Models:
    LLM = Load_LLM("llama3.3:70b", "ollama")
    Response = LLM.invoke("안녕하세요! 사이버 보안에 대해 Description해주세요.")
    print(Response.content)
```

### 3. Configuration Validation

```python
from src.utils.LLM.selection import validate_Model_config

config = {
    "Model": "claude-3-5-sonnet-latest",
    "provider": "anthropic",
    "temperature": 0.0
}

result = validate_Model_config(config)
if result["valid"]:
    print("✅ Configuration이 유효합니다")
else:
    print(f"❌ Error: {result['Error']}")
    if "missing_env_var" in result:
        print(f"환경변수 Configuration 필요: {result['missing_env_var']}")
```

## CLI Tool


```bash
python src/utils/LLM/test_LLM.py

python src/utils/LLM/test_LLM.py -m "claude-3-5-sonnet-latest" -p "anthropic"

python src/utils/LLM/test_LLM.py -m "llama3.3:70b" -p "ollama"

python src/utils/LLM/test_LLM.py -m "deepseek-chat" -p "deepseek"

python src/utils/LLM/test_LLM.py -m "gpt-4o" -p "openai" --chat

python src/utils/LLM/test_LLM.py --list

python src/utils/LLM/test_LLM.py --info

python src/utils/LLM/test_LLM.py --ollama
```


```python
from src.utils.LLM import print_Model_selection_help

print_Model_selection_help()
```



```python
from src.utils.LLM1 import CLAUDE_Agent_LLM

Agent = create_react_Agent(
    CLAUDE_Agent_LLM,
    Tools=Tools
)
```


```python
from src.utils.LLM import Load_LLM

Agent = create_react_Agent(
    Load_LLM("claude-3-5-sonnet-latest", "anthropic"),
    Tools=Tools
)
```


```python
from src.utils.LLM import Load_LLM

Agent = create_react_Agent(
    Load_LLM(),  
    Tools=Tools
)

Response = Agent.invoke(
    {"Messages": [("user", "침투 테스트 계획을 세워주세요")]},
    config={
        "configurable": {
            "Model": "gpt-4o",
            "Model_provider": "openai"
        }
    }
)
```

## Configuration File

Model Configuration은 `src/utils/LLM/LLM_Models_config.json`

```python
from src.utils.LLM import LLMModelManager, LLMModelConfig, ModelProvider

Manager = LLMModelManager()
custom_Model = LLMModelConfig(
    display_name="Custom GPT-4",
    Model_name="gpt-4-custom",
    provider=ModelProvider.OPENAI,
    Description="GPT-4 Model",
    context_length=128000,
    supports_Tools=True,
    supports_streaming=True
)

Manager.add_custom_Model(custom_Model)
```



```
ValueError: API key not found for anthropic. Please set ANTHROPIC_API_KEY in your environment.
```




```
ImportError: langchain-anthropic package not installed
```


```bash
pip install langchain-anthropic
```




```
ValueError: Ollama is not Running or not accessible
```

1. Ollama : `ollama serve`
2. Ollama : https://ollama.ai/
3. Model : `ollama pull llama3.1`
4. openai: `python src/utils/LLM/test_LLM.py --ollama`

```
Model 'llama3.3:70b' not found
```


```bash
ollama pull llama3.3:70b
ollama list  
```
