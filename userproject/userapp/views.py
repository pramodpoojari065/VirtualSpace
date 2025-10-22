from django.shortcuts import render, redirect, HttpResponseRedirect, get_object_or_404
from userapp.forms import usrform, usr_update, usr_img, blogpostform, commentform, userprofile
from .models import userdetails, User, blogpost, comments, Message
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.urls import reverse
from jobpostdata.models import Jobdata, applyjobs
from django.contrib import messages
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
from django.utils import timezone
from jobpostdata.forms import applyuser
from .utils import is_valid_email, send_otp_email
import json
from django.core.exceptions import ObjectDoesNotExist
from django.db import models
from .models import UserSearchHistory
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST
import re

# Create your views here.

def registration(request):
    if request.method == "POST":
        print("Registration POST request received")
        form = usrform(request.POST)
        profile = userprofile(request.POST, request.FILES)

        print(f"Form is valid: {form.is_valid()}")
        print(f"Profile is valid: {profile.is_valid()}")
        
        if form.is_valid() and profile.is_valid():
            print("Both forms are valid, creating user...")
            user = form.save(commit=False)
            user.is_active = False  # Deactivate user until email is verified
            user.set_password(user.password)
            user.save()
            print(f"User created with ID: {user.id}")

            prof = profile.save(commit=False)
            prof.user = user
            prof.email_verification_sent_at = timezone.now()
            prof.save()
            print(f"User profile created for user: {user.id}")
            
            # Save form input history for future autocomplete
            if user.username.strip():
                UserSearchHistory.objects.get_or_create(
                    user=user,
                    search_query=user.username.strip(),
                    field_type='username'
                )
            if user.email.strip():
                UserSearchHistory.objects.get_or_create(
                    user=user,
                    search_query=user.email.strip(),
                    field_type='email'
                )
            if user.first_name.strip():
                UserSearchHistory.objects.get_or_create(
                    user=user,
                    search_query=user.first_name.strip(),
                    field_type='first_name'
                )
            if user.last_name.strip():
                UserSearchHistory.objects.get_or_create(
                    user=user,
                    search_query=user.last_name.strip(),
                    field_type='last_name'
                )
            if prof.address and prof.address.strip():
                UserSearchHistory.objects.get_or_create(
                    user=user,
                    search_query=prof.address.strip(),
                    field_type='address'
                )
            
            # Generate and send OTP
            print(f"Generating OTP for user: {user.email}")
            otp = prof.generate_otp()
            print(f"OTP generated: {otp}")
            
            if send_otp_email(user.email, otp, user.first_name):
                print("OTP email sent successfully")
                messages.success(request, 'Registration successful! Please check your email for OTP verification.')
                return redirect('userapp:verify_otp', user_id=user.id)
            else:
                print("Failed to send OTP email")
                messages.error(request, 'Failed to send OTP. Please try again.')
                user.delete()  # Clean up if email fails
                return redirect('userapp:register')
        else:
            print("Form validation failed")
            print(f"Form errors: {form.errors}")
            print(f"Profile errors: {profile.errors}")
    else:
        form = usrform()
        profile = userprofile()

    return render(request, "register.html", {"form": form, "profile": profile})

def verify_otp(request, user_id):
    """Verify OTP for user registration"""
    try:
        user = User.objects.get(id=user_id, is_active=False)
        user_detail = userdetails.objects.get(user=user)
    except (User.DoesNotExist, userdetails.DoesNotExist):
        messages.error(request, 'Invalid verification link.')
        return redirect('userapp:login')

    if request.method == "POST":
        otp = request.POST.get('otp')
        if otp:
            if user_detail.verify_otp(otp):
                user.is_active = True
                user.save()
                messages.success(request, 'Email verified successfully! You can now login.')
                return redirect('userapp:login')
            else:
                messages.error(request, 'Invalid or expired OTP. Please try again.')
        else:
            messages.error(request, 'Please enter the OTP.')
    
    return render(request, "verify_otp.html", {"user": user})

def resend_otp(request, user_id):
    """Resend OTP for user registration"""
    try:
        user = User.objects.get(id=user_id, is_active=False)
        user_detail = userdetails.objects.get(user=user)
    except (User.DoesNotExist, userdetails.DoesNotExist):
        return JsonResponse({'success': False, 'message': 'Invalid user.'})

    # Generate new OTP
    otp = user_detail.generate_otp()
    if send_otp_email(user.email, otp, user.first_name):
        return JsonResponse({'success': True, 'message': 'OTP sent successfully!'})
    else:
        return JsonResponse({'success': False, 'message': 'Failed to send OTP.'})

