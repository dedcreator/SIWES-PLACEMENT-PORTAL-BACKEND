import logging
from django.core.mail import EmailMultiAlternatives
from django.conf import settings
from django.utils import timezone
from .models import NotificationPreference

logger = logging.getLogger(__name__)

def should_send_email(user, preference_key):
    """Check if the user has enabled email notifications for a specific event."""
    if not user or not user.email:
        return False
    try:
        pref, _ = NotificationPreference.objects.get_or_create(user=user)
        return getattr(pref, preference_key, True)
    except Exception as e:
        logger.warning(f"Failed to check notification preference for {user.username}: {e}")
        return True


def render_register_email(
    eyebrow: str,
    title: str,
    recipient_name: str,
    body_paragraphs: list,
    meta_table: list = None,
    stamp_text: str = None,
    stamp_color: str = "#172554",
    cta_text: str = None,
    cta_url: str = None,
    footer_note: str = None
) -> str:
    """
    Renders a paper-ledger aesthetic HTML email for the SIWES Placement Register.
    """
    frontend_url = getattr(settings, 'FRONTEND_URL', 'http://localhost:3000')
    date_str = timezone.now().strftime("%d %b %Y, %H:%M UTC").upper()

    # Build meta table HTML if provided
    meta_html = ""
    if meta_table:
        rows_html = ""
        for row in meta_table:
            label, val = row[0], row[1]
            rows_html += f"""
            <tr>
              <td style="padding: 10px 14px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px; text-transform: uppercase; letter-spacing: 0.12em; color: rgba(23,42,77,0.55); border-bottom: 1px solid rgba(23,42,77,0.10); width: 35%;">{label}</td>
              <td style="padding: 10px 14px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; color: #172554; font-weight: 600; border-bottom: 1px solid rgba(23,42,77,0.10);">{val}</td>
            </tr>
            """
        meta_html = f"""
        <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin: 24px 0; border: 1px solid rgba(23,42,77,0.18); border-collapse: collapse; background-color: #FFFFFF;">
          {rows_html}
        </table>
        """

    # Build Stamp HTML
    stamp_html = ""
    if stamp_text:
        stamp_html = f"""
        <div style="margin: 20px 0 10px 0; text-align: left;">
          <span style="display: inline-block; padding: 6px 14px; border: 1.5px solid {stamp_color}; color: {stamp_color}; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px; font-weight: 700; letter-spacing: 0.18em; text-transform: uppercase; transform: rotate(-1deg); background: rgba(23,42,77,0.02);">
            {stamp_text}
          </span>
        </div>
        """

    # Build CTA Button HTML
    cta_html = ""
    if cta_text and cta_url:
        full_cta_url = cta_url if cta_url.startswith('http') else f"{frontend_url.rstrip('/')}/{cta_url.lstrip('/')}"
        cta_html = f"""
        <div style="margin: 32px 0 16px 0; text-align: left;">
          <a href="{full_cta_url}" style="display: inline-block; padding: 12px 28px; background-color: #172554; color: #FFFFFF; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; font-weight: 600; letter-spacing: 0.15em; text-transform: uppercase; text-decoration: none; border: 1px solid #172554;">
            {cta_text} &rarr;
          </a>
        </div>
        """

    # Build paragraphs
    paragraphs_html = ""
    for p in body_paragraphs:
        paragraphs_html += f"""
        <p style="margin: 0 0 16px 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; font-size: 15px; line-height: 1.65; color: #1e3a8a;">
          {p}
        </p>
        """

    settings_link = f"{frontend_url.rstrip('/')}/dashboard/settings"

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
</head>
<body style="margin: 0; padding: 0; background-color: #FBF9F3; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; color: #172554; -webkit-font-smoothing: antialiased;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background-color: #FBF9F3; padding: 40px 16px;">
    <tr>
      <td align="center">
        <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width: 600px; background-color: #FFFFFF; border: 1px solid rgba(23,42,77,0.18); border-collapse: collapse; text-align: left;">
          
          <!-- Letterhead Header -->
          <tr>
            <td style="padding: 32px 36px 24px 36px; border-bottom: 2px solid #1e3a8a; background-color: #FFFFFF;">
              <table role="presentation" width="100%" cellpadding="0" cellspacing="0">
                <tr>
                  <td>
                    <p style="margin: 0 0 6px 0; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 10px; letter-spacing: 0.22em; text-transform: uppercase; color: rgba(23,42,77,0.60);">
                      {eyebrow}
                    </p>
                    <h1 style="margin: 0; font-family: Georgia, 'Times New Roman', serif; font-size: 26px; line-height: 1.25; color: #172554; font-weight: 700; letter-spacing: -0.01em;">
                      {title}
                    </h1>
                  </td>
                  <td align="right" valign="bottom" style="font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px; color: rgba(23,42,77,0.50); white-space: nowrap;">
                    {date_str}
                  </td>
                </tr>
              </table>
            </td>
          </tr>

          <!-- Main Body -->
          <tr>
            <td style="padding: 32px 36px 28px 36px; background-color: #FFFFFF;">
              <p style="margin: 0 0 18px 0; font-family: Georgia, 'Times New Roman', serif; font-size: 17px; color: #172554; font-weight: 600;">
                Dear {recipient_name},
              </p>
              
              {paragraphs_html}
              
              {stamp_html}
              
              {meta_html}
              
              {cta_html}

              {f'<p style="margin: 24px 0 0 0; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px; color: rgba(23,42,77,0.55); line-height: 1.5;">{footer_note}</p>' if footer_note else ''}
            </td>
          </tr>

          <!-- Official Sign-off and Ledger Footer -->
          <tr>
            <td style="padding: 24px 36px; background-color: #FBF9F3; border-top: 1px dashed rgba(23,42,77,0.20);">
              <table role="presentation" width="100%" cellpadding="0" cellspacing="0">
                <tr>
                  <td>
                    <p style="margin: 0 0 4px 0; font-family: Georgia, 'Times New Roman', serif; font-size: 13px; color: #172554; font-weight: 600;">
                      SIWES Placement Directorate
                    </p>
                    <p style="margin: 0; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 10px; letter-spacing: 0.08em; text-transform: uppercase; color: rgba(23,42,77,0.50);">
                      Official Industrial Training &amp; Placement Registry
                    </p>
                  </td>
                  <td align="right" valign="middle">
                    <a href="{settings_link}" style="font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 10px; letter-spacing: 0.08em; text-transform: uppercase; color: rgba(23,42,77,0.60); text-decoration: underline;">
                      Email Preferences
                    </a>
                  </td>
                </tr>
              </table>
            </td>
          </tr>

        </table>
      </td>
    </tr>
  </table>
