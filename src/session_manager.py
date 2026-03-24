"""
Session Manager
检查会话的保存/恢复/列表管理
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from .models import HospitalData, InspectionSession


class SessionManager:
    """会话管理器类"""

    def __init__(self, sessions_dir: Optional[str] = None):
        self.sessions_dir = Path(sessions_dir or "data/sessions")
        self.sessions_dir.mkdir(parents=True, exist_ok=True)

    def save_session(self, session: InspectionSession) -> bool:
        """
        保存会话

        Args:
            session: 检查会话对象

        Returns:
            是否成功
        """
        try:
            session_file = self.sessions_dir / f"{session.session_id}.json"

            session_data = {
                "session_id": session.session_id,
                "hospital_data": session.hospital_data.model_dump()
                if hasattr(session.hospital_data, "model_dump")
                else session.hospital_data,
                "current_question_index": session.current_question_index,
                "questions": [q.model_dump() for q in session.questions],
                "answers": [a.model_dump() for a in session.answers],
                "followup_questions": [
                    (
                        f.model_dump()
                        if hasattr(f, "model_dump")
                        else f
                    )
                    for f in session.followup_questions
                ],
                "created_at": session.created_at.isoformat(),
                "last_updated": session.last_updated.isoformat(),
            }

            with open(session_file, "w", encoding="utf-8") as f:
                json.dump(session_data, f, ensure_ascii=False, indent=2)

            return True

        except Exception as e:
            print(f"保存会话失败: {e}")
            return False

    def load_session(self, session_id: str) -> Optional[InspectionSession]:
        """
        加载会话

        Args:
            session_id: 会话 ID

        Returns:
            检查会话对象，失败返回 None
        """
        try:
            session_file = self.sessions_dir / f"{session_id}.json"

            if not session_file.exists():
                return None

            with open(session_file, "r", encoding="utf-8") as f:
                session_data = json.load(f)

            # 解析数据
            hospital_data_dict = session_data.get("hospital_data", {})
            hospital_data = HospitalData(**hospital_data_dict) if hospital_data_dict else None

            questions = [
                q if isinstance(q, dict) else q.model_dump()
                for q in session_data.get("questions", [])
            ]
            answers = [
                a if isinstance(a, dict) else a.model_dump()
                for a in session_data.get("answers", [])
            ]
            followup_questions = [
                f if isinstance(f, dict) else f.model_dump()
                for f in session_data.get("followup_questions", [])
            ]

            return InspectionSession(
                session_id=session_data.get("session_id"),
                hospital_data=hospital_data,
                current_question_index=session_data.get("current_question_index", 0),
                questions=[
                    q if isinstance(q, dict) else q.model_dump()
                    for q in session_data.get("questions", [])
                ],
                answers=[
                    a if isinstance(a, dict) else a.model_dump()
                    for a in session_data.get("answers", [])
                ],
                followup_questions=followup_questions,
                created_at=datetime.fromisoformat(session_data.get("created_at")),
                last_updated=datetime.fromisoformat(session_data.get("last_updated")),
            )

        except Exception as e:
            print(f"加载会话失败: {e}")
            return None

    def delete_session(self, session_id: str) -> bool:
        """
        删除会话

        Args:
            session_id: 会话 ID

        Returns:
            是否成功
        """
        try:
            session_file = self.sessions_dir / f"{session_id}.json"

            if session_file.exists():
                session_file.unlink()

            return True

        except Exception as e:
            print(f"删除会话失败: {e}")
            return False

    def list_sessions(self) -> List[Dict[str, Any]]:
        """
        列出所有会话

        Returns:
            会话列表
        """
        sessions = []

        for session_file in self.sessions_dir.glob("*.json"):
            try:
                with open(session_file, "r", encoding="utf-8") as f:
                    session_data = json.load(f)

                sessions.append(
                    {
                        "session_id": session_data.get("session_id"),
                        "hospital_name": session_data.get("hospital_data", {})
                        .get("basic_info", {})
                        .get("hospital_name", "未知"),
                        "created_at": session_data.get("created_at"),
                        "last_updated": session_data.get("last_updated"),
                        "question_count": len(session_data.get("questions", [])),
                        "answer_count": len(session_data.get("answers", [])),
                    }
                )
            except Exception as e:
                print(f"读取会话文件失败: {e}")

        # 按最后更新时间排序
        sessions.sort(key=lambda x: x["last_updated"], reverse=True)

        return sessions

    def get_session_count(self) -> int:
        """获取会话总数"""
        return len(list(self.sessions_dir.glob("*.json")))

    def cleanup_old_sessions(self, days: int = 30) -> int:
        """
        清理过期会话

        Args:
            days: 保留天数

        Returns:
            清理的会话数量
        """
        now = datetime.now()
        cleaned = 0

        for session_file in self.sessions_dir.glob("*.json"):
            try:
                mtime = session_file.stat().st_mtime
                age_days = (now.timestamp() - mtime) / (24 * 3600)

                if age_days > days:
                    session_file.unlink()
                    cleaned += 1
            except Exception as e:
                print(f"清理会话文件失败: {e}")

        return cleaned


# 全局实例
session_manager: SessionManager = SessionManager()


def save_session_api(session: InspectionSession) -> bool:
    """保存会话（API版）"""
    return session_manager.save_session(session)


def load_session_api(session_id: str) -> Optional[InspectionSession]:
    """加载会话（API版）"""
    return session_manager.load_session(session_id)


def delete_session_api(session_id: str) -> bool:
    """删除会话（API版）"""
    return session_manager.delete_session(session_id)


def list_sessions_api() -> List[Dict[str, Any]]:
    """列出会话（API版）"""
    return session_manager.list_sessions()
