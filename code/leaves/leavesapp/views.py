from django.forms.models import model_to_dict
from django.shortcuts import render, get_object_or_404, redirect
from django.conf import settings
from django.http import JsonResponse, HttpResponseNotFound, HttpResponse
from bootstrap_datepicker_plus.widgets import DatePickerInput
from django.views import generic
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth import logout
from django.contrib.auth.models import Permission
from django.urls import reverse_lazy
from .models import Employee, Department, LimitClass, Holiday, Leave, Child, working_days, Scope
from .forms import (EmployeeForm, DepartmentForm, LimitClassForm, 
                    HolidayForm, LeaveForm, TimeOffForm, 
                    DetailTimeOffForm, SickForm, DetailSickForm, DetailSickByDeclarationForm,
                    HourlyForm, DetailHourlyForm, CommentForm, ParentalForm,
                    leave_detail_form, StatsForm, SpecialForm,
                    DetailSpecialForm, ChildForm, SickByDeclarationForm, DetailSickByDeclarationForm)

from dal import autocomplete
from django.contrib.auth.decorators import login_required, user_passes_test
import datetime
from .models import working_days
from .mailer import just_send_email, notify_for_leave, notify_for_decision
import csv
from django.contrib.auth.views import LoginView
from datetime import date

def hr_check(user):
    return user.has_perm('leavesapp.full_hr') or user.has_perm('leavesapp.department_hr')

def full_hr_check(user):
    return user.has_perm('leavesapp.full_hr')

def is_employee(user):   
    return Employee.objects.filter(user=user).count() > 0


class AppLoginView(LoginView):

    redirect_authenticated_user = True

    def get_success_url(self):
        u = self.request.user
        if hr_check(u):
            return reverse_lazy('leavesapp:hr_view')
        else:
            return reverse_lazy('leavesapp:profile')
    
def index(request):
    """
    Index view
    """
    u = request.user
    if u.is_authenticated:
        print(hr_check(u))
        if hr_check(u):
            return redirect('leavesapp:hr_view')
        else:
            return redirect('leavesapp:profile')
    else:     
        return render(request, 'registration/index.html')

def convert_date(date_str):
    l = date_str.split("-")
    year = l[2]
    month = l[1]
    day = l[0]
    return datetime.date(year = int(year), month = int(month), day = int(day) )

def calcworkingdays(request):
    """
    View for calculating working days
    """
    date_start = request.GET.get('date_start', None)
    date_end = request.GET.get('date_end', None)
    if (date_start is not None) and (date_end is not None):
        try:
          date_start = convert_date(date_start)
          date_end = convert_date(date_end)
          result = working_days(date_start, date_end)
        except IndexError:
          result = 0
    else:
        result = 0
    return JsonResponse({'result': result})

class DepartmentAutocomplete(autocomplete.Select2QuerySetView):
    def get_queryset(self):
        
        #qs = Department.objects.all()
        qs = Scope.objects.get_user_scopes(self.request.user).all()
        if self.q:
            qs = qs.filter(title__contains=self.q)
        
        return qs
    

class EmployeeAutocomplete(UserPassesTestMixin, LoginRequiredMixin, autocomplete.Select2QuerySetView):
    def test_func(self):
        return hr_check(self.request.user)
    
    def get_queryset(self):
        # qs = Employee.objects.all()
        qs = Scope.objects.get_user_employees(self.request.user).all()
        
        if self.q:
            qs = qs.filter(display_name__contains=self.q)
        
        return qs

class LimitClassAutocomplete(autocomplete.Select2QuerySetView):
    def test_func(self):
        return hr_check(self.request.user)
    
    def get_queryset(self):
        qs = LimitClass.objects.all()
        if self.q:
            qs = qs.filter(title__contains=self.q)
        
        return qs

"""
Employee Views
"""           

class employees(UserPassesTestMixin, LoginRequiredMixin, generic.ListView):
    template_name = "leavesapp/employee_list.html"
    context_object_name = "employees"
    def test_func(self):
        return hr_check(self.request.user)

    def get_queryset(self):
        return Employee.objects.filter_by_hr_user(self.request.user).order_by("display_name")

class employee_detail(UserPassesTestMixin, LoginRequiredMixin, generic.UpdateView):
    model = Employee
    template_name = "leavesapp/employee_update.html"
    form_class = EmployeeForm
    success_url = reverse_lazy('leavesapp:employee_list')

    def test_func(self):
        allowed_deps = Scope.objects.get_user_scopes(self.request.user).all()       
        return ( hr_check(self.request.user) and (self.get_object().department in allowed_deps) ) or self.request.user.has_perm('leavesapp.full_hr')
    
class employee_create(UserPassesTestMixin, LoginRequiredMixin, generic.CreateView):
    model = Employee
    template_name = "leavesapp/employee_create.html"
    form_class = EmployeeForm
    success_url = reverse_lazy('leavesapp:employee_list') #'/leaves/hr/employees'

    def get_form(self):
       form = super().get_form()
       allowed_deps = Scope.objects.get_user_scopes(self.request.user).all()
       print(allowed_deps)
       form.fields['department'].queryset = allowed_deps
       return form
    
    def test_func(self):
        return hr_check(self.request.user)  