</body>
</html>
"""
    return html


def send_dispatch_email(
    subject: str,
    recipient_email: str,
    recipient_name: str,
    eyebrow: str,
    title: str,
    body_paragraphs: list,
    meta_table: list = None,
    stamp_text: str = None,
    stamp_color: str = "#172554",
    cta_text: str = None,
    cta_url: str = None,
    footer_note: str = None,
    preference_key: str = None,
    user = None
):
    """
    Sends a dual HTML / Plain-Text email checking user notification preferences first.
    """
    if preference_key and user:
        if not should_send_email(user, preference_key):
            logger.info(f"Suppressed email '{subject}' to {user.username} based on notification settings ({preference_key}=False).")
            return False

    html_content = render_register_email(
        eyebrow=eyebrow,
        title=title,
        recipient_name=recipient_name,
        body_paragraphs=body_paragraphs,
        meta_table=meta_table,
        stamp_text=stamp_text,
        stamp_color=stamp_color,
        cta_text=cta_text,
        cta_url=cta_url,
        footer_note=footer_note
    )

    # Build plain text equivalent
    plain_text = f"{eyebrow}\n{title}\n\nDear {recipient_name},\n\n"
    for p in body_paragraphs:
        plain_text += f"{p}\n\n"
    if stamp_text:
        plain_text += f"STATUS: [{stamp_text}]\n\n"
    if meta_table:
        plain_text += "DETAILS:\n"
        for label, val in meta_table:
            plain_text += f"• {label}: {val}\n"
        plain_text += "\n"
    if cta_text and cta_url:
        frontend_url = getattr(settings, 'FRONTEND_URL', 'http://localhost:3000')
        full_url = cta_url if cta_url.startswith('http') else f"{frontend_url.rstrip('/')}/{cta_url.lstrip('/')}"
        plain_text += f"{cta_text}: {full_url}\n\n"
    plain_text += "---\nSIWES Placement Directorate\nOfficial Industrial Training & Placement Registry"

    from_email = settings.DEFAULT_FROM_EMAIL
    try:
        msg = EmailMultiAlternatives(
            subject=f"[SIWES Register] {subject}",
            body=plain_text,
            from_email=from_email,
            to=[recipient_email]
        )
        msg.attach_alternative(html_content, "text/html")
        msg.send(fail_silently=False)
        logger.info(f"Dispatched email '{subject}' to {recipient_email}")
        return True
    except Exception as e:
        logger.error(f"Failed to send email to {recipient_email}: {e}")
        return False


# ==============================================================================
# Domain-Specific Notification Handlers
# ==============================================================================

def send_welcome_email(user):
    """Dispatches welcome confirmation on account creation."""
    role_title = user.role.capitalize()
    paragraphs = [
        f"Your registration as a <strong>{role_title}</strong> in the SIWES Placement Register has been verified.",
        "You may now sign in to your dashboard to manage placement opportunities, submit and review applications, log weekly training reports, and maintain official correspondence."
    ]
    meta = [
        ("Account Username", user.username),
        ("Assigned Role", role_title),
        ("Registered Email", user.email or "N/A"),
    ]
    send_dispatch_email(
        subject=f"Welcome to the Placement Register ({user.username})",
        recipient_email=user.email,
        recipient_name=user.get_full_name() or user.username,
        eyebrow="account registration",
        title="Personnel File Enrolled",
        body_paragraphs=paragraphs,
        meta_table=meta,
        stamp_text="RECORD CREATED",
        stamp_color="#1e3a8a",
        cta_text="Access Dashboard",
        cta_url="/dashboard",
        footer_note="Keep your credentials secure. If you did not create this account, contact the coordinator immediately."
    )


def send_application_submitted_notifications(application):
    """
    Notifies the Company that a new application was received,
    and sends confirmation to the Student.
    """
    student_user = application.student.user
    company_user = application.placement.company.user
    placement = application.placement
    company = placement.company

    # 1. Notify Company
    if company_user and company_user.email:
        comp_meta = [
            ("Applicant", student_user.get_full_name() or student_user.username),
            ("Matric No", application.student.matric_no),
            ("Department", application.student.department),
            ("Position", placement.title),
            ("Date Lodged", application.date_applied.strftime("%d %b %Y, %H:%M")),
        ]
        send_dispatch_email(
            subject=f"New Application Lodged: {student_user.get_full_name()} ({placement.title})",
            recipient_email=company_user.email,
            recipient_name=company.company_name,
            eyebrow="placement register • new filing",
            title="Candidate Application Received",
            body_paragraphs=[
                f"A new student application has been lodged for your open placement <strong>{placement.title}</strong>.",
                "Review the applicant's credentials, cover letter, and resume directly in the register to advance their application."
            ],
            meta_table=comp_meta,
            stamp_text="PENDING REVIEW",
            stamp_color="#b45309",
            cta_text="Review Candidate File",
            cta_url="/dashboard/applications",
            preference_key="email_application_updates",
            user=company_user
        )

    # 2. Confirm to Student
    if student_user and student_user.email:
        student_meta = [
            ("Company", company.company_name),
            ("Placement Title", placement.title),
            ("Location", f"{placement.location}, {placement.state}"),
            ("Duration", f"{placement.duration_months} months"),
            ("Status", "Pending Review"),
        ]
        send_dispatch_email(
            subject=f"Application Filed: {placement.title} at {company.company_name}",
            recipient_email=student_user.email,
            recipient_name=student_user.get_full_name() or student_user.username,
            eyebrow="application acknowledgment",
            title="Application Formally Lodged",
            body_paragraphs=[
                f"Your application for the position of <strong>{placement.title}</strong> at <strong>{company.company_name}</strong> has been logged in the official register.",
                "You will receive automatic notifications as the employer reviews your file and schedules subsequent stages."
            ],
            meta_table=student_meta,
            stamp_text="LODGED",
            stamp_color="#1e3a8a",
            cta_text="Track Application",
            cta_url="/dashboard/applications",
            preference_key="email_application_updates",
            user=student_user
        )


def send_application_status_update_notification(application, old_status, new_status, notes=""):
    """
    Sends email to Student when status changes (Under Review, Shortlisted, Approved, Rejected, Withdrawn).
    """
    student_user = application.student.user
    if not student_user or not student_user.email:
        return

    company = application.placement.company
    placement = application.placement

    status_labels = {
        'under_review': ('UNDER REVIEW', '#1d4ed8', 'Your application is now under active review by the placement team.'),
        'shortlisted': ('SHORTLISTED', '#166534', 'Congratulations! Your profile has been shortlisted for this placement.'),
        'interview': ('INTERVIEW STAGE', '#1d4ed8', 'You have been selected for an interview stage. Review the details below.'),
        'approved': ('APPROVED & PLACED', '#172554', 'Congratulations! Your SIWES industrial placement has been officially approved.'),
        'rejected': ('NOT SELECTED', '#991b1b', 'The employer has concluded review for this position and selected other candidates.'),
        'withdrawn': ('WITHDRAWN', '#172554', 'Your application for this placement has been formally marked as withdrawn.'),
    }

    stamp_text, stamp_color, desc = status_labels.get(
        new_status,
        (new_status.upper(), '#172554', f'Status updated to {new_status.replace("_", " ")}.')
    )

    paragraphs = [
        f"Your application status for <strong>{placement.title}</strong> at <strong>{company.company_name}</strong> has been updated.",
        desc
    ]

    if notes:
        paragraphs.append(f"<strong>Remarks:</strong> <em>{notes}</em>")

    meta = [
        ("Placement Position", placement.title),
        ("Employer", company.company_name),
        ("Previous Status", old_status.replace('_', ' ').title()),
        ("Current Status", new_status.replace('_', ' ').title()),
        ("Update Timestamp", timezone.now().strftime("%d %b %Y, %H:%M")),
    ]

    if new_status == 'approved':
        paragraphs.append("Your training logbook and progress tracking register have now been initialized. Log in to access your placement dashboard.")

    send_dispatch_email(
        subject=f"Status Update: {placement.title} - {stamp_text}",
        recipient_email=student_user.email,
        recipient_name=student_user.get_full_name() or student_user.username,
        eyebrow="status modification register",
        title="Application Status Updated",
        body_paragraphs=paragraphs,
        meta_table=meta,
        stamp_text=stamp_text,
        stamp_color=stamp_color,
        cta_text="View Application Log",
        cta_url="/dashboard/applications",
        preference_key="email_application_updates",
        user=student_user
    )


def send_interview_invitation_notification(application, interview_date_str, interview_location, notes=""):
    """
    Sends interview invitation with scheduled date, meeting link or venue to the student.
    """
    student_user = application.student.user
    if not student_user or not student_user.email:
        return

    company = application.placement.company
    placement = application.placement

    paragraphs = [
        f"<strong>{company.company_name}</strong> has scheduled an official interview for your application to <strong>{placement.title}</strong>.",
        "Please inspect the meeting credentials below and make prompt arrangements to attend at the scheduled time."
    ]

    if notes:
        paragraphs.append(f"<strong>Instructions:</strong> {notes}")

    meta = [
        ("Employer", company.company_name),
        ("Role", placement.title),
        ("Interview Time", interview_date_str),
        ("Meeting Location / Link", interview_location),
        ("Contact Email", company.user.email or "Via Portal"),
    ]

    send_dispatch_email(
        subject=f"Interview Invitation: {placement.title} at {company.company_name}",
        recipient_email=student_user.email,
        recipient_name=student_user.get_full_name() or student_user.username,
        eyebrow="interview schedule entry",
        title="Interview Formally Scheduled",
        body_paragraphs=paragraphs,
        meta_table=meta,
        stamp_text="INTERVIEW CALLED",
        stamp_color="#1d4ed8",
        cta_text="View Interview File",
        cta_url="/dashboard/applications",
        footer_note="Ensure your audio/video and network connection are verified prior to the meeting time.",
        preference_key="email_interview_alerts",
        user=student_user
    )


def send_new_message_notification(message, recipient_user):
    """
    Dispatches an alert when direct correspondence is logged in a thread.
    """
    if not recipient_user or not recipient_user.email:
        return

    sender_name = message.sender.get_full_name() or message.sender.username
    snippet = message.content[:180] + "..." if len(message.content) > 180 else message.content

    paragraphs = [
        f"A new direct correspondence has been entered into your message register by <strong>{sender_name}</strong>:",
        f'<blockquote style="margin: 16px 0; padding: 12px 18px; border-left: 3px solid #1e3a8a; background-color: #FBF9F3; font-style: italic; color: #172554;">"{snippet}"</blockquote>',
        "Sign in to the placement register to reply to this thread."
    ]

    meta = [
        ("Sender", sender_name),
        ("Thread Reference", f"Application #{message.conversation.application_id}"),
        ("Timestamp", message.timestamp.strftime("%d %b %Y, %H:%M")),
    ]

    send_dispatch_email(
        subject=f"New Correspondence from {sender_name}",
        recipient_email=recipient_user.email,
        recipient_name=recipient_user.get_full_name() or recipient_user.username,
        eyebrow="official correspondence",
        title="New Message Logged",
        body_paragraphs=paragraphs,
        meta_table=meta,
        stamp_text="DISPATCH RECEIVED",
        stamp_color="#1e3a8a",
        cta_text="Reply in Register",
        cta_url="/dashboard/messages",
        preference_key="email_new_messages",
        user=recipient_user
    )


def send_progress_report_notification(report):
    """
    Dispatches notice to company supervisor when weekly report is lodged.
    """
    tracking = report.tracking
    student = tracking.student
    student_user = student.user
    company = tracking.application.placement.company
    company_user = company.user

    recipients = []
    if company_user and company_user.email:
        recipients.append(company_user)

    paragraphs = [
        f"Student <strong>{student_user.get_full_name()}</strong> ({student.matric_no}) has lodged their weekly SIWES industrial training logbook entry for <strong>Week {report.week_number}</strong>.",
        f"<strong>Summary:</strong> {report.report_text[:200]}..."
    ]

    meta = [
        ("Student Name", student_user.get_full_name()),
        ("Matric No", student.matric_no),
        ("Department", student.department),
        ("Logbook Period", f"Week {report.week_number}"),
        ("Lodged At", report.submitted_at.strftime("%d %b %Y, %H:%M")),
    ]

    for recipient in recipients:
        send_dispatch_email(
            subject=f"Weekly Logbook Lodged: Week {report.week_number} - {student_user.get_full_name()}",
            recipient_email=recipient.email,
            recipient_name=company.company_name,
            eyebrow="training logbook filing",
            title="Weekly Progress Report Lodged",
            body_paragraphs=paragraphs,
            meta_table=meta,
            stamp_text="LOGGED",
            stamp_color="#1e3a8a",
            cta_text="Inspect Logbook",
            cta_url="/dashboard/tracking",
            preference_key="email_application_updates",
            user=recipient
        )


def send_password_reset_dispatch(user, reset_url):
    """
    Sends branded password reset token link.
    """
    paragraphs = [
        f"A security request was filed to reset the password for your SIWES Portal personnel account (<strong>{user.username}</strong>).",
        "Click the action button below to set a new password. This secure link is valid for 24 hours only.",
        "If you did not initiate this request, please disregard this email. Your existing credentials remain unchanged."
    ]
    meta = [
        ("Username", user.username),
        ("Security Target", user.email),
        ("Validity Period", "24 Hours"),
    ]
    send_dispatch_email(
        subject="Password Reset Authorization Link",
        recipient_email=user.email,
        recipient_name=user.get_full_name() or user.username,
        eyebrow="security & credentials",
        title="Password Reset Authorization",
        body_paragraphs=paragraphs,
        meta_table=meta,
        stamp_text="SECURITY KEY",
        stamp_color="#991b1b",
        cta_text="Reset Password Now",
        cta_url=reset_url,
        footer_note="This is a sensitive security communication. Never forward this link to another party."
    )
