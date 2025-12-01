from django.shortcuts import render
from django.http import HttpResponse
from django.contrib import messages
from django.core.mail import send_mail, mail_admins
from django.conf import settings


def error_400(request, exception):
    return render(request, '400.html', status=400)


def error_403(request, exception):
    return render(request, '403.html', status=403)


def error_404(request, exception):
    return render(request, '404.html', status=404)


def error_500(request):
    return render(request, '500.html', status=500)


def about(request):
    return render(request, 'about.html')


def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        service = request.POST.get('service')
        message = request.POST.get('message')
        
        # Validate required fields
        if not name or not email or not message:
            messages.error(request, 'Please fill in all required fields.')
            return render(request, 'contact.html')
        
        try:
            # Send email to admin
            subject = f'New Contact Form Submission - {service}'
            email_message = f"""
New contact form submission from Sanjh News website:

Name: {name}
Email: {email}
Phone: {phone or 'Not provided'}
Service: {service}
Message:
{message}

---
This message was sent from the Sanjh News contact form.
            """
            
            # Send email to admin
            send_mail(
                subject=subject,
                message=email_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[settings.DEFAULT_FROM_EMAIL],
                fail_silently=False,
            )
            
            # Send confirmation email to user
            user_subject = 'Thank you for contacting Sanjh News'
            user_message = f"""
Dear {name},

Thank you for contacting Sanjh News. We have received your message and will get back to you soon.

Your message details:
- Service: {service}
- Message: {message}

We appreciate your interest in our news platform.

Best regards,
Sanjh News Team
            """
            
            send_mail(
                subject=user_subject,
                message=user_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=False,
            )
            
            messages.success(request, 'Thank you for your message! We have sent you a confirmation email and will get back to you soon.')
            
        except Exception as e:
            messages.error(request, f'Sorry, there was an error sending your message. Please try again later or contact us directly at {settings.DEFAULT_FROM_EMAIL}.')
            # Log the error for debugging
            print(f"Email sending error: {str(e)}")
        
    return render(request, 'contact.html')


