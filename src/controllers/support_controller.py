from __future__ import annotations

from typing import Any, Dict, List

from models.support_model import SupportModel, SupportRequest
from services.email_service import email_service


class SupportController:
    def __init__(self) -> None:
        self.model = SupportModel()

    def create_request(
        self,
        user_id: str,
        email: str,
        category: str,
        subject: str,
        message: str,
    ) -> Dict[str, Any]:
        saved = self.model.create_request(
            user_id=user_id,
            email=email,
            category=category,
            subject=subject,
            message=message,
        )
        if not saved:
            return {
                "success": False,
                "message": "Failed to save your request. Please try again later.",
            }

        email_ok = email_service.send_support_email(
            from_email=email,
            category=category,
            subject=subject,
            message=message,
        )

        if email_ok:
            msg = "Your support request has been submitted. We will contact you via email."
        else:
            msg = (
                "Your support request has been saved, but we couldn't send an email "
                "notification at this time."
            )

        return {"success": True, "message": msg}

    def list_user_requests(self, user_id: str, limit: int = 3) -> List[SupportRequest]:
        return self.model.list_user_requests(user_id, limit=limit)
