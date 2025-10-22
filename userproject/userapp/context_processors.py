from .models import userdetails, Message
from django.db import models

def ensure_userdetails(request):
    """Ensure userdetails exists for authenticated users"""
    if request.user.is_authenticated:
        try:
            # Try to get existing userdetails
            user_detail = userdetails.objects.get(user=request.user)
        except userdetails.DoesNotExist:
            # Create userdetails if it doesn't exist
            user_detail = userdetails.objects.create(user=request.user)
        
        return {'userdetails': user_detail}
    return {}

def message_counts(request):
    """Provide message counts for navigation bar"""
    if request.user.is_authenticated:
        # Get total unread messages
        total_unread = Message.objects.filter(receiver=request.user, read=False).count()
        
        # Get number of conversations with unread messages
        unread_conversations = Message.objects.filter(
            receiver=request.user, 
            read=False
        ).values('sender').distinct().count()
        
        # Only show badge if there are unread messages
        return {
            'total_unread_messages': total_unread,
            'unread_conversations': unread_conversations
        }
    return {
        'total_unread_messages': 0,
        'unread_conversations': 0
    } 