from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
from django.contrib.auth.models import User

def send_otp_email(user):
    """
    Generate and send OTP verification email to user
    """
    try:
        # Generate OTP
        otp_code = user.profile.generate_otp()
        
        # Get expiry minutes from settings
        expiry_minutes = getattr(settings, 'OTP_EXPIRY_MINUTES', 10)
        
        # Render email template
        html_message = render_to_string('emails/otp_verification.html', {
            'user': user,
            'otp_code': otp_code,
            'expiry_minutes': expiry_minutes,
        })
        
        # Create plain text version
        plain_message = strip_tags(html_message)
        
        # Email subject
        subject = 'ইমেইল যাচাইকরণ OTP - বক্কর ফার্মেসি'
        
        # Send email
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_message,
            fail_silently=False,
        )
        
        print(f"✅ OTP email sent to {user.email}: {otp_code}")
        return True
        
    except Exception as e:
        print(f"❌ Failed to send OTP email: {str(e)}")
        return False

def resend_otp_email(user):
    """
    Resend OTP verification email to user
    """
    return send_otp_email(user)

def verify_user_email(user, otp_code):
    """
    Verify user email with OTP code
    """
    try:
        if user.profile.verify_email(otp_code):
            print(f"✅ Email verified for user: {user.email}")
            return True
        else:
            print(f"❌ Invalid or expired OTP for user: {user.email}")
            return False
    except Exception as e:
        print(f"❌ Email verification error: {str(e)}")
        return False

def send_order_notification_email(order):
    """
    Send order confirmation email to customer
    """
    try:
        # Render email template
        html_message = render_to_string('emails/order_notification.html', {
            'order': order,
            'user': order.user,
            'order_items': order.items.all(),
        })
        
        # Create plain text version
        plain_message = strip_tags(html_message)
        
        # Email subject
        subject = f'অর্ডার নিশ্চিতকরণ #{order.id} - বক্কর ফার্মেসি'
        
        # Send email
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[order.user.email],
            html_message=html_message,
            fail_silently=False,
        )
        
        print(f"✅ Order notification email sent to {order.user.email} for order #{order.id}")
        return True
        
    except Exception as e:
        print(f"❌ Failed to send order notification email: {str(e)}")
        return False