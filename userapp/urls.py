from django.urls import path
from . import views
from .views import delete_comment, delete_reply, get_comments, ajax_add_comment, ajax_add_reply

app_name = 'userapp'

urlpatterns = [
    path('', views.index, name='index'),
    path('home/', views.home, name='home'),
    path('register/', views.registration, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('profile/', views.user_profile, name='profile'),
    path('update/', views.update, name='update'),
    path('ty/', views.ty, name='ty'),
    path('blogpost/', views.blogdata, name='blogpost'),
    path('blog/', views.blog, name='blog'),
    path('blogdetails/<int:id>/', views.blogdetail, name='blogdetails'),
    path('likes/<int:id>/', views.likes, name='likes'),
    path('author/<int:user_id>/', views.authorview, name='authorview'),
    path('search/', views.search, name='search'),
    path('likesdata/', views.likesdata, name='likesdata'),
    path('bookmark/<int:id>/', views.bookmark, name='bookmark'),
    path('bookmarkdata/', views.bookmardata, name='bookmarkdata'),
    path('forgotpassword/', views.forgotpassword, name='forgotpassword'),
    path('verify-otp/<int:user_id>/', views.verify_otp, name='verify_otp'),
    path('resend-otp/<int:user_id>/', views.resend_otp, name='resend_otp'),
    path('validate-email/', views.validate_email, name='validate_email'),
    path('verify-email/<str:token>/', views.verify_email, name='verify_email'),
    path('apply/<int:pk>/', views.applyuserapp, name='applyuserapp'),
    
    # Messaging URLs
    path('conversations/', views.conversations, name='conversations'),
    path('conversation/<int:user_id>/', views.conversation_detail, name='conversation_detail'),
    path('send-message/<int:receiver_id>/', views.send_message, name='send_message'),
    path('get-autocomplete-suggestions/', views.get_autocomplete_suggestions, name='get_autocomplete_suggestions'),
    path('save-search-history/', views.save_search_history, name='save_search_history'),
    path('get_comments/', get_comments, name='get_comments'),
    path('ajax_add_comment/', ajax_add_comment, name='ajax_add_comment'),
    path('ajax_add_reply/', ajax_add_reply, name='ajax_add_reply'),
    path('delete_comment/', delete_comment, name='delete_comment'),
    path('delete_reply/', delete_reply, name='delete_reply'),
]