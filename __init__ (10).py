import json
import re
from datetime import datetime
from app.db.database import get_conn


class ExecutionService:
    """Mock enterprise action executor.

    In production, replace these methods with real integrations:
    Jira, ServiceNow, Feishu, DingTalk, OA, ERP, GitLab, CI/CD, etc.
    """

    def execute(self, user: dict, question: str) -> dict | None:
        q = question.strip()
        action_type = self.detect_action(q)
        if not action_type:
            return None

        if action_type == "it_ticket":
            result = self._create_it_ticket(user, q)
        elif action_type == "leave_request":
            result = self._create_leave_request(user, q)
        elif action_type == "purchase_request":
            result = self._create_purchase_request(user, q)
        else:
            result = {"message": "未知动作，未执行"}

        conn = get_conn()
        try:
            conn.execute(
                "INSERT INTO executions(user_id, action_type, payload, status, result) VALUES (?, ?, ?, ?, ?)",
                (user["id"], action_type, json.dumps({"question": q}, ensure_ascii=False), "success", json.dumps(result, ensure_ascii=False)),
            )
            conn.commit()
        finally:
            conn.close()

        return {"action_type": action_type, "status": "success", "result": result}

    def detect_action(self, question: str) -> str | None:
        if any(k in question for k in ["工单", "报修", "无法连接", "VPN", "账号异常"]):
            if any(k in question for k in ["创建", "提交", "帮我", "开一个", "新建"]):
                return "it_ticket"
        if any(k in question for k in ["请假", "年假", "调休", "病假"]):
            if any(k in question for k in ["提交", "申请", "帮我"]):
                return "leave_request"
        if any(k in question for k in ["采购", "购买", "申请电脑", "申请设备"]):
            if any(k in question for k in ["提交", "申请", "帮我", "创建"]):
                return "purchase_request"
        return None

    def _create_it_ticket(self, user: dict, question: str) -> dict:
        priority = "high" if any(k in question for k in ["高", "紧急", "严重", "high"]) else "normal"
        title = self._extract_after(question, ["标题是", "标题：", "title:"]) or question[:40]
        return {
            "ticket_id": f"IT-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "requester": user["name"],
            "department": user["department"],
            "title": title,
            "priority": priority,
            "next_step": "IT 支持团队将在 SLA 时间内处理。",
        }

    def _create_leave_request(self, user: dict, question: str) -> dict:
        date_match = re.findall(r"\d{1,2}\s*月\s*\d{1,2}\s*日", question)
        reason = self._extract_after(question, ["原因是", "理由是", "因为"]) or "未填写"
        return {
            "request_id": f"LEAVE-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "requester": user["name"],
            "dates": date_match or ["待 HR 确认"],
            "reason": reason,
            "status": "submitted",
            "next_step": "已提交给直属上级审批。",
        }

    def _create_purchase_request(self, user: dict, question: str) -> dict:
        item = self._extract_after(question, ["购买", "采购", "申请"]) or question[:40]
        return {
            "request_id": f"PO-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "requester": user["name"],
            "item": item,
            "status": "submitted",
            "next_step": "已提交采购初审。",
        }

    def _extract_after(self, text: str, markers: list[str]) -> str | None:
        for m in markers:
            if m in text:
                return text.split(m, 1)[1].strip(" ，。:：")[:80]
        return None
