from django.db import models
from django.contrib.auth.models import User
import datetime
from django.urls import reverse_lazy
from django.contrib.auth.models import User, Permission
from math import ceil
from .hrms_submit_task import hrms
import logging
# Create your models here.


class CustomUserPermissions(models.Model):
    class Meta:
        permissions = (
            ("full_hr", "Is a full HR user"),
            ("department_hr", "Is not a full HR user"),
        )

def working_days(start, end):

    delta = datetime.timedelta(days=1)
    holidays = Holiday.objects.filter(date__lt=end, date__gt=start)
    holiday_dates = [x.date for x in holidays]        
    no_days = 0
    while (start <= end):
        if (start.weekday() >= 0) and (start.weekday() <= 4):
            if start not in holiday_dates:
                no_days += 1
        start += delta
    return no_days

class DepartmentManager(models.Manager):

    def filter_by_hr_user( self, user ):
        scopes = Scope.objects.filter(user = user)
        if len(scopes) == 0:
            return self.get_queryset().all()
        else:
            s = scopes[0]
            return s.departments

class Department(models.Model):
    """
    The basic department class related to the organization's deparrments
    """
    title = models.CharField(max_length=100)
    short_code = models.CharField(max_length=20)
    supervisor = models.ForeignKey('Employee', on_delete=models.SET_NULL, blank=True, null=True, related_name='sup_department')
    above = models.ForeignKey('Employee', on_delete=models.SET_NULL, blank=True, null=True, related_name='above_department')
    objects = DepartmentManager()

    def __str__(self):
        return self.title + ' (' + self.short_code + ')'
    
    def export_dict(self):
        d = {
            'title' : self.title,
            'short_code' : self.short_code,
        
        }
        if self.supervisor:
            d['supervisor'] = self.supervisor.user.email
        else:
            d['supervisor'] = ''

        if self.above:
            d['above'] = self.above.user.email
        else:
            d['above'] = ''

        return d

class LimitClass(models.Model):
    """
    A class describing the annual or monthly limits of an employee
    """
    this_year_max = models.IntegerField()
    last_year_max = models.IntegerField()
    sick_declaration_max = models.IntegerField(default = 2)
    hourly_max = models.IntegerField()
    title = models.CharField(max_length=100)
    def __str__(self):
        return self.title

    def export_dict(self):
        return {
            'title' : self.title,
            'this_year_max' : self.this_year_max,
            'last_year_max' : self.last_year_max,
        }

class EmployeeManager(models.Manager):

    def filter_by_deps( self, deps ):
        return super().get_queryset().filter( department__in = deps)
    
    def filter_by_hr_user( self, user ):
        scopes = Scope.objects.filter(user = user)
        if len(scopes) == 0:
            return self.get_queryset().all()
        else:
            s = scopes[0]
            return self.get_queryset().filter( department__in = s.departments.all() )
    