def validate_email(request):
    """Validate email format via AJAX"""
    if request.method == "POST":
        data = json.loads(request.body)
        email = data.get('email', '')
        
        if not email:
            return JsonResponse({'valid': False, 'message': 'Email is required.'})
        
        if not is_valid_email(email):
            return JsonResponse({'valid': False, 'message': 'Invalid email format.'})
        
        # Check if email already exists
        if User.objects.filter(email=email).exists():
            return JsonResponse({'valid': False, 'message': 'Email already registered.'})
        
        return JsonResponse({'valid': True, 'message': 'Email is valid.'})

def send_verification_email(user, token):
    """Send email verification link to user"""
    subject = 'Verify your email address'
    verification_url = f"{settings.SITE_URL}/verify-email/{token}/" if hasattr(settings, 'SITE_URL') else f"http://localhost:8000/verify-email/{token}/"
    
    html_message = render_to_string('email_verification.html', {
        'user': user,
        'verification_url': verification_url
    })
    plain_message = strip_tags(html_message)
    
    send_mail(
        subject,
        plain_message,
        settings.EMAIL_HOST_USER,
        [user.email],
        html_message=html_message,
        fail_silently=False,
    )

def verify_email(request, token):
    """Verify user email with token"""
    try:
        user_detail = userdetails.objects.get(email_verification_token=token, email_verified=False)
        user_detail.email_verified = True
        user_detail.save()
        
        user = user_detail.user
        user.is_active = True
        user.save()
        
        messages.success(request, 'Email verified successfully! You can now login.')
        return redirect('userapp:login')
    except userdetails.DoesNotExist:
        messages.error(request, 'Invalid or expired verification link.')
        return redirect('userapp:login')

def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(username=username, password=password)

        if user:
            if user.is_active:
                # Check if email is verified
                try:
                    user_detail = user.userdetails
                    if not user_detail.email_verified:
                        messages.error(request, 'Please verify your email address before logging in.')
                        return render(request, "login.html", {})
                except userdetails.DoesNotExist:
                    pass
                
                login(request, user)
                return redirect('userapp:home')
            else:
                messages.error(request, 'Account is not active. Please check your email for verification.')
        else:
            messages.error(request, 'Invalid username or password.')
        
    return render(request, "login.html", {})

def index(request):
    return render(request, "index.html", {"is_index_page": True})

@login_required(login_url='userapp:login')
def home(request):
    return render(request, "home.html", {"saved": False})

def user_logout(request):
    logout(request)
    return redirect('userapp:login')

@login_required(login_url='userapp:login')   
def update(request):
    # Get or create userdetails for the current user
    userprofile, created = userdetails.objects.get_or_create(user=request.user)
    
    if request.method == "POST":
        form = usr_update(request.POST, instance=request.user) 
        form1 = usr_img(request.POST, request.FILES, instance=userprofile)
        
        if form.is_valid() and form1.is_valid():
            form.save()
            form1.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('userapp:profile')
        else:
            # Show form errors for debugging
            if not form.is_valid():
                messages.error(request, f'User form errors: {form.errors}')
            if not form1.is_valid():
                messages.error(request, f'Profile form errors: {form1.errors}')
    else:
        form = usr_update(instance=request.user)
        form1 = usr_img(instance=userprofile)
    
    return render(request, "update.html", {"form": form, "form1": form1})

@login_required(login_url='userapp:login')
def user_profile(request):
    # Get or create userdetails for the current user
    userprofile, created = userdetails.objects.get_or_create(user=request.user)
    from jobpostdata.models import applyjobs
    userjobs = applyjobs.objects.filter(user=request.user).order_by('-application_date')
    return render(request, "profile.html", {"userprofile": userprofile, "userjobs": userjobs})

@login_required(login_url='userapp:login')
def ty(request):
    return render(request, "ty.html")

def blogdata(request):
    saved = False

    if request.method == "POST":
        blog_form = blogpostform(request.POST, request.FILES)

        if blog_form.is_valid():
            blog_post = blog_form.save(commit=False)
            blog_post.author_name = request.user
            blog_post.save()
            saved = True
            messages.success(request, 'Blog post created successfully!')
            return redirect('userapp:blog')
        else:
            messages.error(request, 'Please correct the errors below.')

    else:
        blog_form = blogpostform()

    return render(request, "blogpost.html", {"blog": blog_form, "saved": saved})

