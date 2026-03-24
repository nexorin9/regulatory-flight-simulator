"""
Dialogue Manager
实现问题连锁生成逻辑和对话管理
"""

from datetime import datetime
from typing import Any, Optional

from models import Answer, FollowupQuestion, Question


class DialogueManager:
    """对话管理器类，维护对话历史和追问逻辑"""

    def __init__(self):
        self.conversation_history: list[dict[str, Any]] = []
        self.current_session_id: Optional[str] = None

    def add_question(self, question: Question) -> None:
        """添加问题到对话历史"""
        self.conversation_history.append({
            "type": "question",
            "question": question,
            "answer": None,
            "followups": [],
            "timestamp": datetime.now().isoformat(),
        })

    def add_answer(self, question_id: str, answer: Answer) -> bool:
        """为问题添加回答"""
        for entry in self.conversation_history:
            if entry["type"] == "question" and entry["question"].question_id == question_id:
                entry["answer"] = answer
                return True
        return False

    def add_followup(self, source_question_id: str, followup: FollowupQuestion) -> bool:
        """为问题添加追问"""
        for entry in self.conversation_history:
            if entry["type"] == "question" and entry["question"].question_id == source_question_id:
                entry["followups"].append(followup)
                return True
        return False

    def get_conversation_context(self, current_question_id: Optional[str] = None) -> str:
        """
        获取对话上下文（用于追问生成）

        Args:
            current_question_id: 当前问题编号（可选）

        Returns:
            对话上下文字符串
        """
        context_parts = []

        for entry in self.conversation_history:
            if entry["type"] != "question":
                continue

            question = entry["question"]
            answer = entry.get("answer")

            # 如果指定了当前问题，只包含之前的对话
            if current_question_id and question.question_id == current_question_id:
                break

            # 添加问题
            context_parts.append(f"Q [{question.question_id}]: {question.question_text}")

            # 如果有回答，添加回答
            if answer:
                context_parts.append(f"A: {answer.answer_text}")
                context_parts.append("")

        return "\n".join(context_parts)

    def get_followup_prompt(
        self,
        original_question: Question,
        hospital_answer: str,
    ) -> str:
        """
        获取追问提示词

        Args:
            original_question: 原始问题
            hospital_answer: 医院回答

        Returns:
            追问提示词
        """
        prompt = f"""根据回答，提出有针对性的追问。

【原始问题】
{original_question.question_text}

【医院回答】
{hospital_answer}

【追问要求】
1. 针对回答中的模糊点或矛盾点追问
2. 要求提供具体证据或数据
3. 从一个自然引出下一个相关问题
4. 以 JSON 格式输出追问列表，不超过3个

【输出格式】
[
  {{
    "question_text": "追问问题内容",
    "reason": "追问原因",
    "regulation_basis": "依据的法规/条款"
  }}
]"""

        return prompt

    def is_conversation_complete(self) -> bool:
        """判断对话是否完成"""
        # 如果有未回答的问题，对话未完成
        for entry in self.conversation_history:
            if entry["type"] == "question" and entry.get("answer") is None:
                return False
        return True

    def get_pending_questions(self) -> list[Question]:
        """获取待回答的问题列表"""
        pending = []
        for entry in self.conversation_history:
            if entry["type"] == "question" and entry.get("answer") is None:
                pending.append(entry["question"])
        return pending

    def get_all_questions(self) -> list[Question]:
        """获取所有问题列表"""
        questions = []
        for entry in self.conversation_history:
            if entry["type"] == "question":
                questions.append(entry["question"])
        return questions

    def get_all_answers(self) -> list[Answer]:
        """获取所有回答列表"""
        answers = []
        for entry in self.conversation_history:
            if entry["type"] == "question" and entry.get("answer"):
                answers.append(entry["answer"])
        return answers

    def clear_conversation(self) -> None:
        """清空对话历史"""
        self.conversation_history = []
        self.current_session_id = None

    def save_session(self, session_id: str) -> dict[str, Any]:
        """
        保存会话状态

        Args:
            session_id: 会话 ID

        Returns:
            会话状态字典
        """
        session_data = {
            "session_id": session_id,
            "conversation_history": self.conversation_history,
            "created_at": datetime.now().isoformat(),
        }
        return session_data

    def load_session(self, session_data: dict[str, Any]) -> None:
        """
        加载会话状态

        Args:
            session_data: 会话状态字典
        """
        self.conversation_history = session_data.get("conversation_history", [])
        self.current_session_id = session_data.get("session_id")


