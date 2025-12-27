from django.contrib import admin
from .models import User, Teacher, TeacherGroup

admin.site.register(User)
admin.site.register(Teacher)
admin.site.register(TeacherGroup)
