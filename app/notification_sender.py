import json
import requests
import google.auth.transport.requests
import google.oauth2.service_account


def notifications(device_token: str, title: str, body: str, data: dict = None, devices_type=1):
    try:
        scopes = ["https://www.googleapis.com/auth/firebase.messaging"]
        service_account_key = "service-account.json"

        # ✅ Step 1: Load credentials
        credentials = google.oauth2.service_account.Credentials.from_service_account_file(
            service_account_key,
            scopes=scopes
        )
        print("✅ Service Account Email:", credentials.service_account_email)
        print("✅ Project ID:", credentials.project_id)
        print("Project ID    :", credentials.project_id)
        print("Client Email  :", credentials.service_account_email)
        print("Token valid   :", credentials.valid)
        print("Token expired :", credentials.expired)

        # ✅ Step 2: Refresh to get access token
        auth_request = google.auth.transport.requests.Request()
        credentials.refresh(auth_request)

        access_token = credentials.token
        project_id = credentials.project_id

        print("✅ Access Token (first 20 chars):", access_token[:20] if access_token else "❌ NONE — token is empty!")

        if not access_token:
            print("❌ Token refresh failed — check service account permissions")
            return 500, "Token is None"

        url = f"https://fcm.googleapis.com/v1/projects/{project_id}/messages:send"
        print("✅ FCM URL:", url)

        if data is None:
            data = {}

        safe_data = {k: str(v) for k, v in data.items()}

        message = {
            "message": {
                "token": device_token,
                "notification": {
                    "title": title.strip(),
                    "body": body.strip()
                },
                "data": safe_data
            }
        }

        if devices_type != 1:
            message["message"]["apns"] = {
                "headers": {
                    "apns-priority": "10",
                    "apns-push-type": "alert"
                },
                "payload": {
                    "aps": {
                        "alert": {
                            "title": title.strip(),
                            "body": body.strip()
                        },
                        "sound": "default",
                        "badge": 1
                    }
                }
            }

        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json; charset=UTF-8"
        }

        print("✅ Sending request...")
        print("📦 Payload:", json.dumps(message, indent=2))

        response = requests.post(url, headers=headers, json=message, timeout=10)

        print("📨 Response Status:", response.status_code)
        print("📨 Response Body:", response.text)

        if response.status_code == 200:
            resp_json = response.json()
            message_name = resp_json.get("name", "")
            message_id = message_name.split("/")[-1]
            print("✅ Notification Sent:", message_id)
            return 200, message_id

        print("❌ Notification Failed:", response.text)
        return response.status_code, response.text

    except FileNotFoundError:
        print("❌ service-account.json not found — check the file path")
        return 500, "service-account.json not found"

    except Exception as e:
        print("❌ Exception:", str(e))
        return 500, str(e)
    

notifications('cQpoAfsxkU0hmkaLIp66Un:APA91bHnD6MDVVMCOjXi0YsLsCN2MfA2Td7Y4Z6EH_2PCt106UXAEdP_SjyVzO9kEwa3mBv5ytM96_83eiZs8S4VBWe0ljgFA0xQt1fLfQPFcwDEVs5vLIk','test','test',{},2)