@login_required
@user_passes_test(hr_check)    
def employee_delete(request, pk):
    obj = get_object_or_404(Employee, pk=pk)
    obj.delete()
    return redirect('leavesapp:employee_list')

"""
Children Views
"""
class children(UserPassesTestMixin, LoginRequiredMixin, generic.ListView):
    template_name = "leavesapp/children_list.html"
    context_object_name = "children"
    def test_func(self):
        return hr_check(self.request.user)

    def get_queryset(self):
        return Child.objects.filter_by_hr_user(self.request.user).order_by("surname")
    
class child_create(UserPassesTestMixin, LoginRequiredMixin, generic.CreateView):
    model = Child
    template_name = "leavesapp/child_create.html"
    form_class = ChildForm
    success_url = reverse_lazy('leavesapp:children_list') #'/leaves/hr/employees'

    def test_func(self):
        return hr_check(self.request.user)  
    

class child_detail(UserPassesTestMixin, LoginRequiredMixin, generic.UpdateView):
    model = Child
    template_name = "leavesapp/child_update.html"
    form_class = ChildForm
    success_url = reverse_lazy('leavesapp:children_list')

    def test_func(self):
        allowed_deps = Scope.objects.get_user_scopes(self.request.user).all()
        parents = self.get_object().parents.all()
        parents_in_scope = [x for x in parents if x.department in allowed_deps]
        return hr_check(self.request.user) and ( len(parents_in_scope) > 0)
        
@login_required
@user_passes_test(hr_check)    
def child_delete(request, pk):
    obj = get_object_or_404(Child, pk=pk)
    obj.delete()
    return redirect('leavesapp:children_list')

"""
Department Views
"""

class departments(UserPassesTestMixin, LoginRequiredMixin, generic.ListView):
    template_name = "leavesapp/department_list.html"
    context_object_name = "departments"
    def test_func(self):
        return full_hr_check(self.request.user)

    def get_queryset(self):
        return Department.objects.order_by("title")

class department_detail(UserPassesTestMixin, LoginRequiredMixin, generic.UpdateView):
    model = Department
    template_name = "leavesapp/department_update.html"
    form_class = DepartmentForm
    success_url = reverse_lazy('leavesapp:department_list')

    def test_func(self):
        return full_hr_check(self.request.user)

class department_create(UserPassesTestMixin, LoginRequiredMixin, generic.CreateView):
    model = Department
    template_name = "leavesapp/department_create.html"
    form_class = DepartmentForm
    success_url = reverse_lazy('leavesapp:department_list')

    def test_func(self):
        return full_hr_check(self.request.user)

@login_required
@user_passes_test(hr_check)    
def department_delete(request, pk):
    obj = get_object_or_404(Department, pk=pk)
    obj.delete()
    return redirect('leavesapp:department_list')

"""
Limitclass Views
"""

class limitclasses(UserPassesTestMixin, LoginRequiredMixin, generic.ListView):
    template_name = "leavesapp/limitclass_list.html"
    context_object_name = "limitclasses"
    def test_func(self):
        return full_hr_check(self.request.user)

    def get_queryset(self):
        return LimitClass.objects.order_by("title")

class limitclass_detail(UserPassesTestMixin, LoginRequiredMixin, generic.UpdateView):
    model = LimitClass
    template_name = "leavesapp/limitclass_update.html"
    form_class = LimitClassForm
    success_url = reverse_lazy('leavesapp:limitclass_list')

    def test_func(self):
        return full_hr_check(self.request.user)

class limitclass_create(UserPassesTestMixin, LoginRequiredMixin, generic.CreateView):
    model = LimitClass
    template_name = "leavesapp/limitclass_create.html"
    form_class = LimitClassForm
    success_url = reverse_lazy('leavesapp:limitclass_list')

    def test_func(self):
        return full_hr_check(self.request.user)

@login_required
@user_passes_test(hr_check)    
def limitclass_delete(request, pk):
    obj = get_object_or_404(LimitClass, pk=pk)
    obj.delete()
    return redirect('leavesapp:limitclass_list')    

"""
Holiday Views
"""

class holidays(UserPassesTestMixin, LoginRequiredMixin, generic.ListView):
    template_name = "leavesapp/holiday_list.html"
    context_object_name = "holidays"
    def test_func(self):
        return full_hr_check(self.request.user)

    def get_queryset(self):
        return Holiday.objects.order_by("-date")

class holiday_detail(UserPassesTestMixin, LoginRequiredMixin, generic.UpdateView):
    model = Holiday
    template_name = "leavesapp/holiday_update.html"
    form_class = HolidayForm
    success_url = reverse_lazy('leavesapp:holiday_list')

    def get_form(self):
        form = super().get_form()
        form.fields['date'].widget = DatePickerInput()
        return form

    def test_func(self):
        return full_hr_check(self.request.user)

class holiday_create(UserPassesTestMixin, LoginRequiredMixin, generic.CreateView):
    model = Holiday
    template_name = "leavesapp/holiday_create.html"
    form_class = HolidayForm
    success_url = reverse_lazy('leavesapp:holiday_list')

    def test_func(self):
        return full_hr_check(self.request.user)

