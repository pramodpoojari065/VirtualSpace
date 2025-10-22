from django.contrib import admin
from .models import userdetails, blogpost, comments, Message, UserSearchHistory

class UserDetailsAdmin(admin.ModelAdmin):
    list_display = ['user', 'email_verified', 'time_zone']
    list_filter = ['email_verified', 'time_zone']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['email_verification_token', 'email_verification_sent_at']

class BlogPostAdmin(admin.ModelAdmin):
    list_display = ['post_title', 'author_name', 'post_type', 'time', 'view_count']
    list_filter = ['post_type', 'time']
    search_fields = ['post_title', 'author_name__username']
    readonly_fields = ['view_count', 'time']

class CommentsAdmin(admin.ModelAdmin):
    list_display = ['user', 'post', 'date', 'parent']
    list_filter = ['date']
    search_fields = ['user__username', 'content']
    readonly_fields = ['date']

class MessageAdmin(admin.ModelAdmin):
    list_display = ['sender', 'receiver', 'message_status', 'timestamp', 'read']
    list_filter = ['timestamp', 'read']
    search_fields = ['sender__username', 'receiver__username']
    readonly_fields = ['timestamp', 'message_status', 'sender', 'receiver', 'read']
    ordering = ['-timestamp']
    
    # Hide the actual content field completely
    exclude = ['content']
    
    def message_status(self, obj):
        """Show only that a message exists, not its content"""
        if obj.content:
            return "🔒 Message Content (Encrypted)"
        return "🔒 No Content"
    message_status.short_description = 'Message Status'
    
    def has_add_permission(self, request):
        """Prevent admin from creating new messages"""
        return False
    
    def has_change_permission(self, request, obj=None):
        """Prevent admin from editing messages"""
        return False
    
    def has_delete_permission(self, request, obj=None):
        """Prevent admin from deleting messages"""
        return False

class UserSearchHistoryAdmin(admin.ModelAdmin):
    list_display = ['user', 'field_type', 'search_query', 'created_at']
    list_filter = ['field_type', 'created_at']
    search_fields = ['user__username', 'search_query']
    readonly_fields = ['created_at']
    ordering = ['-created_at']
    
    def has_add_permission(self, request):
        """Prevent manual addition of search history"""
        return False
    
    def has_change_permission(self, request, obj=None):
        """Prevent editing of search history"""
        return False

# Register models with default admin site
admin.site.register(userdetails, UserDetailsAdmin)
admin.site.register(blogpost, BlogPostAdmin)
admin.site.register(comments)
admin.site.register(Message, MessageAdmin)
admin.site.register(UserSearchHistory, UserSearchHistoryAdmin)
