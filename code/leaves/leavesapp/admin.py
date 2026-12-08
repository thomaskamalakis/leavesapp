from django.contrib import admin
from .models import Department, LimitClass, Employee, Holiday, Leave, Child, Scope

# Register your models here.
admin.site.register(Department)
admin.site.register(LimitClass)
admin.site.register(Employee)
admin.site.register(Holiday)
admin.site.register(Leave)
admin.site.register(Child)
admin.site.register(Scope)
