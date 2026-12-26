from django.contrib import admin
from .models import InternshipRequest
# Register your models here.

@admin.register(InternshipRequest)
class InternshipRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'student', 'company_name', 'position', 'start_date', 'end_date', 'status')
    list_filter = ('status',)