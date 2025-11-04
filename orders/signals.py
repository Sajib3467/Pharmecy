from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
from .models import Order

@receiver(post_save, sender=Order)
def send_order_confirmation_email(sender, instance, created, **kwargs):
    """
    Send order confirmation email when a new order is created
    """
    if created:  # Only send email when order is first created
        try:
            # Render email template
            html_message = render_to_string('emails/order_confirmation.html', {
                'order': instance,
                'user': instance.user,
            })
            
            # Create plain text version
            plain_message = strip_tags(html_message)
            
            # Email subject
            subject = f'অর্ডার নিশ্চিতকরণ #{instance.id} - বক্কর ফার্মেসি'
            
            # Send email
            send_mail(
                subject=subject,
                message=plain_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[instance.user.email],
                html_message=html_message,
                fail_silently=False,
            )
            
            print(f"✅ Order confirmation email sent to {instance.user.email} for Order #{instance.id}")
            
        except Exception as e:
            print(f"❌ Failed to send order confirmation email: {str(e)}")

@receiver(post_save, sender=Order)  
def send_order_status_update_email(sender, instance, created, **kwargs):
    """
    Send email when order status is updated (but not when first created)
    """
    if not created:  # Don't send on creation, only on updates
        try:
            # Only send email for certain status changes
            if instance.status in ['processing', 'shipped', 'delivered', 'cancelled']:
                status_messages = {
                    'processing': 'আপনার অর্ডার প্রক্রিয়াধীন রয়েছে',
                    'shipped': 'আপনার অর্ডার পাঠানো হয়েছে', 
                    'delivered': 'আপনার অর্ডার ডেলিভার হয়েছে',
                    'cancelled': 'আপনার অর্ডার বাতিল করা হয়েছে'
                }
                
                subject = f'অর্ডার আপডেট #{instance.id} - {status_messages.get(instance.status, "আপডেট")}'
                
                message = f"""
প্রিয় {instance.user.get_full_name() or instance.user.username},

আপনার অর্ডার #{instance.id} এর স্ট্যাটাস আপডেট হয়েছে।

নতুন স্ট্যাটাস: {instance.get_status_display()}
{status_messages.get(instance.status, '')}

অর্ডারের বিস্তারিত:
- অর্ডার নম্বর: #{instance.id}
- মোট পরিমাণ: ৳{instance.get_total_cost()}
- ডেলিভারি ঠিকানা: {instance.shipping_address}

ধন্যবাদ,
বক্কর ফার্মেসি টিম

📞 +৮৮০ ১৭৫০-১৭১৬৮৫
📧 abbokkor60123@gmail.com
                """
                
                send_mail(
                    subject=subject,
                    message=message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[instance.user.email],
                    fail_silently=False,
                )
                
                print(f"✅ Order status update email sent to {instance.user.email} for Order #{instance.id}")
                
        except Exception as e:
            print(f"❌ Failed to send order status update email: {str(e)}")