@login_required
@user_passes_test(hr_check)    
def holiday_delete(request, pk):
    obj = get_object_or_404(Holiday, pk=pk)
    obj.delete()
    return redirect('leavesapp:holiday_list')  

"""
Generic Leave Creation Views
"""

# class hr_leaves(UserPassesTestMixin, LoginRequiredMixin, generic.ListView):
#     template_name = "leavesapp/hr_leave_list.html"
#     context_object_name = "leaves"
#     def test_func(self):
#         return hr_check(self.request.user)

#     def get_queryset(self):
#         return Leave.objects.order_by("-created_date")

class hr_leave_create(UserPassesTestMixin, LoginRequiredMixin, generic.CreateView):
    model = Leave
    template_name = "leavesapp/hr_leave_create.html"
    form_class = LeaveForm
    success_url = reverse_lazy('leavesapp:hr_leave_list')

    def get_form(self):
        form = super().get_form()
        form.fields['start'].widget = DatePickerInput()
        form.fields['end'].widget = DatePickerInput()
        return form
    
    def test_func(self):
        return hr_check(self.request.user)

@login_required
@user_passes_test(hr_check)    
def hr_leave_detail(request, pk):

    # check to see leave type
    allowed_deps = Scope.objects.get_user_scopes(request.user).all()
    leave = get_object_or_404(Leave, pk=pk, applicant_department__in = allowed_deps)
    if request.method == 'POST':
        form = leave_detail_form(request.POST, request.FILES, 
                                 leave_type = leave.leave_type, disabled=False)
        
        if form.is_valid():
            obj = form.save(commit=False)
            obj.pk = leave.pk
            obj.id = leave.id
            obj.leave_type = leave.leave_type
            obj.save()
            return redirect('leavesapp:hr_view')
        else:
            return render(request, 'leavesapp/hr_leave_update.html', context ={'form' : form} )
    else:
        form = leave_detail_form(instance=leave, leave_type = leave.leave_type, disabled=False)
        return render(request, 'leavesapp/hr_leave_update.html', context ={'form' : form} )

@login_required
@user_passes_test(hr_check)    
def hr_leave_create(request, ltype):
    if ltype == 'timeoff':
       leave_type = Leave.TIMEOFF_LEAVE
    elif ltype == 'sickleave':
        leave_type = Leave.SICK_LEAVE
    elif ltype == 'hourly':
        leave_type = Leave.HOURLY_LEAVE
    elif ltype == 'parental':
        leave_type = Leave.PARENTAL_LEAVE
    elif ltype == 'special':
        leave_type = Leave.SPECIAL_LEAVE
    elif ltype == 'sickbydec':
        leave_type = Leave.SICK_BY_DEC_LEAVE
    else:
        return HttpResponseNotFound()
        
    if request.method == 'POST':
        form = leave_detail_form(request.POST, request.FILES, 
                                 leave_type = leave_type, disabled=False)
        
        if form.is_valid():
            obj = form.save(commit=False)
            obj.leave_type = leave_type
            obj.save()
            return redirect('leavesapp:hr_view')
        else:
            return render(request, 'leavesapp/hr_leave_create.html', context ={'form' : form,
                                                                               'picker_fields' : ['start', 'end']} )
    else:
        form = leave_detail_form(leave_type = leave_type, disabled=False)
        return render(request, 'leavesapp/hr_leave_create.html', context ={'form' : form,
                                                                               'picker_fields' : ['start', 'end']} )

@login_required
@user_passes_test(hr_check)    
def leave_delete(request, pk):
    allowed_deps = Scope.objects.get_user_scopes(request.user).all()
    leave = get_object_or_404(Leave, pk=pk, applicant_department__in = allowed_deps)
    leave.delete()
    return redirect('leavesapp:hr_view')  

def export_leave_set(s):
    
    response = HttpResponse(
        content_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="export.csv"'},
    )

    writer = csv.writer(response, delimiter=';', quoting = csv.QUOTE_ALL)        
    for i, leave in enumerate(s):
        obj = model_to_dict(leave)
        d = {
            'applicant' : obj.get('applicant.display_name', ''),
            'created_date' : obj.get('created_date', ''),
            'approved_by' : obj.get('approved_by.display_name', ''),
            'approved_date' : obj.get('approved_date', ''),
            'leave_type' : obj.get('leave_type', ''),
            'status' : obj.get('status', ''),
            'comments_applicant' : obj.get('comments_applicant', ''),
            'comments_decision' : obj.get('comments_decision', ''),
            'number_of_days' : obj.get('number_of_days', ''),
            'number_of_hours' : obj.get('number_of_hours', ''),
            'start' : obj.get('start', ''),
            'end' : obj.get('end', ''),
            'reference_year' : obj.get('reference_year', ''),
            'reference_month' : obj.get('reference_month', ''),
            'sub_type' : obj.get('sub_type', ''),
            
        }
        if i==0:
            writer.writerow(d.keys())
        l = [d[k] for k in d.keys()]
        writer.writerow(l)

    return response

"""
Export list of employees and remaining timeoff
"""

@login_required
@user_passes_test(full_hr_check)