def displayblog(request):
    data = blogpost.objects.all()
    return render(request, "displayblog.html", {"data": data})

def blog(request):
    blog = blogpost.objects.all()
    return render(request, "blog.html", {"blog": blog})

def blogdetail(request, id):
    post = get_object_or_404(blogpost, id=id)
    comment_form = commentform()

    liked = False
    if post.like.filter(id=request.user.id).exists():
        liked = True 
    post_is_liked = liked

    if request.method == "POST":
        comment_form = commentform(request.POST)
        if comment_form.is_valid():
            content = comment_form.cleaned_data['content']
            user = request.user

            parent_sno = request.POST.get("parentSno")

            if parent_sno:
                parent = comments.objects.get(sno=parent_sno)
                comment1 = comments(content=content, user=user, post=post, parent=parent)
            else:
                comment1 = comments(content=content, user=user, post=post)

            comment1.save()
            messages.success(request, 'Comment added successfully!')

    if post.view_count is None:
        post.view_count = 1
    else:
        post.view_count += 1
    post.save()

    usercomments = comments.objects.filter(post=post).exclude(parent__isnull=False)
    # Add delete permission to each comment
    usercomments_with_permission = []
    for comment in usercomments:
        can_delete = request.user.is_authenticated and (request.user == comment.user or request.user == post.author_name)
        replies_with_permission = []
        for reply in comment.replies.all():
            reply_can_delete = request.user.is_authenticated and (request.user == reply.user or request.user == post.author_name)
            replies_with_permission.append({
                'reply': reply,
                'can_delete': reply_can_delete
            })
        usercomments_with_permission.append({
            'comment': comment,
            'can_delete': can_delete,
            'replies': replies_with_permission
        })
    reply = comments.objects.filter(post=post, parent__isnull=False)

    recentposts = blogpost.objects.all().order_by("-time")[0:3]
    topposts = blogpost.objects.all().order_by("-view_count")[0:3]

    recentposts_viewmore = blogpost.objects.all().order_by("-time")
    topposts_viewmore = blogpost.objects.all().order_by("-view_count")

    allblog = blogpost.objects.all()

    author_name = post.author_name
    relatedpost = blogpost.objects.exclude(id=id).filter(author_name=author_name)[0:2]

    comment1 = comments.objects.filter(post=post).exclude(parent__isnull=True).count()
    comment2 = comments.objects.filter(post=post).exclude(parent__isnull=False).count()
    total_comment = comment1 + comment2
    no_of_likes = post.no_of_like

    context = { 
        'post': post, 
        'form': comment_form,
        'usercomments': usercomments_with_permission,
        'reply': reply,
        "topposts": topposts,
        "recentposts": recentposts,
        "total_comment": total_comment,
        "rv": recentposts_viewmore,
        "tv": topposts_viewmore,
        "allblog": allblog,
        'post_is_liked': post_is_liked,
        'no_of_likes': no_of_likes,
        'relatedpost': relatedpost,
    }
    return render(request, 'blogdetail.html', context)

def likes(request, id):
    post = get_object_or_404(blogpost, pk=id)
    if request.user in post.like.all():
        post.like.remove(request.user)
        liked = False
    else:
        post.like.add(request.user)
        liked = True
    like_count = post.like.count()
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'liked': liked, 'like_count': like_count})
    return HttpResponseRedirect(reverse('userapp:blogdetails', args=[str(id)]))

def authorview(request, user_id):
    author_details = get_object_or_404(userdetails, user_id=user_id)
    # Get all blog posts by this author, ordered by date (newest first)
    author_posts = blogpost.objects.filter(author_name=author_details.user).order_by('-time')
    return render(request, "author_profile.html", {
        "author_details": author_details,
        "author_posts": author_posts
    })

def search(request):
    posts = blogpost.objects.all()
    searched = request.GET.get('searched', '')
    blogs = []

    if searched:
        blogs = blogpost.objects.filter(post_title__icontains=searched)
        
        # Save search history for authenticated users
        if request.user.is_authenticated and searched.strip():
            UserSearchHistory.objects.get_or_create(
                user=request.user,
                search_query=searched.strip(),
                field_type='search'
            )

    return render(request, "search.html", {"searched": searched, "blogs": blogs})

def likesdata(request):
    if not request.user.is_authenticated:
        from django.shortcuts import redirect
        return redirect('userapp:login')
    liked_posts = blogpost.objects.filter(like=request.user)
    return render(request, "like.html", {"liked_posts": liked_posts})

