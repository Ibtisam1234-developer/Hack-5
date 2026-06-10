from channels.gmail_handler import GmailHandler

def send_test_email():
    gmail = GmailHandler()
    # Authenticate first to ensure we have a valid token
    # This will trigger browser authentication on the first run if token.json is missing
    gmail.authenticate()

    # Send test email
    to = "muhammadibtisamasim@gmail.com"
    subject = "Hackathon Test Email"
    body = "This is a test email sent from your Customer Success AI Agent."

    print(f"Sending test email to {to}...")
    gmail.send_email(to, subject, body)
    print("Email sent successfully!")

if __name__ == "__main__":
    send_test_email()
