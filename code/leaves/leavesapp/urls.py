from django.urls import path
from . import views

app_name = "leavesapp"
urlpatterns = [
    path("", views.index, name="index"),

    # Employee Model URLs
    path('hr/employees', views.employees.as_view(), name="employee_list"),
    path('hr/employee/<int:pk>/detail/', views.employee_detail.as_view(), name='employee_detail'),
    path('hr/employee/<int:pk>/delete/', views.employee_delete, name='employee_delete'),
    path('hr/employee/create/', views.employee_create.as_view(), name='employee_create'),
    path('hr/employees/<int:pk>/review/', views.hr_review_employee, name='hr_review_employee'),
    
    # Child Model URLs
    path('hr/children', views.children.as_view(), name="children_list"),
    path('hr/child/<int:pk>/detail/', views.child_detail.as_view(), name='child_detail'),
    path('hr/child/<int:pk>/delete/', views.child_delete, name='child_delete'),
    path('hr/child/create/', views.child_create.as_view(), name='child_create'),
    
    # Department Model URLs
    path('hr/departments', views.departments.as_view(), name="department_list"),
    path('hr/department/<int:pk>/detail/', views.department_detail.as_view(), name='department_detail'),
    path('hr/department/<int:pk>/delete/', views.department_delete, name='department_delete'),
    path('hr/department/create/', views.department_create.as_view(), name='department_create'),
    
    # Department Model URLs
    path('hr/limitclasses', views.limitclasses.as_view(), name="limitclass_list"),
    path('hr/limitclass/<int:pk>/detail/', views.limitclass_detail.as_view(), name='limitclass_detail'),
    path('hr/limitclass/<int:pk>/delete/', views.limitclass_delete, name='limitclass_delete'),
    path('hr/limitclass/create/', views.limitclass_create.as_view(), name='limitclass_create'),

    # Holiday Model URLs
    path('hr/holidays', views.holidays.as_view(), name="holiday_list"),
    path('hr/holiday/<int:pk>/detail/', views.holiday_detail.as_view(), name='holiday_detail'),
    path('hr/holiday/<int:pk>/delete/', views.holiday_delete, name='holiday_delete'),
    path('hr/holiday/create/', views.holiday_create.as_view(), name='holiday_create'),

    # Leave HR views
    # path('hr/leaves/', views.hr_leaves.as_view(), name="hr_leave_list"),    
    path('hr/leave/create/<str:ltype>', views.hr_leave_create, name='hr_leave_create'),
    path('hr/leave/<int:pk>/detail/', views.hr_leave_detail, name='hr_leave_detail'),    
    path('hr/leave/<int:pk>/delete/', views.leave_delete, name='leave_delete'),
    
    # HR landing page
    path('hr/', views.hr_view, name="hr_view"),
    

    # Delete URL for employee leave
    path('leave/<int:pk>/delete/', views.emp_leave_delete, name='emp_leave_delete'),

    # Stats
    path('hr/stats/', views.stats_view, name='stats'),
    path('hr/export/timeoff/thisyear', views.timeoff_employees_this_year, name='timeoff_employees_this_year'),
    path('hr/export/timeoff/lastyear', views.timeoff_employees_last_year, name='timeoff_employees_last_year'),

    # Stats
    # Timeoff leaves
    path('timeoff/create/<int:year>', views.timeoff_create, name='timeoff_create'),
    path('timeoff/<int:pk>/detail/', views.timeoff_detail, name='timeoff_detail'),
    
    # Timeoff leaves
    path('sickbydec/create/', views.sick_by_dec_create, name='sick_by_dec_create'),
    path('sickbydec/<int:pk>/detail/', views.sick_by_dec_detail, name='sick_by_dec_detail'),
    
    # Sick Leave URLs
    path('sickleave/create/', views.sick_create, name='sick_create'),
    path('sickleave/<int:pk>/detail/', views.sick_detail, name='sick_detail'),
    
    # Hourly Leave URLs
    path('hourly/create/', views.hourly_create, name='hourly_create'),
    path('hourly/<int:pk>/detail/', views.hourly_detail, name='hourly_detail'),

    # Parental Leave URLs
    path('parental/create/', views.parental_create, name='parental_create'),
    path('parental/<int:pk>/detail/', views.parental_detail, name='parental_detail'),

    # Special Leave URLs
    path('special/create/', views.special_create, name='special_create'),
    path('special/<int:pk>/detail/', views.special_detail, name='special_detail'),

    # Approve List URLs
    path('review/list/', views.approve.as_view(), name='approve_list'),
    path('review/approve/<int:pk>', views.approve_leave, name='approve_leave'),
    path('review/reject/<int:pk>', views.reject_leave, name='reject_leave'),
    path('review/timeoff/<int:pk>', views.review_timeoff, name='review_timeoff'),
    path('review/sickleave/<int:pk>', views.review_sick, name='review_sick'),
    path('review/sickbydecleave/<int:pk>', views.review_sick_by_dec, name='review_sick_by_dec'),
    path('review/hourly/<int:pk>', views.review_hourly, name='review_hourly'),
    path('review/parental/<int:pk>', views.review_parental, name='review_parental'),
    path('review/special/<int:pk>', views.review_special, name='review_special'),
    path('review/employee/<int:pk>', views.review_employee, name='review_employee'),
    path('review/<int:pk>/<str:decision>', views.process_leave, name ='process_leave'),

    # Profile URLs
    path('profile/', views.profile, name='profile'),
    path('profile/info/', views.employee_info, name='employee_info'),
    path('logout', views.logout_view, name='logout'),

    # Autocomplete URLs
    path('hr/department-autocomplete/', views.DepartmentAutocomplete.as_view(), name='department-autocomplete'),
    path('hr/employee-autocomplete/', views.EmployeeAutocomplete.as_view(), name='employee-autocomplete'), 
    path('hr/limitclass-autocomplete/', views.LimitClassAutocomplete.as_view(), name='limitclass-autocomplete'), 

    # Ajax-related URLs
    path('ajax/calcworkingdays', views.calcworkingdays, name='calcworkingdays'),
                  
]
