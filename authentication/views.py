from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.forms import UserCreationForm
from .forms import CustomUserCreationForm
from django.contrib import messages
from django.contrib.auth.hashers import make_password
from .models import User
from django.contrib.auth import logout

from validate_email import validate_email
# Change this import statement
# To this import statement
from django.utils.encoding import smart_text



from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from django.core.mail import send_mail
from django.contrib.sites.shortcuts import get_current_site
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_decode
from django.contrib.auth import get_user_model
from django.core.mail import EmailMessage


User = get_user_model()


def login_view(request):
    if request.user.is_authenticated:
        return redirect('merchant_properties')
    if request.method == 'POST':
        email = request.POST['email']
        password = request.POST['password']
        user = authenticate(request, email=email, password=password)
        if user is not None:
            if user.email_is_verified:  # Check if the email is verified
                login(request, user)
                return redirect('merchant_properties')  # Redirect to wherever you want after login
            else:
                if User.objects.filter(email=email).exists():  # Check if the email exists
                    existing_user = User.objects.get(email=email)
                    send_activation_email(request, existing_user)  # Resend activation link
                    messages.success(request, 'An activation link has been sent to your email. Please check your inbox.')
                    return render(request, 'login.html')  # Render login page with success message
                else:
                    messages.error(request, 'Your email is not verified. Please verify your email before logging in.')
                    return render(request, 'login.html')  # Render login page with error message
        else:
            # Handle invalid login
            messages.error(request, 'Invalid email or password. Please try again.')
            return render(request, 'login.html')
    return render(request, 'login.html')



def register_view(request):
    if request.user.is_authenticated:
        return redirect('merchant_properties')    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data.get('email')
            
            # Check if the email is valid
            if not validate_email(email):
                messages.error(request, 'Please enter a valid email address.')
                return render(request, 'register.html', {'form': form})

            # Check if the email is already in use
            if User.objects.filter(email=email).exists():
                messages.error(request, 'This email is already in use.')
            else:
                user = form.save(commit=False)
                user.email_is_verified = False  # Set email verification to False initially
                user.save()
                send_activation_email(request, user)  # Send activation email
                messages.success(request, 'You have successfully registered. Please check your email for activation link.')
                return redirect('login')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'register.html', {'form': form})



def send_activation_email(request, user, protocol='http'):
    token = default_token_generator.make_token(user)
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    current_site = get_current_site(request)
    mail_subject = 'Activate your account'

    html_message = render_to_string('email_verification.html', {
        'user': user,
        'protocol': protocol,
        'domain': current_site.domain,
        'uid': uid,
        'token': token,
    })
    
    subject = 'Activate your account'
    from_email = 'support@xigna.io'
    to = [user.email]
    message = EmailMessage(subject, html_message, from_email, to)
    message.content_subtype = 'html' 
    message.send()




def verify_email(request, uidb64, token):
    try:
        uid = smart_text(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        user.email_is_verified = True
        user.save()
        messages.success(request, 'Your email has been verified. You can now login.')
        return redirect('login')
    else:
        messages.error(request, 'The verification link is invalid or has expired.')
        return redirect('login')  # Redirect to login page or any other appropriate page


def logout_view(request):
    logout(request)
    return redirect('home')