class Employee(models.Model):
    """
    The basic employee class. Stores information related to employees
    """
    FEMALE = 'Γυναίκα'
    MALE = 'Άνδρας'
    
    GENDER_CHOICES = [
        (FEMALE, FEMALE),
        (MALE, MALE)        
    ]

    given_name = models.CharField(max_length=50)
    surname = models.CharField(max_length=70)
    fathers_name = models.CharField(max_length=50, null=True)
    work_phone = models.CharField(max_length=20,blank=True, null=True)
    mobile_phone = models.CharField(max_length=30,blank=True, null=True)    
    date_of_birth = models.DateField(blank=True, null=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, blank=True, null=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, blank=True, null=True, related_name='employee')
    limit_class = models.ForeignKey(LimitClass, on_delete=models.SET_NULL, blank=True, null=True, related_name='employee')
    display_name = models.CharField(max_length=150, null=True, blank=True)
    display_name_full = models.CharField(max_length=200, null=True, blank=True)
    email = models.EmailField(null=True)
    category = models.CharField(max_length=200, null=True, blank=True)
    objects = EmployeeManager()
    gender = models.CharField(max_length=100, null=True, choices=GENDER_CHOICES)
    is_invalid = models.BooleanField(null=True, default = False)
    no_invalid = models.IntegerField(null=True, default = 0)
    single_parent = models.BooleanField(null=True, default=False)

    def export_dict(self):
        d = {
            'given_name' : self.given_name,
            'surname' : self.surname,
            'fathers_name' : self.fathers_name,
            'work_phone' : self.work_phone,
            'mobile_phone' : self.mobile_phone,
            'date_of_birth' : self.date_of_birth,
            'email' : self.email,
            'category' : self.category,
            'gender' : self.gender,
            'is_invalid' : self.is_invalid,
            'no_invalid' : self.no_invalid,
            'single_parent' : self.single_parent
        }
        if self.department:
            d['department'] = self.department.title
        else:
            d['department'] = ''

        if self.limit_class:
            d['limit_class'] = self.limit_class.title
        else:
            d['limit_class'] = ''

        return d
            
    def save(self, *args, **kwargs):
        """
        Fill out static formula and check if user exists
        """
        self.display_name =  self.given_name + " " + self.surname
        if self.fathers_name:
            self.display_name_full =  self.given_name + " " + self.surname + ' (του ' + self.fathers_name + ')'
        else:
            self.display_name_full = self.display_name

        username = self.email.split('@')[0]
        users = User.objects.filter(username = username)
        if users.count() == 0:
            self.user = User(username = username, email = self.email, first_name = self.given_name, last_name = self.surname)
            self.user.save()
        else:
            self.user = users[0]

        super(Employee, self).save(*args, **kwargs)

    def __str__(self):
        return self.display_name_full
    
    def dep_supervisor(self):
        return self.department.supervisor
    
    def dep_above(self):
        return self.department.above
    
    def timeoff_taken(self, year):
        leaves = Leave.objects.filter(applicant = self, reference_year = year, status = Leave.APPROVED, leave_type = Leave.TIMEOFF_LEAVE)
        return sum([x.number_of_days for x in leaves])
    
    def timeoff_pending(self):
        return Leave.objects.filter(applicant = self, status = Leave.PENDING, leave_type = Leave.TIMEOFF_LEAVE).count()

    def sick_by_dec_taken(self, year):
        leaves = Leave.objects.filter(applicant = self, reference_year = year, status = Leave.APPROVED, leave_type = Leave.SICK_BY_DEC_LEAVE)
        return sum([x.number_of_days for x in leaves])
    
    def sick_by_dec_pending(self):
        return Leave.objects.filter(applicant = self, status = Leave.PENDING, leave_type = Leave.SICK_BY_DEC_LEAVE).count()

    def hourly_taken(self, month, year):
        leaves = Leave.objects.filter(applicant = self, reference_year = year, reference_month = month, status = Leave.APPROVED, leave_type = Leave.HOURLY_LEAVE)
        return sum([x.number_of_hours for x in leaves])
    
    def hourly_pending(self):
        return Leave.objects.filter(applicant = self, status = Leave.PENDING, leave_type = Leave.HOURLY_LEAVE).count()
    
    def parental_taken(self, year):
        leaves = Leave.objects.filter(applicant = self, reference_year = year, status = Leave.APPROVED, leave_type = Leave.PARENTAL_LEAVE)
        return sum([x.number_of_hours for x in leaves])
    
    def parental_pending(self):
        return Leave.objects.filter(applicant = self, status = Leave.PENDING, leave_type = Leave.PARENTAL_LEAVE).count()
    
    def special_pending(self, sub_type):
        return Leave.objects.filter(applicant = self, status = Leave.PENDING, leave_type = Leave.SPECIAL_LEAVE, sub_type = sub_type).count()
    
    def special_taken(self, sub_type, year):
        leaves = Leave.objects.filter(applicant = self, reference_year = year, status = Leave.APPROVED, leave_type = Leave.SPECIAL_LEAVE, sub_type = sub_type)
        return sum([x.number_of_days for x in leaves])
               
    
    def special_leave_choices(self):
        choices = [
                Leave.SPECIAL_EDUCATIONAL,
                Leave.SPECIAL_EXAMS,    
                Leave.SPECIAL_BLOOD_DONATION,
                Leave.SPECIAL_CHRISTMAS,
                Leave.SPECIAL_EASTER,
                Leave.SPECIAL_SUMMER,
                Leave.SPECIAL_MARRIAGE,
                Leave.SPECIAL_ELECTORAL,
                Leave.SPECIAL_LOSS,
                Leave.SPECIAL_TRIAL,
                Leave.SPECIAL_SPECIAL,
                Leave.SPECIAL_SERVICE,
                Leave.SPECIAL_REMOTE,
                Leave.SPECIAL_HONORARY,
                Leave.SPECIAL_WEATHER,
                Leave.SPECIAL_WITHOUT_PAY               
        ]

        if self.is_invalid == True:
            choices.append(Leave.SPECIAL_INVALID)

        if self.gender == Employee.FEMALE:
            choices.append(Leave.SPECIAL_CHECKUP)
            choices.append(Leave.SPECIAL_REPRODUCTION)
        
        if self.gender == Employee.MALE:
            choices.append(Leave.SPECIAL_FATHER)

        if self.no_children() > 0:
            choices.append(Leave.SPECIAL_SICK_CHILD)

        if self.single_parent == True:
            choices.append(Leave.SPECIAL_SINGLE_PARENT)

        return [(c, c) for c in choices]
            

    def review_url(self):
        return reverse_lazy('leavesapp:review_employee', args = [self.id])
    
    def hr_review_url(self):
        return reverse_lazy('leavesapp:hr_review_employee', args = [self.id])
    
    # get employee number of children
    def no_children(self):
        return self.child_set.all().count()
    
    # get employee number of school age children
    def no_children_sa(self):
        children = self.child_set.all()
        c = [x for x in children if (x.age() <= 18) and (x.age() >=4 )]
        return len(c)
    
    # Check if employee has children of different school age
    def has_different_sa(self):    
        children = self.child_set.all()
        c1 = [x for x in children if (x.age() <= 12) and (x.age() >=4 )]
        c2 = [x for x in children if (x.age() <= 18) and (x.age() >=13 )]
        return ( len(c1)>0) and ( len(c2)>0)
    
    # Max parental leave
    def parental_max(self):

        if self.no_children_sa() == 1:
            return 32
        elif self.no_children_sa() == 0:
            return 0
        elif self.no_children_sa() >= 2:
            if self.has_different_sa():
                return 48
            else:
                return 40
    
    def sick_by_dec_max(self,year):
        return 2
        # leaves = Leave.objects.filter(applicant = self, reference_year = year,
        #                               leave_type = Leave.SICK_LEAVE, status=Leave.APPROVED)
        # no_days = sum([l.number_of_days for l in leaves]) 
        # if no_days < 6:
        #     return 2
        # elif no_days == 6:
        #     return 1
        # else:
        #     return 0

        
    def special_each_max(self, sub_type):
        
        match sub_type:
            case Leave.SPECIAL_ELECTORAL:
                return 3
            case Leave.SPECIAL_LOSS:
                return 3
            case Leave.SPECIAL_TRIAL:
                return 3

    def special_yearly_max(self, sub_type):
        match sub_type:
            
            # case Leave.SPECIAL_CHRISTMAS:
            #     return 3
            
            # case Leave.SPECIAL_EASTER:
            #     return 3
            
            case Leave.SPECIAL_EXAMS:
                return 14
            
            case Leave.SPECIAL_BLOOD_DONATION:
                return 12
            
            case Leave.SPECIAL_SICK_CHILD:
                no_children = self.no_children()

                if no_children <= 2:
                    days = 4
                elif no_children == 3:
                    days = 7
                elif no_children >= 4:
                    days = 10
                else: 
                    days = 0

                if self.single_parent:
                    days = max(days, 8)
                return days
            
            case Leave.SPECIAL_MARRIAGE:
                return 5
            
            case Leave.SPECIAL_CHECKUP:
                if self.gender == Employee.FEMALE:
                    return 1
                else:
                    return 0

            case Leave.SPECIAL_INVALID:
                if self.no_invalid == 1:
                    return 6
                else:
                    return 10

            case Leave.SPECIAL_REPRODUCTION:
                return 7  

            case Leave.SPECIAL_WEATHER:
                return 2      

            case Leave.SPECIAL_WITHOUT_PAY:
                return 30     

            case Leave.SPECIAL_SINGLE_PARENT:
                return 6  
            
    def is_hr(self):
        return self.user.groups.filter(name='HR').count() == 1
    
    # get employee stats
    def stats(self):
        now = datetime.datetime.now()
        month = now.month
        year = now.year
        nextmonth = month + 1 if month < 12 else 1
        nextyear = year if month < 12 else year + 1

        s = {
          'thisyear' : year,
          'lastyear' : year - 1,
          'thismonth' : month,
          'nextmonth' : nextmonth,
          'nextyear' : nextyear
        }
        
        leaves = Leave.objects.filter(applicant = self, status = Leave.APPROVED)
        timeoff = leaves.filter(leave_type = Leave.TIMEOFF_LEAVE)
        hourly = leaves.filter(leave_type = Leave.HOURLY_LEAVE)
        parental = leaves.filter(leave_type = Leave.PARENTAL_LEAVE)
        # sick = leaves.filter(leave_type = Leave.SICK_LEAVE)
        
        timeoff0 = sum([x.number_of_days for x in timeoff.filter(reference_year = year)])
        timeoff1 = sum([x.number_of_days for x in timeoff.filter(reference_year = year - 1)])

        s['timeoff'] ={
           'thisyear' : timeoff0,
           'lastyear' : timeoff1,           
           'thisyearlimit' : self.limit_class.this_year_max,
           'lastyearlimit' : self.limit_class.last_year_max,
           'thisyearleft' : self.limit_class.this_year_max - timeoff0,
           'lastyearleft' : self.limit_class.last_year_max - timeoff1,
        }
        
        hourly0 = sum([x.number_of_hours for x in hourly.filter(reference_year = year, reference_month = month)])
        hourly1 = sum([x.number_of_hours for x in hourly.filter(reference_year = year, reference_month = nextmonth)])
        s['hourly'] = {
            'thismonth' : hourly0,
            'nextmonth' : hourly1,
            'limit' : self.limit_class.hourly_max,
            'thismonthleft' : self.limit_class.hourly_max - hourly0,
            'nextmonthleft' : self.limit_class.hourly_max - hourly1,
        }

        parental0 = sum([x.number_of_hours for x in parental.filter(reference_year = year)])
        s['parental'] = {
            'thisyear' : parental0,
            'limit' : self.parental_max(),
            'thisyearleft' : self.parental_max() - parental0
            
        }

        sick_by_dec_taken = self.sick_by_dec_taken(year)

        s['sick_by_dec'] = {
            'taken' : sick_by_dec_taken,
            'limit' : self.sick_by_dec_max(year),
            'left' : self.sick_by_dec_max(year) - sick_by_dec_taken
        }

        s['special'] = {}
        for (sub_type, _) in self.special_leave_choices():
            days = self.special_taken(sub_type, year)
            max_yearly_max = self.special_yearly_max(sub_type)
            if max_yearly_max:
                s['special'][ sub_type ] = '%d ημ. (όριο έτους: %d ημ.)' %(days, max_yearly_max)
            else:
                s['special'][ sub_type ] = '%d ημ.' %days
            
            s['special'][sub_type] = sub_type + ': ' + s['special'][sub_type]

        return s
    
    def has_class(self):
        return self.limit_class is not None