def timeoff_employees_this_year(request):
    
    response = HttpResponse(
        content_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="export.csv"'},
    )

    year = datetime.datetime.now().year
    employees = Employee.objects.all()
    employee_data = []
    for e in employees:
        
        try:
            taken = e.timeoff_taken(year)
            limit = e.limit_class.this_year_max
            left = limit - taken
            employee_data.append({
                'Όνομα' : e.given_name,
                'Επώνυμο' : e.surname,
                'Πατρώνυμο' : e.fathers_name,
                'Τμήμα' : e.department.title,
                'Έτος Αναφοράς': year,
                'Εγκεκριμένες' : taken,
                'Όριο' : e.limit_class.this_year_max,
                'Υπόλοιπο' : left
            })
        except AttributeError:
            employee_data.append({
                'Όνομα' : e.given_name,
                'Επώνυμο' : e.surname
            })


    writer = csv.DictWriter(response, fieldnames=employee_data[0].keys())
    writer.writeheader()
    writer.writerows(employee_data)

    return response


def timeoff_employees_last_year(request):
    
    response = HttpResponse(
        content_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="export.csv"'},
    )

    year = datetime.datetime.now().year-1
    employees = Employee.objects.all()
    employee_data = []
    for e in employees:
        
        try:
            taken = e.timeoff_taken(year)
            limit = e.limit_class.last_year_max
            left = limit - taken
            employee_data.append({
                'Όνομα' : e.given_name,
                'Επώνυμο' : e.surname,
                'Πατρώνυμο' : e.fathers_name,
                'Τμήμα' : e.department.title,
                'Έτος Αναφοράς': year,
                'Εγκεκριμένες' : taken,
                'Όριο' : e.limit_class.last_year_max,
                'Υπόλοιπο' : left
            })
        except AttributeError:
            employee_data.append({
                'Όνομα' : e.given_name,
                'Επώνυμο' : e.surname
            })


    writer = csv.DictWriter(response, fieldnames=employee_data[0].keys())
    writer.writeheader()
    writer.writerows(employee_data)

    return response


"""
Stats View
"""
@login_required
@user_passes_test(hr_check)


def stats_view(request):

    if request.method == 'POST':
            
        form = StatsForm(request.POST)

        if form.is_valid():
            print(form.cleaned_data)
            employee = form.cleaned_data.get('display_name')
            month = form.cleaned_data.get('reference_month')
            year = form.cleaned_data.get('reference_year')
            leave_type = form.cleaned_data.get('leave_type')
            status = form.cleaned_data.get('status')
            subm_start = form.cleaned_data.get('subm_start')
            subm_end = form.cleaned_data.get('subm_end')
            stats, leaves = Leave.objects.stats(employee = employee, year = year, month = month,
                                                status = status, leave_type = leave_type, 
                                                subm_start = subm_start, subm_end = subm_end,
                                                hr_user = request.user)
            leaves = leaves.order_by('-start')
            if 'search' in request.POST:   
                return render(request, 'leavesapp/stats.html', 
                            context={'form' : form, 'stats' : stats, 'leaves' : leaves})
            elif 'export' in request.POST:
                return export_leave_set(leaves)
        else:
            return render(request, 'leavesapp/stats.html', 
                          context={'form' : form})
    else:   
        form = StatsForm()
        return render(request, 'leavesapp/stats.html', context={'form' : form})

"""
HR landing view
"""
@login_required
@user_passes_test(hr_check)   
def hr_view(request):
    leaves = Leave.objects.filter_by_hr_user(request.user).order_by('-start')[:50]
    # Leave.objects.filter_by_deps(request.user).order_by('-created_date')[:50]
    return render(request, 'leavesapp/hr_landing.html', context={'leaves' : leaves})

"""
TimeOff Views
"""

@login_required
@user_passes_test(is_employee)    
def timeoff_create(request, year):
    
    # Get employee
    employee = get_object_or_404(Employee, user=request.user)
    
    # Get current year
    year_now = datetime.datetime.now().year
    
    # Get limits for the year in question. If year is not this one or the previous return 404

    month = settings.LAST_YEAR_LEAVES_ALLOWED_UNTIL['month']
    day = settings.LAST_YEAR_LEAVES_ALLOWED_UNTIL['day']

    if year == year_now - 1:
        today = date.today()
        declaration_limit = date(year_now, month, day)
        if today > declaration_limit:
            return render(request, 'leavesapp/message_error.html', 
                      context = {'msg' : f'Δεν μπορείτε να δηλώσετε άδεια προηγούμενου έτους, μετά την {day} / {month} του επόμενου έτοιυς.'} )
    

    if year == year_now:
        limit = employee.limit_class.this_year_max
    elif year == year_now - 1:
        limit = employee.limit_class.last_year_max
    else:
        return HttpResponseNotFound();

    # Check if employee has any outstanding applications
    if employee.timeoff_pending() > 0:
        return render(request, 'leavesapp/message_error.html', 
                      context = {'msg' : 'Έχετε ήδη μία εκκρεμούσα αίτηση κανονικής άδειας.',
                                 'msg_explain' : 'Θα πρέπει η προηγούμενη αίτηση σας να εγκριθεί ή να απορριφθεί πριν προχωρήσετε σε νέα αίτηση.'})
    

    # Get employee approved leave
    taken = employee.timeoff_taken(year)

    # Check if employee has any days left
    if taken >= limit:
        return render(request, 'leavesapp/message_error.html', 
                      context = {'msg' : 'Έχετε συμπληρώσει το όριο των ημερών κανονικής άδειας.',
                                 'msg_explain' : 'Για το έτος %d το όριο σας είναι %d ημέρες' %(year, limit)})
    
    requested_days = 0
    
    if request.method == 'POST':
        form = TimeOffForm(request.POST)
        
        # pass the limits and the approved leave days to the form
        form.year = year
        form.limit = limit
        form.taken = taken

        # Check to see whether the form is valid an adjust instance fields accordingly
        if form.is_valid():
            leave = form.save(commit=False)
            leave.leave_type = Leave.TIMEOFF_LEAVE
            leave.status = Leave.PENDING
            leave.applicant = employee
            leave.reference_year = year
            leave.save()
            notify_for_leave(leave)
            return redirect('leavesapp:profile') 
        
        try:
            requested_days = working_days(form.cleaned_data['start'], form.cleaned_data['end'])
        except KeyError:
            requested_days = 0
        
    else:
        form = TimeOffForm()
    
    return render(request, 'leavesapp/timeoff_create.html', {'form' : form, 'approved' : taken, 'year': year, 
                                                             'limit' : limit, 'left' : limit-taken, 'requested_days' : requested_days})

