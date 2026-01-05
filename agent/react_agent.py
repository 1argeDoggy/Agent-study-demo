import json5
import re
import time

from llm.ollama import Ollama
from tools.search import ReactTools


class ReactAgent:
    def __init__(self) -> None:
        self.tools = ReactTools()
        self.model = Ollama(model="qwen2.5:7b")
        self.system_prompt = self._build_system_prompt()

        # 避免工具结果太长导致上下文爆炸
        self.max_observation_chars = 2000

    def _build_system_prompt(self) -> str:
        tool_descriptions = []
        for tool in self.tools.toolConfig:
            tool_descriptions.append(
                f"{tool['name_for_model']}: {tool['description_for_model']}"
                f" 参数: {json5.dumps(tool['parameters'], ensure_ascii=False)}"
            )

        tool_names = [tool["name_for_model"] for tool in self.tools.toolConfig]

        prompt = f"""现在时间是 {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime())}。你是一位智能助手，可以使用以下工具来回答问题：

{chr(10).join(tool_descriptions)}

你必须严格遵循以下 ReAct 输出模板（字段名必须完全一致）：

思考：<你的分析，尽量简短>
行动：<工具名，必须是 [{', '.join(tool_names)}] 之一；如果不需要工具，写 NONE>
行动输入：<JSON，必须是一行，例如 {{"search_query":"xxx"}}；如果行动是 NONE，写 {{}}>
观察：<留空，由系统填写>

规则：
1) 行动 只能输出工具名或 NONE，不要输出其它文字或括号。
2) 行动输入 必须是严格 JSON（单行），不要用代码块，不要加解释。
3) 当你认为信息足够时，把 行动 写成 NONE，并在最后输出：
最终答案：请用结构化方式输出，至少包含以下小标题：
- 背景与现状
- 政策工具（补贴/税收/基础设施/以旧换新等）
- 影响分析（消费者/车企/行业）
- 趋势判断与不确定性
- 可执行建议（面向用户/企业/从业者）
要求：不要编造具体数字或文件编号；如果缺少权威依据，请明确说明“需要查证”。

开始！"""
        return prompt

    def _parse_action(self, text: str, verbose: bool = False) -> tuple[str, dict]:
        action_pattern = r"行动[:：]\s*([a-zA-Z0-9_/-]+|NONE)"
        action_input_pattern = r"行动输入[:：]\s*({.*?})"

        action_match = re.search(action_pattern, text, re.IGNORECASE)
        action_input_match = re.search(action_input_pattern, text, re.DOTALL)

        action = action_match.group(1).strip().lower() if action_match else ""
        action_input_str = action_input_match.group(1).strip() if action_input_match else "{}"

        try:
            action_input = json5.loads(action_input_str)
            if not isinstance(action_input, dict):
                action_input = {}
        except Exception as e:
            if verbose:
                print(f"[ReAct Agent] 行动输入 JSON 解析失败：{e} | 原文: {action_input_str}")
            action_input = {}

        return action, action_input

    def _execute_action(self, action: str, action_input: dict) -> str:
        if action == "web_search":
            q = str(action_input.get("search_query", "") or "").strip()
            if not q:
                return "缺少 search_query 参数"
            return self.tools.web_search(q)

        if action == "none":
            return ""

        return f"未知行动 '{action}'"

    def _format_response(self, response_text: str) -> str:
        if "最终答案：" in response_text:
            return response_text.split("最终答案：")[-1].strip()
        return response_text.strip()

    def run(self, query: str, max_iterations: int = 3, verbose: bool = True) -> str:
        conversation_history = []
        current_text = f"问题：{query}"

        GREEN = "\033[92m"
        RESET = "\033[0m"

        if verbose:
            print(f"{GREEN}[ReAct Agent] 开始处理问题: {query}{RESET}")

        response = ""
        for i in range(max_iterations):
            if verbose:
                print(f"{GREEN}[ReAct Agent] 第 {i + 1} 次思考...{RESET}")

            response, history = self.model.chat(
                current_text,
                conversation_history,
                self.system_prompt,
            )

            if verbose:
                print(f"{GREEN}[ReAct Agent] 模型响应:\n{response}{RESET}")

            # 模型已经给最终答案
            if "最终答案：" in response:
                return self._format_response(response)

            action, action_input = self._parse_action(response, verbose=verbose)

            if action in ("", "none"):
                return self._format_response(response)

            if verbose:
                print(f"{GREEN}[ReAct Agent] 执行行动: {action} | 参数: {action_input}{RESET}")

            observation = self._execute_action(action, action_input)

            if len(observation) > self.max_observation_chars:
                observation = observation[: self.max_observation_chars] + "\n...(截断)..."

            observation_text = f"观察：{observation}"

            if verbose:
                print(f"{GREEN}[ReAct Agent] 观察结果:\n{observation_text}{RESET}")

            current_text = f"{response}\n{observation_text}\n"
            conversation_history = history

        return self._format_response(response)