class ChildManager(models.Manager):

    def filter_by_hr_user( self, user ):
        scopes = Scope.objects.filter(user = user)
        if len(scopes) == 0:
            return self.get_queryset().all()
        else:
            s = scopes[0]
            c = self.get_queryset().filter(parents__department__in=s.departments.all())

            return c
        
class Child(models.Model):

    given_name = models.CharField(max_length=50, null=True)
    surname = models.CharField(max_length=100, null=True)
    birth_date = models.DateField(null=True)
    parents = models.ManyToManyField(Employee)
    objects = ChildManager()
    # def age(self):
    #     birth_date = self.birth_date
    #     today = datetime.date.today()
    #     a = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
    #     return a
    
    def age(self):
        birth_date_year = self.birth_date.year
        today_year = datetime.date.today().year
        a = today_year - birth_date_year
        return a
    
    def export_dict(self):
        parents = self.parents
        emails = [p.email for p in parents.all()]
        email_text = ';'.join(emails)

        return {
            'give_name' : self.given_name,
            'surname' : self.surname,            
            'parents' : email_text,
            'birth_date' : self.birth_date.strftime("%d/%m/%Y")
        }
class Holiday(models.Model):
    """
    A class describing holidays (non working days)
    """
    title = models.CharField(max_length=50,blank=True, null=True)
    date = models.DateField(null=True)

    def __str__(self):
        if self.title:
            return self.date.strftime('%d-%m-%Y') + ' - ' + self.title
        else:
            return self.date.strftime('%d-%m-%Y')