@login_required
@user_passes_test(is_employee)
def timeoff_detail(request, pk):
    employee = get_object_or_404(Employee, user=request.user)
    leave = get_object_or_404(Leave, pk=pk, applicant=employee, leave_type = Leave.TIMEOFF_LEAVE)
    form = DetailTimeOffForm(instance=leave)
    return render(request, 'leavesapp/leave_detail.html', context ={'form' : form, 
                                                                      'can_delete' : leave.status == Leave.PENDING })
"""
Sick By Declaration Leaves Views
"""
def sick_by_dec_create(request):
    
    # Get employee
    employee = get_object_or_404(Employee, user=request.user)
    
    # Get current year
    year = datetime.datetime.now().year
    
    # Get limits for the sick leaves    
    limit = employee.sick_by_dec_max(year)

    # Check if employee has any outstanding applications
    if employee.sick_by_dec_pending() > 0:
        return render(request, 'leavesapp/message_error.html', 
                      context = {'msg' : 'Έχετε ήδη μία εκκρεμούσα αίτηση αναρρωτικής άδειας με ΥΔ.',
                                 'msg_explain' : 'Θα πρέπει η προηγούμενη αίτηση σας να εγκριθεί ή να απορριφθεί πριν προχωρήσετε σε νέα αίτηση.'})
    
    # Get employee approved leave
    taken = employee.sick_by_dec_taken(year)

    # Check if employee has any days left
    if taken >= limit:
        return render(request, 'leavesapp/message_error.html', 
                      context = {'msg' : 'Έχετε συμπληρώσει το όριο των ημερών αναρρωτικής άδειας με ΥΔ. εντός του έτους.',
                                 'msg_explain' : 'Το όριο σας είναι %d ημέρες δεδομένου και των υπόλοιπων αναρρωτικών σας αδειών.' %limit})
    
    if request.method == 'POST':
        print(request.FILES)
        form = SickByDeclarationForm(request.POST, request.FILES)
        
        # pass the limits and the approved leave days to the form
        form.year = year
        form.limit = limit
        form.taken = taken

        # Check to see whether the form is valid an adjust instance fields accordingly
        if form.is_valid():
            leave = form.save(commit=False)
            leave.leave_type = Leave.SICK_BY_DEC_LEAVE
            leave.status = Leave.PENDING
            leave.applicant = employee
            leave.reference_year = year
            leave.save()
            notify_for_leave(leave)           
            return redirect('leavesapp:profile') 
        
    else:
        form = SickByDeclarationForm()
    
    return render(request, 'leavesapp/sick_by_dec_create.html', {'form' : form, 'approved' : taken, 'year': year, 
                                                                 'limit' : limit, 'left' : limit-taken})

@login_required
@user_passes_test(is_employee)
def sick_by_dec_detail(request, pk):
    employee = get_object_or_404(Employee, user=request.user)
    leave = get_object_or_404(Leave, pk=pk, applicant=employee, leave_type = Leave.SICK_BY_DEC_LEAVE)
    form = DetailSickByDeclarationForm(instance=leave)
    return render(request, 'leavesapp/leave_detail.html', context ={'form' : form, 
                                                                      'can_delete' : leave.status == Leave.PENDING })

"""
Sick Leave Views
"""
@login_required
@user_passes_test(is_employee)    
def sick_create(request):
    
    employee = get_object_or_404(Employee, user=request.user)
    
    if request.method == 'POST':
        form = SickForm(request.POST, request.FILES)
        
        if form.is_valid():
            leave = form.save(commit=False)
            leave.leave_type = Leave.SICK_LEAVE
            leave.status = Leave.PENDING
            leave.applicant = employee
            leave.reference_year = datetime.datetime.now().year
            leave.save()
            notify_for_leave(leave)
            return redirect('leavesapp:profile')
               
    else:
        form = SickForm()
    
    return render(request, 'leavesapp/sick_create.html', {'form' : form})