def bookmark(request, id):
    post = get_object_or_404(blogpost, pk=id)
    if request.user in post.bookmark.all():
        post.bookmark.remove(request.user)
        bookmarked = False
    else:
        post.bookmark.add(request.user)
        bookmarked = True
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'bookmarked': bookmarked})
    return HttpResponseRedirect(reverse('userapp:blogdetails', args=[id]))

def bookmardata(request):
    bk = blogpost.objects.filter(bookmark=request.user)
    return render(request, "bookmark.html", {"bk": bk})

def forgotpassword(request):
    return render(request, "forgotpassword.html")

@login_required(login_url='userapp:login')
def applyuserapp(request, pk):
    job = get_object_or_404(Jobdata, pk=pk)
    
    if request.method == 'POST':
        form = applyuser(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)
            application.user = request.user
            application.jobtitle = job
            application.save()
            
            # Save form input history for future autocomplete
            if application.first_name and application.first_name.strip():
                UserSearchHistory.objects.get_or_create(
                    user=request.user,
                    search_query=application.first_name.strip(),
                    field_type='first_name'
                )
            if application.last_name and application.last_name.strip():
                UserSearchHistory.objects.get_or_create(
                    user=request.user,
                    search_query=application.last_name.strip(),
                    field_type='last_name'
                )
            if application.email and application.email.strip():
                UserSearchHistory.objects.get_or_create(
                    user=request.user,
                    search_query=application.email.strip(),
                    field_type='email'
                )
            if application.phone and application.phone.strip():
                UserSearchHistory.objects.get_or_create(
                    user=request.user,
                    search_query=application.phone.strip(),
                    field_type='phone'
                )
            if application.address and application.address.strip():
                UserSearchHistory.objects.get_or_create(
                    user=request.user,
                    search_query=application.address.strip(),
                    field_type='address'
                )
            if application.city and application.city.strip():
                UserSearchHistory.objects.get_or_create(
                    user=request.user,
                    search_query=application.city.strip(),
                    field_type='city'
                )
            if application.state and application.state.strip():
                UserSearchHistory.objects.get_or_create(
                    user=request.user,
                    search_query=application.state.strip(),
                    field_type='state'
                )
            if application.country and application.country.strip():
                UserSearchHistory.objects.get_or_create(
                    user=request.user,
                    search_query=application.country.strip(),
                    field_type='country'
                )
            if application.pincode and application.pincode.strip():
                UserSearchHistory.objects.get_or_create(
                    user=request.user,
                    search_query=application.pincode.strip(),
                    field_type='pincode'
                )
            if application.current_company and application.current_company.strip():
                UserSearchHistory.objects.get_or_create(
                    user=request.user,
                    search_query=application.current_company.strip(),
                    field_type='company'
                )
            if application.current_position and application.current_position.strip():
                UserSearchHistory.objects.get_or_create(
                    user=request.user,
                    search_query=application.current_position.strip(),
                    field_type='position'
                )
            if application.masters_college and application.masters_college.strip():
                UserSearchHistory.objects.get_or_create(
                    user=request.user,
                    search_query=application.masters_college.strip(),
                    field_type='college'
                )
            if application.bachelors_college and application.bachelors_college.strip():
                UserSearchHistory.objects.get_or_create(
                    user=request.user,
                    search_query=application.bachelors_college.strip(),
                    field_type='college'
                )
            if application.puc_college and application.puc_college.strip():
                UserSearchHistory.objects.get_or_create(
                    user=request.user,
                    search_query=application.puc_college.strip(),
                    field_type='college'
                )
            if application.sslc_school and application.sslc_school.strip():
                UserSearchHistory.objects.get_or_create(
                    user=request.user,
                    search_query=application.sslc_school.strip(),
                    field_type='school'
                )
            
            messages.success(request, 'Job application submitted successfully!')
            return redirect('userapp:ty')
    else:
        form = applyuser()
    
    return render(request, 'applyjob_form.html', {"form": form, "job": job})

