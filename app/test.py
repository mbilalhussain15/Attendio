import google.oauth2.service_account
import google.auth.transport.requests
import google.auth.exceptions

try:
    credentials = google.oauth2.service_account.Credentials.from_service_account_file(
        "service-account.json",
        scopes=["https://www.googleapis.com/auth/firebase.messaging"]
    )
    
    request = google.auth.transport.requests.Request()
    credentials.refresh(request)
    
    print("Token        :", credentials.token)
    print("Token valid  :", credentials.valid)
    print("Token expired:", credentials.expired)
    print("Expiry       :", credentials.expiry)
    
except google.auth.exceptions.TransportError as e:
    print("❌ Network error during token refresh:", str(e))
    
except google.auth.exceptions.RefreshError as e:
    print("❌ Refresh error — service account rejected:", str(e))
    
except Exception as e:
    print("❌ Unexpected error:", type(e).__name__, str(e))