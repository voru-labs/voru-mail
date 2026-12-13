"""Create a temporary Voru Mail inbox and wait for an OTP code or magic link."""

import os
from voru_mail import VoruMail


def main() -> None:
    api_key = os.environ["VORU_MAIL_API_KEY"]
    with VoruMail(api_key) as client:
        inbox = client.inboxes.create(username="otp-demo")
        print(f"Send a verification email to: {inbox['inbox_id']}")

        result = client.inboxes.wait_for_verification(inbox["inbox_id"], timeout=60)
        if result["timed_out"]:
            print("Timed out waiting for verification email.")
            return

        print("OTP code:", result["code"])
        print("Magic link:", result["link"])
        if result["message"]:
            print("Subject:", result["message"].get("subject"))


if __name__ == "__main__":
    main()