# 全局实例
dialogue_manager: DialogueManager = DialogueManager()


def next_question_prompt(
    current_question: Optional[Question] = None,
    hospital_answer: Optional[str] = None,
    conversation_context: Optional[str] = None,
) -> str:
    """
    生成追问提示（简化版）

    Args:
        current_question: 当前问题
        hospital_answer: 医院回答
        conversation_context: 对话上下文

    Returns:
        追问提示词
    """
    if current_question and hospital_answer:
        return f"""根据回答，提出有针对性的追问。

【原始问题】
{current_question.question_text}

【医院回答】
{hospital_answer}

【追问要求】
1. 针对回答中的模糊点或矛盾点追问
2. 要求提供具体证据或数据
3. 以 JSON 格式输出追问列表

【输出格式】
{{
  "followup_question": "追问问题内容",
  "reason": "追问原因"
}}"""

    if conversation_context:
        return f"""基于以下对话，提出下一个相关问题。

【对话上下文】
{conversation_context}

【追问要求】
1. 从自然引出下一个相关问题
2. 以 JSON 格式输出

【输出格式】
{{
  "question_text": "问题内容",
  "reason": "追问原因"
}}"""

    return "请继续提问"


def create_conversation_context(conversation_history: list[dict]) -> str:
    """
    创建对话上下文

    Args:
        conversation_history: 对话历史列表

    Returns:
        对话上下文字符串
    """
    context_parts = []

    for entry in conversation_history:
        if entry.get("type") == "question":
            question = entry.get("question", {})
            answer = entry.get("answer", {})

            context_parts.append(f"问题: {question.get('question_text', '')}")
            if answer:
                context_parts.append(f"回答: {answer.get('answer_text', '')}")
            context_parts.append("")

    return "\n".join(context_parts)


def check_conversation_termination(
    conversation_history: list[dict],
    max_questions: int = 20,
    max_followups_per_question: int = 3,
) -> tuple[bool, str]:
    """
    检查对话是否应该终止

    Args:
        conversation_history: 对话历史
        max_questions: 最大问题数
        max_followups_per_question: 每个问题的最大追问数

    Returns:
        (是否终止, 终止原因)
    """
    # 检查问题数量
    question_count = len([e for e in conversation_history if e.get("type") == "question"])
    if question_count >= max_questions:
        return True, f"已达到最大问题数 {max_questions}"

    # 检查是否所有问题都有回答
    for entry in conversation_history:
        if entry.get("type") == "question":
            if entry.get("answer") is None:
                return False, "有未回答的问题"

    return True, "所有问题均已回答"


class DialogueFlow:
    """对话流类，管理整个检查对话流程"""

    def __init__(self) -> None:
        self.manager = dialogue_manager
        self.question_queue: list[Question] = []
        self.answered_questions: list[Question] = []
        self.followup_queue: list[FollowupQuestion] = []

    def add_questions_to_queue(self, questions: list[Question]) -> None:
        """将问题添加到队列"""
        self.question_queue.extend(questions)
        for q in questions:
            self.manager.add_question(q)

    def get_next_question(self) -> Optional[Question]:
        """获取下一个问题"""
        if self.followup_queue:
            return self.followup_queue.pop(0)
        if self.question_queue:
            return self.question_queue.pop(0)
        return None

    def record_answer(self, answer: Answer) -> bool:
        """记录回答"""
        self.answered_questions.append(self.manager.get_all_questions()[-1])
        return self.manager.add_answer(answer.question_id, answer)

    def add_followup(self, followup: FollowupQuestion) -> None:
        """添加追问到队列"""
        self.followup_queue.append(followup)
        # 获取当前问题并添加追问
        current_question = self.manager.get_all_questions()[-1] if self.manager.get_all_questions() else None
        if current_question:
            self.manager.add_followup(current_question.question_id, followup)

    def is_complete(self) -> bool:
        """检查对话是否完成"""
        return (
            len(self.question_queue) == 0
            and len(self.followup_queue) == 0
            and len(self.manager.get_pending_questions()) == 0
        )

    def get_statistics(self) -> dict[str, Any]:
        """获取对话统计信息"""
        all_questions = self.manager.get_all_questions()
        answered = self.manager.get_all_answers()

        return {
            "total_questions": len(all_questions),
            "answered_questions": len(answered),
            "pending_questions": len(self.manager.get_pending_questions()),
            "followup_questions": len(self.followup_queue),
        }
