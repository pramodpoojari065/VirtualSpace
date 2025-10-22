from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone
from timezone_field import TimeZoneField
from django.utils.text import slugify
import uuid
import random

# Create your models here.
class userdetails(models.Model):
    # User profile details with email verification
    user = models.OneToOneField(User,on_delete=models.CASCADE)
    user_img=models.ImageField(upload_to='userimages/',blank=True, default='userimages/image.png')
    address =models.CharField(max_length=200,blank=True)
    linkedin = models.CharField(max_length=200,blank=True)
    facebook = models.CharField(max_length=200,blank=True)
    instagram = models.CharField(max_length=200,blank=True)
    twitter = models.CharField(max_length=200,blank=True)
    time_zone = TimeZoneField(default='Asia/Kolkata')
    email_verified = models.BooleanField(default=False)
    email_verification_token = models.UUIDField(default=uuid.uuid4, editable=False)
    email_verification_sent_at = models.DateTimeField(null=True, blank=True)
    email_otp = models.CharField(max_length=6, blank=True, null=True)
    otp_created_at = models.DateTimeField(null=True, blank=True)
    otp_verified = models.BooleanField(default=False)

    def __str__(self) -> str:
        return str(self.user)

    def generate_otp(self):
        """Generate a 6-digit OTP"""
        self.email_otp = str(random.randint(100000, 999999))
        self.otp_created_at = timezone.now()
        self.otp_verified = False
        self.save()
        return self.email_otp

    def verify_otp(self, otp):
        """Verify the OTP and mark email as verified if correct"""
        if self.email_otp == otp and self.otp_created_at:
            # Check if OTP is not expired (15 minutes)
            if timezone.now() - self.otp_created_at < timezone.timedelta(minutes=15):
                self.otp_verified = True
                self.email_verified = True
                self.save()
                return True
        return False



class blogpost(models.Model):

    author_name = models.ForeignKey(User, on_delete=models.CASCADE)
    post_type = models.CharField(max_length=200)
    post_title = models.CharField(max_length=200)
    sub_title = models.CharField(max_length=100,blank=True,null=True)
    description= models.TextField(max_length=10000)
    image = models.ImageField(upload_to='blogimages/',blank=True)
    time = models.DateTimeField(auto_now_add=True)
    view_count =  models.IntegerField(blank=True,null=True)
    time_zone = TimeZoneField(default='Asia/Kolkata')
    like = models.ManyToManyField(User,related_name="postlikes")
    bookmark = models.ManyToManyField(User, related_name="bookmarks")

    def __str__(self):
        return self.post_title
    
    def no_of_like(self):
        return self.like.count()
   
  


class comments(models.Model):

    sno = models.AutoField(primary_key=True)
    content = models.TextField(max_length=10000)
    date = models.DateTimeField(auto_now_add=True)
    user =  models.ForeignKey(User, on_delete=models.CASCADE)
    email = models.EmailField(blank=True,null=True)
    post = models.ForeignKey(blogpost, related_name="postdata", on_delete=models.CASCADE)
    parent =  models.ForeignKey('self' ,null=True, blank=True, related_name='replies', on_delete=models.CASCADE)
    time_zone = TimeZoneField(default='Asia/Kolkata')

    def __str__(self):
        return str(self.user)

class Message(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages')
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    read = models.BooleanField(default=False)

    def __str__(self):
        return f"From {self.sender} to {self.receiver}: {self.content[:20]}" 
    

class UserSearchHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    search_query = models.CharField(max_length=255)
    field_type = models.CharField(max_length=50)  # 'search', 'username', 'email', 'phone', etc.
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        unique_together = ['user', 'search_query', 'field_type']
    
    def __str__(self):
        return f"{self.user.username} - {self.field_type}: {self.search_query}" 
    