import resend
resend.api_key = "re_itsYrhQR_MBz8g1xpg2REZvL7QRrHUCSZ"

FROM_EMAIL = "MEHAD Alert <alert@alarm-mehad.com>"

def send_email(to_email, subject, patient_id, probability, recipient_type="patient"):

    if recipient_type == "caregiver":
        greeting = "Dear Caregiver,"
        message = "A high seizure risk has been detected for the patient."
    else:
        greeting = "Dear User,"
        message = "A high seizure risk has been detected."

    html_content = f"""
    <!DOCTYPE html>
    <html>
      <body style="margin:0; padding:0; background-color:#f8e9ef; font-family:Arial, Helvetica, sans-serif;">
        <table width="100%" cellspacing="0" cellpadding="0" style="background-color:#f8e9ef;">
          <tr>
            <td align="center" style="padding:30px 15px;">

              <table width="600" cellspacing="0" cellpadding="0" style="background:#ffffff; border-radius:28px;">
                
                <!-- HEADER -->
                <tr>
                  <td align="center" style="background:#f8e9ef; padding:35px 20px;">
                    <div style="font-size:42px; font-weight:800; color:#f06ea9;">MEHAD</div>
                    <div style="font-size:15px; color:#8a7c85; margin-top:10px;">
                      Your Health & Wellness Companion
                    </div>
                  </td>
                </tr>

                <!-- CONTENT -->
                <tr>
                  <td align="center" style="padding:30px;">

                    <!-- STATUS -->
                    <div style="background:#f1f1f4; color:#6b6b75; padding:10px 20px; border-radius:999px; display:inline-block; margin-bottom:20px;">
                      ● Risk Detected
                    </div>

                    <!-- TEXT -->
                    <div style="font-size:16px; color:#5c5360; margin-bottom:10px;">
                      {greeting}
                    </div>

                    <div style="font-size:17px; color:#3a3140; margin-bottom:25px;">
                      {message}
                    </div>

                    <!-- RISK CARD -->
                    <div style="background:#fff5f8; border-radius:24px; padding:25px; border:1px solid #f3d7e2; margin-bottom:25px;">

                      <div style="font-size:13px; color:#a89aa5; margin-bottom:15px;">
                        CURRENT SEIZURE RISK
                      </div>

                      <div style="background:#c63d6b; color:white; padding:12px 28px; border-radius:999px; display:inline-block; font-weight:bold;">
                        High Risk
                      </div>

                    </div>

                    <!-- WARNING -->
                    <div style="background:#fdecef; border-radius:20px; padding:18px; color:#8d3154;">
                      Please take immediate action and ensure safety.
                    </div>

                    <!-- FOOTER -->
                    <div style="font-size:12px; color:#a89aa5; margin-top:25px;">
                      This alert was sent automatically by MEHAD.
                    </div>

                  </td>
                </tr>

              </table>

            </td>
          </tr>
        </table>
      </body>
    </html>
    """

    resend.Emails.send({
        "from": FROM_EMAIL,
        "to": [to_email],
        "subject": subject,
        "html": html_content
    })