@login_required
@user_passes_test(is_employee)
def sick_detail(request, pk):
    employee = get_object_or_404(Employee, user=request.user)
    leave = get_object_or_404(Leave, pk=pk, applicant=employee, leave_type = Leave.SICK_LEAVE)
    form = DetailSickForm(instance=leave)
    return render(request, 'leavesapp/leave_detail.html', context ={'form' : form, 
                                                                    'can_delete' : leave.status == Leave.PENDING })

"""
Hourly views
"""
@login_required
@user_passes_test(is_employee)    
def hourly_create(request):
    
    # Get employee
    employee = get_object_or_404(Employee, user=request.user)
    
    # If employee has pending leaves do not proceed
    if employee.hourly_pending() > 0:
        return render(request, 'leavesapp/message_error.html', 
                      context = {'msg' : 'Έχετε ήδη μία εκκρεμούσα αίτηση ωραίας άδειας.',
                                 'msg_explain' : 'Θα πρέπει η προηγούμενη αίτηση σας να εγκριθεί ή να απορριφθεί πριν προχωρήσετε σε νέα αίτηση.'})
        
    # Get current year & month
    current_year = datetime.datetime.now().year
    current_month = datetime.datetime.now().month
    next_month = current_month + 1   # notice that this is wrong for Decemeber but it does not matter since employee can not take a leave next year

    # Get current and next months taken leave
    taken_this_month = employee.hourly_taken(current_month, current_year)
    taken_next_month = employee.hourly_taken(next_month, current_year)

    # Get monthly limit
    limit = employee.limit_class.hourly_max

    if request.method == 'POST':
        form = HourlyForm(request.POST)
        
        # pass the limits and the approved leave hours to the form
        form.taken_this_month = taken_this_month
        form.taken_next_month = taken_next_month
        form.limit = limit

        # Check to see whether the form is valid an adjust instance fields accordingly
        if form.is_valid():
            leave = form.save(commit=False)
            leave.leave_type = Leave.HOURLY_LEAVE
            leave.status = Leave.PENDING
            leave.applicant = employee
            leave.save()
            
            # send email notification
            notify_for_leave(leave)            
            return redirect('leavesapp:profile') 
        
    else:
        form = HourlyForm()
    
    return render(request, 'leavesapp/hourly_create.html', {'form' : form })

@login_required
@user_passes_test(is_employee)
def hourly_detail(request, pk):
    employee = get_object_or_404(Employee, user=request.user)
    leave = get_object_or_404(Leave, pk=pk, applicant=employee, leave_type = Leave.HOURLY_LEAVE)
    form = DetailHourlyForm(instance=leave)
    return render(request, 'leavesapp/leave_detail.html', context ={'form' : form, 
                                                                      'can_delete' : leave.status == Leave.PENDING })   


"""
Parental views
"""

@login_required
@user_passes_test(is_employee)    
def parental_create(request):
    
    # Get employee
    employee = get_object_or_404(Employee, user=request.user)
    
    # If employee has pending leaves do not proceed
    if employee.parental_pending() > 0:
        return render(request, 'leavesapp/message_error.html', 
                      context = {'msg' : 'Έχετε ήδη μία εκκρεμούσα γονικής άδειας.',
                                 'msg_explain' : 'Θα πρέπει η προηγούμενη αίτηση σας να εγκριθεί ή να απορριφθεί πριν προχωρήσετε σε νέα αίτηση.'})
        
    # Get current year & month
    current_year = datetime.datetime.now().year
    current_month = datetime.datetime.now().month
    next_month = current_month + 1   # notice that this is wrong for Decemeber but it does not matter since employee can not take a leave next year

    # Get current and next months taken leave
    taken_this_year = employee.parental_taken(current_year) 
    
    # Get monthly limit
    limit = employee.parental_max()

    if request.method == 'POST':
        form = ParentalForm(request.POST, request.FILES)
        
        # pass the limits and the approved leave hours to the form
        form.taken_this_year = taken_this_year
        form.limit = limit

        # Check to see whether the form is valid an adjust instance fields accordingly
        if form.is_valid():
            leave = form.save(commit=False)
            leave.leave_type = Leave.PARENTAL_LEAVE
            leave.status = Leave.PENDING
            leave.applicant = employee
            leave.save()

            # send email notification
            notify_for_leave(leave)            
            return redirect('leavesapp:profile') 
        
    else:
        form = ParentalForm()
    
    return render(request, 'leavesapp/parental_create.html', {'form' : form })

@login_required
@user_passes_test(is_employee)
def parental_detail(request, pk):
    employee = get_object_or_404(Employee, user=request.user)
    leave = get_object_or_404(Leave, pk=pk, applicant=employee, leave_type = Leave.PARENTAL_LEAVE)
    form = DetailHourlyForm(instance=leave)
    return render(request, 'leavesapp/leave_detail.html', context ={'form' : form, 
                                                                      'can_delete' : leave.status == Leave.PENDING })   


"""
Special Leave Views
"""

