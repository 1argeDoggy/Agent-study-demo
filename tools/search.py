from typing import Dict, List, Any
import textwrap


class ReactTools:
    """
    ReAct Agent 工具类（Mock 搜索版）
    - 不联网
    - 不依赖第三方 API
    """

    def __init__(self) -> None:
        self.toolConfig = self._build_tool_config()

    def _build_tool_config(self) -> List[Dict[str, Any]]:
        return [
            {
                "name_for_human": "网络搜索（模拟）",
                "name_for_model": "web_search",
                "description_for_model": "模拟的网络搜索工具，用于教学和调试（无需网络/无需 API KEY）。",
                "parameters": [
                    {
                        "name": "search_query",
                        "description": "搜索关键词或问题",
                        "required": True,
                        "schema": {"type": "string"},
                    }
                ],
            }
        ]

    def web_search(self, search_query: str) -> str:
        """模拟搜索：根据关键词返回结构化结果"""
        query = (search_query or "").strip()
        if not query:
            return "模拟搜索失败：search_query 为空"

        if ("新能源" in query) or ("电动车" in query) or ("新能源汽车" in query) or ("补贴" in query):
            return textwrap.dedent("""
            1. 补贴政策整体趋势：从“直接购车补贴”转向“结构性支持”
               近年来各地和各部门的支持方式更强调：
               - 购置税减免/优惠（阶段性延续或调整）
               - 充电基础设施建设与补贴
               - “以旧换新”、汽车消费券等促消费政策
               - 对关键技术与产业链（电池、材料、充电）支持

            2. 为什么补贴方式变化？
               - 产业成熟度提高：直接补贴逐步退坡，避免长期依赖
               - 财政可持续：从“撒补贴”转向“精准支持”
               - 引导高质量发展：鼓励技术升级、提高安全与能效门槛

            3. 对消费者的影响（常见）
               - 购车成本：直接补贴减少，但税费优惠/地方活动可能抵消部分
               - 购车时机：往往与政策窗口期、地方促销周期有关
               - 车型选择：政策更偏向高能效、合规安全、技术成熟的产品

            4. 对车企与行业的影响（常见）
               - 竞争重心：从“补贴驱动”转为“产品力/成本/渠道/服务”驱动
               - 价格战：促消费政策叠加市场竞争，可能放大价格波动
               - 技术迭代：快充、高压平台、电池安全、智能化成为重点
            """).strip()

        # 通用兜底
        return textwrap.dedent(f"""
        模拟搜索结果（关键词：{query}）：

        1. 结果摘要一：这是模拟数据，用于测试 Agent 的“行动-观察-迭代”闭环。
        2. 结果摘要二：真实项目可替换为真实搜索 API 或 RAG 检索。
        3. 结果摘要三：当前工具无需联网，保证可复现运行。
        """).strip()

    def get_available_tools(self) -> List[str]:
        return [tool["name_for_model"] for tool in self.toolConfig]