class LeaveManager(models.Manager):
    
    def stats(self, employee = None, year = None, month = None, leave_type = None, subm_start = None, subm_end = None, status = None, hr_user = None):
        
        if employee:
            leaves = self.get_queryset().filter(applicant = employee)
        else:
            leaves = self.get_queryset().all()

        if year:
            leaves = leaves.filter(reference_year = year)
        
        if month:
            leaves = leaves.filter(reference_month = month)

        if leave_type:
            leaves = leaves.filter(leave_type = leave_type)

        if subm_start:
            ids = [x.id for x in leaves if x.created_on() >= subm_start]
            leaves = self.get_queryset().filter(id__in=ids)

        if subm_end:
            ids = [x.id for x in leaves if x.created_on() <= subm_end]
            leaves = self.get_queryset().filter(id__in=ids)

        if status:
            leaves = leaves.filter(status = status)

        if hr_user is None:
            departments = Department.objects.all()
        else:
            departments = Department.objects.filter_by_hr_user(hr_user).all()

        leaves = leaves.filter(applicant_department__in = departments)

        leave_status = {
            'approved' : Leave.APPROVED,
            'declined' : Leave.DECLINED,
            'pending' : Leave.PENDING
        }

        leave_types = {
            'timeoff' : Leave.TIMEOFF_LEAVE,
            'sick' : Leave.SICK_LEAVE,
            'hourly' : Leave.HOURLY_LEAVE,
            'parental' : Leave.PARENTAL_LEAVE
        }

        d = {'month' : month, 'year' : year}

        for s in leave_status:
            d[s] = {}
            for t in leave_types:
                lstatus = leave_status[s]
                ltype = leave_types[t]
                leaves_filtered = leaves
                
                if lstatus:
                    leaves_filtered = leaves_filtered.filter(status = lstatus)
                
                if ltype:
                    leaves_filtered = leaves_filtered.filter(leave_type = ltype)
                
                count = leaves_filtered.count()
                hours = sum([x.number_of_hours for x in leaves_filtered])
                days = sum([x.number_of_days for x in leaves_filtered])
                d[s][t] = {
                    'count' : count,
                    'hours' : hours,
                    'days' : days
                }
             
        return d, leaves.order_by("-created_date")
    
    def filter_by_deps( self, deps ):
        if deps == []:
            return self.get_queryset().all()
        else:
            return super().get_queryset().filter( applicant_department__in = deps)
        
    def filter_by_hr_user( self, user ):
        scopes = Scope.objects.filter(user = user)
        if len(scopes) == 0:
            return self.get_queryset().all()
        else:
            s = scopes[0]
            return self.get_queryset().filter( applicant_department__in = s.departments.all() )
    
    # def next_ref_no_sick(self, year=None):
    #     now = datetime.datetime.now()
    #     if not year:
    #         year = now.year
       
    #     l = Leave.objects.filter(reference_year = year, leave_type = Leave.SICK_LEAVE)
    #     if l.count() == 0:
    #         return 'ΑΝ' + str(year) + '/1'
    #     l = l.latest('created_date')
    #     ref_no = l.reference_number
    #     if not ref_no:
    #         ref_no = ''
    #     try:
    #         no = ref_no.split('/')[1]
    #         no_weeks = now.isocalendar()[1] - l.created_date.isocalendar()[1]
    #         no = int(no) + 2 * no_weeks + 1
    #         next_ref = 'ΑΝ' + str(year) + '/' + str(no)            
    #     except IndexError:
    #         next_ref = 'ΑΝ' + str(year) + '/1'
    #         no = 1

    #     while Leave.objects.filter(reference_number = next_ref).count()>0:
    #         no += 1
    #         next_ref = 'ΑΝ' + str(year) + '/' + str(no)

    #     return next_ref

    def previous_ref_no_sick(self, year):        
        l = Leave.objects.filter(reference_year = year, leave_type = Leave.SICK_LEAVE, ref__isnull=False)
        
        if l.count()==0:
            return None, 0
        
        latest_leave = l.latest('ref')
        latest_ref = latest_leave.ref

        latest_leave = l.latest('created_date')
        latest_date = latest_leave.created_date

        return latest_date, latest_ref
    
    def next_ref_no_sick(self, year, date = None):
        if not date:
            date = datetime.datetime.now()

        d, r = self.previous_ref_no_sick(year)

        if d is None:
            return 1
        
        if date > d:
            no_weeks = date.isocalendar()[1] - d.isocalendar()[1]
        else:
            no_weeks = 0
        
        return r + no_weeks * 2 + 1