@login_required
@user_passes_test(is_employee)    
def special_create(request):
    
    employee = get_object_or_404(Employee, user=request.user)
    
    if request.method == 'POST':
        form = SpecialForm(request.POST, request.FILES, employee=employee)
        
        if form.is_valid():
            leave = form.save(commit=False)
            leave.leave_type = Leave.SPECIAL_LEAVE
            leave.status = Leave.PENDING
            leave.applicant = employee
            leave.reference_year = datetime.datetime.now().year
            leave.save()
            notify_for_leave(leave) 
            return redirect('leavesapp:profile')
               
    else:
        form = SpecialForm(employee=employee)
    
    return render(request, 'leavesapp/special_create.html', {'form' : form})

@login_required
@user_passes_test(is_employee)
def special_detail(request, pk):
    employee = get_object_or_404(Employee, user=request.user)
    leave = get_object_or_404(Leave, pk=pk, applicant=employee, leave_type = Leave.SPECIAL_LEAVE)
    form = DetailSpecialForm(instance=leave, employee=employee)
    return render(request, 'leavesapp/leave_detail.html', context ={'form' : form, 
                                                                      'can_delete' : leave.status == Leave.PENDING })   

"""
View for employee deleting his application
"""
@login_required
@user_passes_test(is_employee)
def emp_leave_delete(request, pk):
    employee = get_object_or_404(Employee, user=request.user)
    obj = get_object_or_404(Leave, pk=pk, applicant=employee)
    obj.delete()
    return redirect('leavesapp:profile')
    
"""
Approve View
"""

class approve(UserPassesTestMixin, LoginRequiredMixin, generic.ListView):
    template_name = "leavesapp/approve_list.html"
    context_object_name = "leaves"
    
    def test_func(self):
        return is_employee(self.request.user)

    def get_queryset(self):
        user = self.request.user
        employee = Employee.objects.get(user = self.request.user)
        pending_leaves = Leave.objects.filter(must_inform = employee , status = Leave.PENDING).order_by("-created_date")
        past_leaves = Leave.objects.filter(must_inform = employee).exclude(status = Leave.PENDING).order_by("-created_date")
        return {'pending' : pending_leaves, 'past' : past_leaves, 'user' : user}


"""
Review views
"""
@login_required
@user_passes_test(is_employee)
def approve_leave(request, pk):
    print('Hello!')
    employee = get_object_or_404(Employee, user=request.user)
    obj = get_object_or_404(Leave, pk=pk, must_inform=employee)
    obj.status = Leave.APPROVED
    obj.save()
    print(employee)
    obj.approved_by = employee
    obj.save()
    
    return redirect('leavesapp:approve_list')

@login_required
@user_passes_test(is_employee)
def reject_leave(request, pk):
    employee = get_object_or_404(Employee, user=request.user)
    obj = get_object_or_404(Leave, pk=pk, must_inform=employee)
    obj.status = Leave.DECLINED
    obj.save()
    obj.approved_by = employee    
    obj.save()
    return redirect('leavesapp:approve_list')

@login_required
@user_passes_test(is_employee)
def review_hourly(request, pk):
    employee = get_object_or_404(Employee, user=request.user)
    leave = get_object_or_404(Leave, pk=pk, must_inform=employee, leave_type = Leave.HOURLY_LEAVE)
    form = DetailHourlyForm(instance=leave)
    
    if leave.status != Leave.PENDING:
        for k in form.fields:
            form.fields[k].disabled = True
    
    return render(request, 'leavesapp/leave_detail.html', context ={'form' : form, 
                                                                      'can_delete' : False, 'backlink' : reverse_lazy('leavesapp:approve_list') })
@login_required
@user_passes_test(is_employee)
def review_parental(request, pk):
    employee = get_object_or_404(Employee, user=request.user)
    leave = get_object_or_404(Leave, pk=pk, must_inform=employee, leave_type = Leave.PARENTAL_LEAVE)
    form = DetailHourlyForm(instance=leave)
    
    if leave.status != Leave.PENDING:
        for k in form.fields:
            form.fields[k].disabled = True
    
    return render(request, 'leavesapp/leave_detail.html', context ={'form' : form, 
                                                                      'can_delete' : False, 'backlink' : reverse_lazy('leavesapp:approve_list') })
@login_required
@user_passes_test(is_employee)
def review_timeoff(request, pk):
    employee = get_object_or_404(Employee, user=request.user)
    leave = get_object_or_404(Leave, pk=pk, must_inform=employee, leave_type = Leave.TIMEOFF_LEAVE)
    form = DetailTimeOffForm(instance=leave)
    
    if leave.status != Leave.PENDING:
        for k in form.fields:
            form.fields[k].disabled = True
    
    return render(request, 'leavesapp/leave_detail.html', context ={'form' : form, 
                                                                      'can_delete' : False, 'backlink' : reverse_lazy('leavesapp:approve_list') })
@login_required
@user_passes_test(is_employee)
def review_sick(request, pk):
    employee = get_object_or_404(Employee, user=request.user)
    leave = get_object_or_404(Leave, pk=pk, must_inform=employee, leave_type = Leave.SICK_LEAVE)
    form = DetailSickForm(instance=leave)
    
    if leave.status != Leave.PENDING:
        for k in form.fields:
            form.fields[k].disabled = True
    
    return render(request, 'leavesapp/leave_detail.html', context ={'form' : form, 
                                                                      'can_delete' : False, 'backlink' : reverse_lazy('leavesapp:approve_list') })
