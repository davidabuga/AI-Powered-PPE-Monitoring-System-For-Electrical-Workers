from flask import Flask, request, jsonify
import base64
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Attachment, FileContent, FileName, FileType, Disposition

app = Flask(__name__)

# ✅ Email settings
FROM_EMAIL = 'abugadavidoh@gmail.com'  # Verified sender in SendGrid
TO_EMAIL = 'abugadavidoh@gmail.com'    # Recipient
SENDGRID_API_KEY = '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'

@app.route('/send-email', methods=['POST'])
def send_email():
    try:
        data = request.get_json(force=True)  # Parse JSON request
        print("\n📩 Received request:", data)  # Debug print

        present = data.get("present", "").strip()
        missing = data.get("missing", "").strip()
        image_base64 = data.get("image", "")

        # ✅ Only send "PPE Violation Alert" if something is missing
        if missing:
            subject = "⚠️ PPE Violation Alert"
            body = "A PPE is missing."
        else:
            subject = "✅ PPE Compliance Report"
            body = ""
            if present:
                body += f"PPE Detected: {present}"

        # ✅ If an image is provided, attach it
        attachment = None
        if image_base64:
            decoded = base64.b64decode(image_base64)
            attachment = Attachment(
                FileContent(base64.b64encode(decoded).decode()),
                FileName("ppe_image.jpg"),
                FileType("image/jpeg"),
                Disposition("attachment")
            )

        # ✅ Create and send email
        message = Mail(
            from_email=FROM_EMAIL,
            to_emails=TO_EMAIL,
            subject=subject,
            plain_text_content=body
        )
        if attachment:
            message.attachment = attachment

        sg = SendGridAPIClient(SENDGRID_API_KEY)
        response = sg.send(message)

        print(f"✅ Email sent! Status code: {response.status_code}")
        return jsonify({"status": "success"}), 200

    except Exception as e:
        print("❌ Email error:", e)
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("🚀 Starting PPE Mail Server...")
    app.run(host='0.0.0.0', port=5000, debug=True)