def upload_to_path(instance, filename):
    return "files/{0}/{1}".format(instance.applicant.user.username,filename)

class Leave(models.Model):
    """
    The leave class
    """

    objects = LeaveManager()

    START_OF_DAY = 'Έναρξη ωραρίου'
    END_OF_DAY = 'Λήξη ωραρίου'
    DURING_DAY = 'Διάρκεια ωραρίου'

    IN_DAY_CHOICES = [
        (START_OF_DAY, 'Έναρξη ωραρίου'),
        (END_OF_DAY, 'Λήξη ωραρίου'),
        (DURING_DAY, 'Διάρκεια ωραρίου')
    ]

    
    
    TIMEOFF_LEAVE = 'Κανονική'
    SICK_LEAVE = 'Αναρρωτική'
    HOURLY_LEAVE = 'Ωριαία'
    PARENTAL_LEAVE = 'Γονική'
    SPECIAL_LEAVE = 'Ειδική'
    SICK_BY_DEC_LEAVE = 'Αναρρωτική με ΥΔ'

    LEAVE_CHOICES =[
        (TIMEOFF_LEAVE,'Κανονική'),
        (SICK_LEAVE,'Αναρρωτική'),
        (HOURLY_LEAVE,'Ωριαία'),
        (PARENTAL_LEAVE,'Γονική'),
        (SPECIAL_LEAVE,'Ειδική'),
        (SICK_BY_DEC_LEAVE, 'Αναρρωτική με ΥΔ')

    ]

    APPROVED = 'Εγκρίθηκε'
    PENDING = 'Εκκρεμεί'
    DECLINED = 'Απορρίφθηκε'
    OTHER = 'Άλλη'

    STATUS_CHOICES = [
        (APPROVED, 'Εγκρίθηκε'),
        (DECLINED, 'Απορρίφθηκε'),
        (PENDING, 'Εκκρεμεί'),
        (OTHER, 'Άλλη')
    ]

    SPECIAL_EDUCATIONAL = 'Επιμόρφωσης'
    SPECIAL_EXAMS = 'Εξεταστικής'    
    SPECIAL_BLOOD_DONATION = 'Αιμοδοσίας'
    SPECIAL_CHRISTMAS = 'Εορταστική Χριστουγέννων'
    SPECIAL_EASTER = 'Εορταστική Πάσχα'
    SPECIAL_SUMMER = 'Εορταστική Δεκαπενταύγουστος'
    SPECIAL_RECTOR = 'Εκ Πρυτανείας'
    SPECIAL_NO_PAY = 'Ανευ Αποδοχών'
    SPECIAL_PREGNACY = 'Εγκυμοσύνης'
    SPECIAL_SICK_CHILD = 'Ασθένειας Τέκνου'
    SPECIAL_RAISE_CHILD = 'Ανατροφής Τέκνου'    
    SPECIAL_MARRIAGE = 'Γάμου'
    SPECIAL_ELECTORAL = 'Εκλογική'
    SPECIAL_CHECKUP = 'Ετήσιος Γυναικολογικός Έλεγχος'
    SPECIAL_LOSS = 'Απώλειας Συγγενή'
    SPECIAL_TRIAL = 'Συμμετοχή σε Δίκη'
    SPECIAL_SPECIAL = 'Παρ. 2, 4 άρθρου 50 ΥΚ'
    SPECIAL_FATHER = 'Γέννηση Τέκνου (Πατέρας)'
    SPECIAL_INVALID = 'Αναπηρίας (50%)'
    SPECIAL_REPRODUCTION = 'Υποβοηθούμενη αναπαραγωγή'
    SPECIAL_SERVICE = 'Υπηρεσιακή'
    SPECIAL_HONORARY = 'Τιμητική'
    SPECIAL_SINGLE_PARENT = 'Μονογονεϊκή'
    SPECIAL_REMOTE = 'Τηλεργασίας-Λόγω εκτάκτων συνθηκών'
    SPECIAL_WEATHER = 'Παρ. 11 άρθρου 50 ΥΚ'
    SPECIAL_WITHOUT_PAY = 'Παρ. 1 άρθρου 51 ΥΚ'
    SPECIAL_OTHER = 'Άλλο Είδος'
    
    LEAVE_SUBTYPE_CHOICES = [
        (SPECIAL_EDUCATIONAL, 'Επιμόρφωσης'),
        (SPECIAL_EXAMS, 'Εξεταστικής'),        
        (SPECIAL_BLOOD_DONATION, 'Αιμοδοσίας'),
        (SPECIAL_CHRISTMAS, 'Εορταστική Χριστουγέννων'),
        (SPECIAL_EASTER, 'Εορταστική Πάσχα'),
        (SPECIAL_SUMMER, 'Εορταστική Δεκαπενταύγουστος'),
        (SPECIAL_PREGNACY, 'Εγκυμοσύνης'),
        (SPECIAL_SICK_CHILD, 'Ασθένειας Τέκνου'),
        (SPECIAL_MARRIAGE, 'Γάμου'),
        (SPECIAL_ELECTORAL, 'Εκλογική'),
        (SPECIAL_CHECKUP, 'Ετήσιος Γυναικολογικός Έλεγχος'),
        (SPECIAL_LOSS , 'Απώλειας Συγγενή'),
        (SPECIAL_TRIAL , 'Συμμετοχή σε Δίκη'),
        (SPECIAL_SPECIAL , 'Παρ. 2, 4 άρθρου 50 ΥΚ'),
        (SPECIAL_FATHER , 'Γέννηση Τέκνου (Πατέρας)'),
        (SPECIAL_INVALID, 'Αναπηρίας (50%)'),
        (SPECIAL_REPRODUCTION, 'Υποβοηθούμενη αναπαραγωγή'),
        (SPECIAL_SERVICE, 'Υπηρεσιακή'),
        (SPECIAL_SINGLE_PARENT ,'Μονογονεϊκή'),
        (SPECIAL_REMOTE,'Τηλεργασίας-Λόγω εκτάκτων συνθηκών' ),
        (SPECIAL_OTHER, 'Άλλο Είδος'),
        (SPECIAL_HONORARY,'Τιμητική'),
        (SPECIAL_WEATHER, 'Παρ. 11 άρθρου 50 ΥΚ'),
        (SPECIAL_WITHOUT_PAY, 'Παρ. 1 άρθρου 51 ΥΚ')
    ]

    stat_full = {
        SPECIAL_EDUCATIONAL: 'Επιμόρφωσης',
        SPECIAL_EXAMS: 'Εξεταστικής',        
        SPECIAL_BLOOD_DONATION: 'Αιμοδοσίας',
        SPECIAL_CHRISTMAS: 'Εορταστική Χριστουγέννων',
        SPECIAL_EASTER: 'Εορταστική Πάσχα',
        SPECIAL_SUMMER: 'Εορταστική Δεκαπενταύγουστος',
        SPECIAL_PREGNACY: 'Εγκυμοσύνης',
        SPECIAL_SICK_CHILD: 'Ασθένειας Τέκνου',
        SPECIAL_MARRIAGE: 'Γάμου',
        SPECIAL_ELECTORAL: 'Εκλογική',
        SPECIAL_CHECKUP: 'Ετήσιος Γυναικολογικός Έλεγχος',
        SPECIAL_LOSS: 'Απώλειας Συγγενή',
        SPECIAL_TRIAL: 'Συμμετοχή σε Δίκη',
        SPECIAL_SPECIAL: 'Παρ. 2, 4 άρθρου 50 ΥΚ',
        SPECIAL_FATHER: 'Γέννηση Τέκνου (Πατέρας)',
        SPECIAL_INVALID: 'Αναπηρίας (50%)',
        SPECIAL_REPRODUCTION: 'Υποβοηθούμενη αναπαραγωγή',
        SPECIAL_SERVICE: 'Υπηρεσιακή',
        SPECIAL_SINGLE_PARENT: 'Μονογονεϊκή',
        SPECIAL_HONORARY : 'Τιμητική',
        SPECIAL_WEATHER : 'Παρ. 11 άρθρου 50 ΥΚ',
        SPECIAL_WITHOUT_PAY : 'Παρ. 1 άρθρου 51 ΥΚ'
    }

    stat_sorts = {
        SPECIAL_EDUCATIONAL: 'educational',
        SPECIAL_EXAMS: 'exams',        
        SPECIAL_BLOOD_DONATION: 'blood_donation',
        SPECIAL_CHRISTMAS: 'christmas',
        SPECIAL_EASTER: 'easter',
        SPECIAL_PREGNACY: 'pregnacy',
        SPECIAL_SICK_CHILD: 'sick_child',
        SPECIAL_MARRIAGE: 'marriage',
        SPECIAL_ELECTORAL: 'electoral',
        SPECIAL_CHECKUP: 'checkup',
        SPECIAL_LOSS: 'loss',
        SPECIAL_TRIAL: 'trial',
        SPECIAL_SPECIAL: 'special',
        SPECIAL_FATHER: 'father',
        SPECIAL_INVALID: 'invalid',
        SPECIAL_REPRODUCTION: 'reproduction',
        SPECIAL_SERVICE: 'service',
        SPECIAL_SINGLE_PARENT: 'single_parent',
        SPECIAL_HONORARY : 'honorary',
        SPECIAL_WITHOUT_PAY : 'no_pay'
    }

    applicant = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, related_name='applicant')
    created_date = models.DateTimeField(blank=True, null=True)
    approved_by = models.ForeignKey(Employee, on_delete=models.SET_NULL, blank=True, null=True, related_name='approved_by')
    approved_date = models.DateField(blank=True, null=True)    
    leave_type = models.CharField(max_length = 20, choices = LEAVE_CHOICES, null=True)
    status = models.CharField(max_length = 20, choices = STATUS_CHOICES, null=True)
    comments_applicant = models.TextField( blank = True, null = True )
    comments_decision = models.TextField( blank = True, null = True )
    related_document = models.FileField( blank = True, null = True, upload_to = upload_to_path )
    number_of_days = models.IntegerField( null = True )
    number_of_hours = models.IntegerField( null = True )
    start = models.DateField()
    end = models.DateField()
    reference_year = models.IntegerField( blank=True, null = True )
    reference_month = models.IntegerField( blank=True, null = True )
    sub_type = models.CharField(max_length=100, null=True, choices=LEAVE_SUBTYPE_CHOICES)
    can_approve = models.ManyToManyField(Employee, blank=True, related_name='can_approve')
    must_inform = models.ManyToManyField(Employee, blank=True, related_name='must_inform')
    ref = models.IntegerField(blank=True, null=True)
    reference_number = models.CharField(max_length = 100, blank=True, null=True)
    applicant_department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, related_name='applicant_department')
    in_day = models.CharField(max_length=100, choices=IN_DAY_CHOICES, null=True)
    
    # Calculate created_date as date_time
    def created_on(self):
        return self.created_date.date()
    
    # Calculate the number of working days
    def working_days(self):
        return working_days(self.start, self.end)
        
    # Estimate the total number of days
    def calc_days(self):
        return (self.end - self.start).days + 1
    
    def detail_url(self):
        if self.leave_type == self.TIMEOFF_LEAVE: 
            return reverse_lazy('leavesapp:timeoff_detail', args=[self.id])
        elif self.leave_type == self.SICK_LEAVE: 
            return reverse_lazy('leavesapp:sick_detail', args=[self.id])
        elif self.leave_type == self.HOURLY_LEAVE: 
            return reverse_lazy('leavesapp:hourly_detail', args=[self.id])
        elif self.leave_type == self.PARENTAL_LEAVE: 
            return reverse_lazy('leavesapp:parental_detail', args=[self.id])
        elif self.leave_type == self.SPECIAL_LEAVE: 
            return reverse_lazy('leavesapp:special_detail', args=[self.id])
        elif self.leave_type == self.SICK_BY_DEC_LEAVE: 
            return reverse_lazy('leavesapp:sick_by_dec_detail', args=[self.id])
    

    def review_url(self):
        if self.leave_type == self.TIMEOFF_LEAVE: 
            return reverse_lazy('leavesapp:review_timeoff', args=[self.id])
        elif self.leave_type == self.SICK_LEAVE: 
            return reverse_lazy('leavesapp:review_sick', args=[self.id])
        elif self.leave_type == self.HOURLY_LEAVE: 
            return reverse_lazy('leavesapp:review_hourly', args=[self.id])
        elif self.leave_type == self.PARENTAL_LEAVE: 
            return reverse_lazy('leavesapp:review_parental', args=[self.id])
        elif self.leave_type == self.SPECIAL_LEAVE: 
            return reverse_lazy('leavesapp:review_special', args=[self.id])
        elif self.leave_type == self.SICK_BY_DEC_LEAVE: 
            return reverse_lazy('leavesapp:review_sick_by_dec', args=[self.id])
        
    def leave_type_display(self):
        if self.leave_type == self.SPECIAL_LEAVE:
            return self.leave_type + ' (' + self.sub_type + ')'
        elif self.leave_type == self.SICK_LEAVE:
            return self.leave_type + ' (' + self.reference_number + ')' if self.reference_number else self.leave_type    
        else:
            return self.leave_type

    def save(self, *args, assign_ref = True, **kwargs):

        # For timeoff leaves, exclude weekends and holidays
        if self.leave_type == self.TIMEOFF_LEAVE:
            self.number_of_hours = 0
            if not self.number_of_days:
                self.number_of_days = self.working_days()

        # For sick leave or special day leaves just count the days
        if self.leave_type in [self.SICK_LEAVE, self.SPECIAL_LEAVE]:
            self.number_of_hours = 0            
            if not self.number_of_days:
                self.number_of_days = self.calc_days()
        
        # Sick leaves by declaration
        if self.leave_type == self.SICK_BY_DEC_LEAVE:
            self.number_of_hours = 0
            self.number_of_days = 1
            self.end = self.start

        # For hourly or parental leaves, number of days should be zero
        if self.leave_type in [self.HOURLY_LEAVE, self.PARENTAL_LEAVE]:
            self.number_of_days = 0
            self.reference_month = self.start.month
            self.reference_year = self.start.year
            self.end = self.start

        # Calculate reference year if not set        
        if not self.reference_year:
            self.reference_year = datetime.datetime.now().year

        # Calculate reference month if not set        
        if not self.reference_month:
            self.reference_month = datetime.datetime.now().month

        # Calculate created date if not set
        if not self.created_date:
            self.created_date = datetime.datetime.now()

        # If approved date is not specified use now
        if (self.status == Leave.APPROVED) or (self.status == Leave.DECLINED):
            if not self.approved_date:
               self.approved_date = datetime.datetime.now()

        # Set department 
        self.applicant_department = self.applicant.department

        # Assign a reference number for sick leaves
        if assign_ref and (self.leave_type == Leave.SICK_LEAVE) and not self.ref:
           self.ref = Leave.objects.next_ref_no_sick(self.reference_year, date=self.created_date)
           self.reference_number = 'ΑΝ' + str(self.reference_year) + '/' + str(self.ref)
        elif self.ref:
           self.reference_number = 'ΑΝ' + str(self.reference_year) + '/' + str(self.ref)

        super(Leave, self).save(*args, **kwargs)

        # Who can approve the leave and who should be notified?
        if not self.can_approve.all():
            if self.applicant == self.applicant.dep_supervisor():
                if self.applicant.dep_above():
                    self.can_approve.add( self.applicant.dep_above() )                
            else:
                if self.applicant.dep_supervisor():                
                    self.can_approve.add( self.applicant.dep_supervisor() )
        
        if not self.must_inform.all():
            if self.applicant == self.applicant.dep_supervisor():
                if self.applicant.dep_above():
                    self.must_inform.add( self.applicant.dep_above() )                
            else:
                if self.applicant.dep_above():                
                    self.must_inform.add( self.applicant.dep_above() )
                if self.applicant.dep_supervisor():                
                    self.must_inform.add( self.applicant.dep_supervisor() )
        
        super(Leave, self).save(*args, **kwargs)
        
        try:
            hrms.send_task(
                'timesheets.tasks.save_leave',
                kwargs={'payload': self.hrms_export()}            
            )
        except Exception as e:
            logging.warning(f"Failed to send leave with id {self.id} to HRMS: {e}")

    def users_to_approve(self):
        return [c.user for c in self.can_approve.all()]

    def info(self):
        if self.number_of_days > 0:
            return 'διάρκεια: %d ημ.' %self.number_of_days
        elif self.number_of_hours > 0:
            return 'διάρκεια: %d ωρ.' %self.number_of_hours
        
    def hrms_export(self):
        return {
            "leave_id": self.id,
            "person_username": self.applicant.user.username,
            "status": self.status,
            "created_date": self.created_date,
            "approved_date": self.approved_date,
            "leave_type": self.leave_type,
            "sub_type": self.sub_type,
            "number_of_hours": self.number_of_hours,
            "start": self.start,
            "end": self.end,
            "in_day": self.in_day,
            "reference_year": self.reference_year,
            "reference_month": self.reference_month,
            "comments_applicant": self.comments_applicant,
            "comments_decision": self.comments_decision
        }
        
