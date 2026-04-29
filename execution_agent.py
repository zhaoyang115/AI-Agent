from app.agents.base import AgentState


class RouterAgent:
    def run(self, state: AgentState) -> AgentState:
        q = state.question
        if any(k in q for k in ["帮我", "提交", "创建", "新建", "申请", "开一个"]):
            if any(k in q for k in ["工单", "请假", "采购", "购买", "VPN", "报修"]):
                state.intent = "qa_plus_action"
            else:
                state.intent = "qa"
        elif any(k in q for k in ["怎么", "如何", "流程", "制度", "政策", "是什么", "有哪些", "风险"]):
            state.intent = "qa"
        else:
            state.intent = "qa"
        state.trace.append(f"RouterAgent: intent={state.intent}")
        return state
