from __future__ import annotations

from app.config import settings


class SMSService:
    @staticmethod
    def send_sms(to_phone: str, message: str) -> dict:
        # Bypass SMS in development
        if settings.DEBUG and settings.BYPASS_SMS:
            print(f"[DEV BYPASS] Would send SMS to {to_phone}: {message}")
            return {"success": True, "sid": "dev-bypass-12345"}

        provider = settings.SMS_PROVIDER.lower()

        if provider == "twilio":
            if not settings.TWILIO_ACCOUNT_SID or not settings.TWILIO_AUTH_TOKEN or not settings.TWILIO_PHONE_NUMBER:
                return {"success": False, "error": "Twilio not configured"}
            try:
                from twilio.rest import Client

                client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
                msg = client.messages.create(
                    body=message,
                    from_=settings.TWILIO_PHONE_NUMBER,
                    to=to_phone,
                )
                return {"success": True, "sid": msg.sid}
            except Exception as exc:
                return {"success": False, "error": str(exc)}

        if provider == "telnyx":
            if not settings.TELNYX_API_KEY or not settings.TELNYX_PHONE_NUMBER:
                return {"success": False, "error": "Telnyx not configured"}
            try:
                import telnyx

                client = telnyx.Telnyx(api_key=settings.TELNYX_API_KEY)
                response = client.messages.send(
                    from_=settings.TELNYX_PHONE_NUMBER,
                    to=to_phone,
                    text=message,
                )
                message_id = None
                if getattr(response, "data", None) is not None:
                    message_id = response.data.id
                return {"success": True, "sid": message_id}
            except Exception as exc:
                return {"success": False, "error": str(exc)}

        return {"success": False, "error": f"Unsupported SMS provider: {provider}"}