class ScopeManager(models.Manager):

    def get_user_scopes(self, user):
        scopes = self.filter(user = user)
        if len(scopes) == 0:
            return Department.objects.all()
        else:
            s = scopes[0]
            if s.departments == []:
                return Department.objects.all()
            return s.departments
        
    def get_user_employees(self, user, limit = None):
        scopes = self.filter(user = user)
        if len(scopes) == 0:
            return Employee.objects.all()
        else:
            s = scopes[0]
            if s.departments == []:
                return Employee.objects.all()[:limit]
            employees = Employee.objects.filter(department__in = s.departments.all()).all() 
            print(employees)
            return employees

    def get_user_leaves(self, user, limit = None):
        scopes = self.filter(user = user)
        if len(scopes) == 0:
            return Leave.objects.all()
        else:
            s = scopes[0]
            if s.departments == []:
                return Leave.objects.all()
            leaves = Leave.objects.filter(department__in = s.departments.all()).all() 
            return leaves       
        
class Scope(models.Model):
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    departments = models.ManyToManyField('Department', blank=True)
    objects = ScopeManager()

    def filter_scope(self, leaves):
        if self.departments == []:
            return leaves
        else:
            return leaves.filter(applicant_department__in = self.departments)

    def __str__(self):
        return 'Scope of user %s' %self.user.username

    def get_departments(self):
        if self.departments == []:
            return Department.objects.all()
        else:
            return self.departments
      