# Messaging functionality
@login_required(login_url='userapp:login')
def conversations(request):
    """Show all conversations for the current user"""
    search_query = request.GET.get('search', '').strip()
    search_results = []
    
    # Handle search functionality
    if search_query:
        # Search for users by username (excluding current user)
        search_results = User.objects.filter(
            username__icontains=search_query
        ).exclude(id=request.user.id)
        
        # Save user search history for autocomplete
        UserSearchHistory.objects.get_or_create(
            user=request.user,
            search_query=search_query,
            field_type='user_search'
        )
    
    # Get all messages where user is sender or receiver
    sent_messages = Message.objects.filter(sender=request.user).values('receiver').distinct()
    received_messages = Message.objects.filter(receiver=request.user).values('sender').distinct()
    
    # Combine unique users (excluding current user)
    user_ids = set()
    for msg in sent_messages:
        if msg['receiver'] != request.user.id:  # Exclude self-messages
            user_ids.add(msg['receiver'])
    for msg in received_messages:
        if msg['sender'] != request.user.id:  # Exclude self-messages
            user_ids.add(msg['sender'])
    
    conversations = []
    for user_id in user_ids:
        user = User.objects.get(id=user_id)
        # Get the latest message between these users
        latest_message = Message.objects.filter(
            (models.Q(sender=request.user, receiver=user) | 
             models.Q(sender=user, receiver=request.user))
        ).order_by('-timestamp').first()
        
        conversations.append({
            'user': user,
            'latest_message': latest_message,
            'unread_count': Message.objects.filter(sender=user, receiver=request.user, read=False).count()
        })
    
    # Sort by latest message timestamp
    conversations.sort(key=lambda x: x['latest_message'].timestamp if x['latest_message'] else timezone.now(), reverse=True)
    
    context = {
        'conversations': conversations,
        'search_results': list(search_results),  # Convert to list to ensure it's iterable
        'search_query': search_query
    }
    
    return render(request, 'conversations.html', context)

@login_required(login_url='userapp:login')
def conversation_detail(request, user_id):
    """Show conversation with a specific user"""
    other_user = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        content = request.POST.get('message_content')
        if content:
            Message.objects.create(
                sender=request.user,
                receiver=other_user,
                content=content
            )
            
            # Save message content for future autocomplete
            if content.strip():
                UserSearchHistory.objects.get_or_create(
                    user=request.user,
                    search_query=content.strip(),
                    field_type='message'
                )
            
            return redirect('userapp:conversation_detail', user_id=user_id)
    
    # Get all messages between these users
    messages_list = Message.objects.filter(
        (models.Q(sender=request.user, receiver=other_user) | 
         models.Q(sender=other_user, receiver=request.user))
    ).order_by('timestamp')
    
    # Mark messages as read
    Message.objects.filter(sender=other_user, receiver=request.user, read=False).update(read=True)
    
    # If it's an AJAX request, return just the messages
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return render(request, 'messages_partial.html', {
            'messages': messages_list,
            'user': request.user
        })
    
    return render(request, 'conversation_detail.html', {
        'other_user': other_user,
        'messages': messages_list,
        'user': request.user
    })

@login_required(login_url='userapp:login')
def send_message(request, receiver_id):
    """Send a message via AJAX"""
    if request.method == 'POST':
        receiver = get_object_or_404(User, id=receiver_id)
        
        # Prevent users from sending messages to themselves
        if receiver.id == request.user.id:
            return JsonResponse({'success': False, 'error': 'You cannot send messages to yourself'})
        
        content = request.POST.get('content')
        
        if content:
            try:
                message = Message.objects.create(
                    sender=request.user,
                    receiver=receiver,
                    content=content
                )
                
                # Save message content for future autocomplete
                if content.strip():
                    UserSearchHistory.objects.get_or_create(
                        user=request.user,
                        search_query=content.strip(),
                        field_type='message'
                    )
                
                return JsonResponse({
                    'success': True,
                    'message_id': message.id,
                    'timestamp': message.timestamp.strftime('%Y-%m-%d %H:%M:%S')
                })
            except Exception as e:
                return JsonResponse({'success': False, 'error': str(e)})
        else:
            return JsonResponse({'success': False, 'error': 'No content provided'})
    
    return JsonResponse({'success': False, 'error': 'Invalid request method'})

def get_unread_message_count(request):
    """Context processor to get unread message count"""
    if request.user.is_authenticated:
        unread_count = Message.objects.filter(receiver=request.user, read=False).count()
        return {'unread_message_count': unread_count}
    return {'unread_message_count': 0}

def get_autocomplete_suggestions(request):
    """Return user-specific autocomplete suggestions"""
    if not request.user.is_authenticated:
        return JsonResponse({'suggestions': []})
    
    field_type = request.GET.get('field_type', 'search')
    query = request.GET.get('query', '').strip()
    
    if not query:
        return JsonResponse({'suggestions': []})
    
    # Get user's search history for this field type
    suggestions = UserSearchHistory.objects.filter(
        user=request.user,
        field_type=field_type,
        search_query__icontains=query
    ).values_list('search_query', flat=True)[:10]
    
    # Remove duplicates and return
    unique_suggestions = list(dict.fromkeys(suggestions))
    
    return JsonResponse({'suggestions': unique_suggestions})