@login_required
@user_passes_test(is_employee)
def review_sick_by_dec(request, pk):
    employee = get_object_or_404(Employee, user=request.user)
    leave = get_object_or_404(Leave, pk=pk, must_inform=employee, leave_type = Leave.SICK_BY_DEC_LEAVE)
    form = DetailSickByDeclarationForm(instance=leave)
    
    if leave.status != Leave.PENDING:
        for k in form.fields:
            form.fields[k].disabled = True
    
    return render(request, 'leavesapp/leave_detail.html', context ={'form' : form, 
                                                                      'can_delete' : False, 'backlink' : reverse_lazy('leavesapp:approve_list') })

@login_required
@user_passes_test(is_employee)
def review_special(request, pk):
    employee = get_object_or_404(Employee, user=request.user)
    leave = get_object_or_404(Leave, pk=pk, must_inform=employee, leave_type = Leave.SPECIAL_LEAVE)
    form = DetailSpecialForm(instance=leave, employee=leave.applicant)
    
    if leave.status != Leave.PENDING:
        for k in form.fields:
            form.fields[k].disabled = True
    
    return render(request, 'leavesapp/leave_detail.html', context ={'form' : form, 
                                                                    'can_delete' : False, 'backlink' : reverse_lazy('leavesapp:approve_list') })

@login_required
@user_passes_test(is_employee)
def review_employee(request, pk):
    employee = get_object_or_404(Employee, pk = pk)
    curr_employee = get_object_or_404(Employee, user = request.user)
    if (curr_employee == employee) or (curr_employee == employee.department.supervisor) or (curr_employee == employee.department.above):
        return render(request, 'leavesapp/employee_info.html', context = {'employee' : employee, 'backlink' : reverse_lazy('leavesapp:approve_list')})
    else:
        return HttpResponse(status=401)

@login_required
@user_passes_test(hr_check)
def hr_review_employee(request, pk):
    employee = get_object_or_404(Employee, pk = pk)
    return render(request, 'leavesapp/hr_employee_info.html', context = {'employee' : employee, 'backlink' : reverse_lazy('leavesapp:employee_list')})


"""
Decision Leave Views
"""

@login_required
@user_passes_test(is_employee)
def process_leave(request, pk, decision):
    curr_employee = get_object_or_404(Employee, user = request.user)
    leave = get_object_or_404(Leave, pk = pk, status = Leave.PENDING, can_approve=curr_employee)
    
    if decision == 'approve':
        status = Leave.APPROVED
        title = 'Έγκριση Άδειας'
        action = 'Έγκριση'

    elif decision == 'decline':
        status = Leave.DECLINED
        title = 'Απόρριψη Άδειας'
        action = 'Απόρριψη'
    else:
        return HttpResponseNotFound()
        
    if request.method == 'POST':
        form = CommentForm(request.POST)

        if form.is_valid():
            comments_decision = form.cleaned_data['comments_decision']
            leave.comments_decision = comments_decision
            leave.status = status
            leave.approved_by = curr_employee
            leave.save()
            notify_for_decision(leave)
            return redirect('leavesapp:approve_list')
    else:
        form = CommentForm()

    return render(request, 'leavesapp/review_comments.html', context ={'form' : form, 'title' : title, 'action' : action})




    
"""
User Profile
"""
@login_required
@user_passes_test(is_employee)
def employee_info(request):
    employee = get_object_or_404(Employee, user = request.user)
    return render(request, 'leavesapp/employee_info.html', context = {'employee' : employee})
    
@login_required

def profile(request):
    if not is_employee(request.user):
        return render(request, 
                      'leavesapp/message.html', 
                      context={ 'msg' : 'Δεν έχετε πρόσβαση σε αυτή την υπηρεσία',
                                'msg_explain' : settings.MSG_EXPLAIN_NO_ACCESS })
    
    this_year = datetime.datetime.now().year    
    employee = get_object_or_404(Employee, user=request.user)
    
    # Check if employee needs to approve third party leaves
    pending_count = Leave.objects.filter(must_inform = employee, status = Leave.PENDING).count()
    if pending_count > 0:
        to_approve = 'Υπάρχουν αιτήσεις αδειών εργαζομένων που μπορείτε να ελέγξετε'
    else: 
        to_approve = None 
    
    url_create_this_year = reverse_lazy('leavesapp:timeoff_create', args=[this_year])
    url_create_last_year = reverse_lazy('leavesapp:timeoff_create', args=[this_year-1]) 

    leaves = Leave.objects.filter(applicant=employee).order_by("-start")
    return render(request, 'leavesapp/profile.html', context={'employee' : employee,                                                              
                                                              'leaves' : leaves,
                                                              'this_year' : this_year,
                                                              'pre_year' : this_year - 1,                                                              
                                                              'url_create_this_year' : url_create_this_year,
                                                              'url_create_last_year' : url_create_last_year,
                                                              'to_approve' : to_approve
                                                              })

def logout_view(request):
    logout(request)
    return render(request, 
                  'leavesapp/logout.html', 
                  context = {'msg' : 'Αποσυνδεθήκατε από το σύστημα.',
                             'msg_explain' : 'Ευχαριστούμε που χρησιμοποιήσατε την υπηρεσία μας'})
