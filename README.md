# ollama-react-agent

一个基于 ReAct 思想的本地 Agent Demo，使用 Ollama 运行本地大模型（qwen2.5:7b），支持工具调用。

## 特点
- 本地运行，无需 OpenAI Key
- ReAct 推理循环（非 LangChain 黑盒）
- 工具系统可插拔（当前为 Mock 搜索，保证可复现）

## 项目结构
ollama-react-agent/
├─ agent/ # ReAct Agent 核心逻辑
├─ llm/ # Ollama LLM 封装
├─ tools/ # 工具系统（Mock Search）
├─ main.py # 入口
└─ requirements.txt

## 运行方式
### 安装依赖
```bash
pip install -r requirements.txt

# 运行python main.py

# 说明：当前搜索工具为 Mock，用于测试与演示 可替换为真实搜索 API 或 RAG 检索