import base64
import os
from dotenv import load_dotenv

load_dotenv()

# Variables to encode
vars_to_encode = [
    "GEMINI_API_KEY",
    "SUPABASE_URL",
    "SUPABASE_SERVICE_ROLE_KEY",
    "WHATSAPP_ACCESS_TOKEN",
    "WHATSAPP_BUSINESS_ACCOUNT_ID",
    "WHATSAPP_PHONE_NUMBER_ID",
    "WHATSAPP_WEBHOOK_VERIFY_TOKEN",
    "GOOGLE_CLIENT_ID",
    "GOOGLE_CLIENT_SECRET"
]

yaml_content = """
apiVersion: v1
kind: Secret
metadata:
  name: fte-secrets
  namespace: customer-success-fte
type: Opaque
data:
"""

for var in vars_to_encode:
    val = os.getenv(var, "")
    encoded = base64.b64encode(val.encode()).decode()
    yaml_content += f"  {var}: {encoded}\n"

with open("k8s/secrets.yaml", "w") as f:
    f.write(yaml_content)

print("k8s/secrets.yaml created successfully!")
