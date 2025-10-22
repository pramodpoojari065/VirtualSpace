from django.contrib import admin
from userapp.models import userdetails, blogpost, comments
from jobpostdata.models import applyjobs, Jobdata

class JobdataAdmin(admin.ModelAdmin):
    list_display = ['job_title', 'company', 'location', 'salary', 'type', 'posted_on']
    list_filter = ['type', 'posted_on', 'location']
    search_fields = ['job_title', 'company', 'description']
    readonly_fields = ['posted_on']

class ApplyJobsAdmin(admin.ModelAdmin):
    list_display = ['get_full_name', 'jobtitle', 'email', 'phone', 'experience_years', 'status', 'application_date']
    list_filter = ['status', 'experience_years', 'application_date']
    search_fields = ['first_name', 'last_name', 'email', 'jobtitle__job_title']
    readonly_fields = ['application_date']
    
    def get_full_name(self, obj):
        return obj.get_full_name()
    get_full_name.short_description = 'Full Name'

# Register models
admin.site.register(Jobdata, JobdataAdmin)
admin.site.register(applyjobs, ApplyJobsAdmin)