@csrf_exempt
def save_search_history(request):
    if request.method == 'POST':
        return JsonResponse({'success': True})
    return JsonResponse({'success': False, 'error': 'Invalid request method.'}, status=400)

@require_GET
@login_required
def get_comments(request):
    post_id = request.GET.get('post_id')
    post = get_object_or_404(blogpost, id=post_id)
    user = request.user
    comments_qs = comments.objects.filter(post=post, parent__isnull=True).order_by('-date')
    comments_list = []
    total_count = 0
    for c in comments_qs:
        replies = []
        for r in c.replies.all().order_by('date'):
            replies.append({
                'id': r.sno,
                'user': r.user.username,
                'content': r.content,
                'date': r.date.strftime('%b %d, %Y %H:%M'),
                'can_delete': user == r.user or user == post.author_name
            })
            total_count += 1
        comments_list.append({
            'id': c.sno,
            'user': c.user.username,
            'content': c.content,
            'date': c.date.strftime('%b %d, %Y %H:%M'),
            'can_delete': user == c.user or user == post.author_name,
            'replies': replies
        })
        total_count += 1
    return JsonResponse({'comments': comments_list, 'total_count': total_count})

@require_POST
@login_required
def ajax_add_comment(request):
    import json
    data = json.loads(request.body)
    post_id = data.get('post_id')
    content = data.get('content')
    post = get_object_or_404(blogpost, id=post_id)
    if content:
        comments.objects.create(post=post, user=request.user, content=content)
        return JsonResponse({'success': True})
    return JsonResponse({'success': False, 'error': 'No content'})

@require_POST
@login_required
def ajax_add_reply(request):
    import json
    data = json.loads(request.body)
    print('DEBUG: ajax_add_reply POST data:', data, 'user:', request.user)
    post_id = data.get('post_id')
    parent_id = data.get('parent_id')
    content = data.get('content')
    if not (post_id and parent_id and content):
        print('DEBUG: Missing data in ajax_add_reply')
        return JsonResponse({'success': False, 'error': 'Missing data'})
    post = get_object_or_404(blogpost, id=post_id)
    parent = get_object_or_404(comments, sno=parent_id)
    comments.objects.create(post=post, user=request.user, content=content, parent=parent)
    print('DEBUG: Reply created')
    return JsonResponse({'success': True})

@require_POST
@login_required
def delete_comment(request):
    import json
    data = json.loads(request.body)
    print('DEBUG: delete_comment POST data:', data, 'user:', request.user)
    comment_id = data.get('id')
    if not comment_id:
        print('DEBUG: Missing comment_id in delete_comment')
        return JsonResponse({'success': False, 'error': 'Missing comment_id'})
    try:
        comment = comments.objects.get(sno=comment_id, parent__isnull=True)
        post = comment.post
        if request.user == comment.user or request.user == post.author_name:
            comment.delete()
            print('DEBUG: Comment deleted')
            return JsonResponse({'success': True})
        else:
            print('DEBUG: Permission denied in delete_comment')
            return JsonResponse({'success': False, 'error': 'Permission denied'})
    except comments.DoesNotExist:
        print('DEBUG: Comment not found in delete_comment')
        return JsonResponse({'success': False, 'error': 'Comment not found'})

@require_POST
@login_required
def delete_reply(request):
    import json
    data = json.loads(request.body)
    print('DEBUG: delete_reply POST data:', data, 'user:', request.user)
    reply_id = data.get('id')
    if not reply_id:
        print('DEBUG: Missing reply_id in delete_reply')
        return JsonResponse({'success': False, 'error': 'Missing reply_id'})
    try:
        reply = comments.objects.get(sno=reply_id, parent__isnull=False)
        post = reply.post
        parent = reply.parent
        if request.user == reply.user or request.user == parent.user or request.user == post.author_name:
            reply.delete()
            print('DEBUG: Reply deleted')
            return JsonResponse({'success': True})
        else:
            print('DEBUG: Permission denied in delete_reply')
            return JsonResponse({'success': False, 'error': 'Permission denied'})
    except comments.DoesNotExist:
        print('DEBUG: Reply not found in delete_reply')
        return JsonResponse({'success': False, 'error': 'Reply not found'})

def is_valid_email_address(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None