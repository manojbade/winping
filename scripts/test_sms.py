from app.services.sms_service import SMSService

if __name__ == "__main__":
    to_phone = input("To phone: ")
    message = "WinPing test SMS"
    result = SMSService.send_sms(to_phone, message)
    print(result)
