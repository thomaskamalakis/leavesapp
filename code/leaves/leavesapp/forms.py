from django import forms
from django.conf import settings
from django.forms import ModelForm, Form
from .models import Employee, Department, LimitClass, Holiday, Leave, Child, working_days
from dal import autocomplete
#from bootstrap_datepicker_plus.widgets import DatePickerInput
from .widgets import  DatePickerInput
from django.core.exceptions import ValidationError
import datetime

LEAVE_FIELDS = ['applicant', 'created_date', 'leave_type', 'reference_year', 'reference_month', 'ref',
                'status', 'start', 'end', 'number_of_hours',
                'number_of_days', 'approved_by', 'approved_date',
                'related_document', 'comments_applicant', 
                'comments_decision', 'sub_type', 'in_day']

LEAVE_LABELS = {
                'applicant' : 'Εργαζόμενος που αιτείται την άδεια', 
                'created_date' : 'Ημερομηνία αίτησης', 
                'leave_type' : 'Τύπος Άδειας',
                'status' : 'Κατάσταση', 
                'start' : 'Από', 
                'end' : 'Εώς', 
                'reference_year' : 'Έτος αναφοράς',
                'reference_month' : 'Μήνας αναφοράς',
                'number_of_hours' : 'Αριθμός Ωρών',
                'number_of_days' : 'Αριθμός Ημερών', 
                'approved_by' : 'Εγκρίθηκε/Απορρίφθηκε Από',
                'approved_date' : 'Ημερομηνία Απόφασης',                
                'related_document' : 'Επισυναπτόμενο Έγγραφο', 
                'comments_applicant' : 'Σχόλια Αιτούντα',
                'comments_decision' : 'Σχόλια Απόφασης',
                'sub_type' : 'Κατηγορία Ειδικής Άδειας',
                'ref' : 'Αριθμός Αναφοράς',
                'in_day' : 'Προσδιορισμός Εντός Ωραρίου',        
            }

LEAVE_LABELS_HOURLY = LEAVE_LABELS.copy()
LEAVE_LABELS_HOURLY['start'] = 'Ημερομηνία Άδειας'

LEAVE_LABELS_SICK_BY_DECLARATION = LEAVE_LABELS.copy()
LEAVE_LABELS_SICK_BY_DECLARATION['start'] = 'Ημερομηνία Άδειας'
LEAVE_LABELS_SICK_BY_DECLARATION['related_document'] = 'Υπεύθυνη Δήλωση'

LEAVE_FIELDS_HR_TIMEOFF = ['applicant', 'created_date', 'status', 'start', 'end', 'reference_year', 'reference_month', 'ref',
                           'number_of_days', 'approved_by', 'approved_date', 'comments_applicant', 'comments_decision']

LEAVE_FIELDS_HR_SICK = ['applicant', 'created_date', 'status', 'start', 'end', 'reference_year', 'reference_month','ref',
                        'number_of_days', 'approved_by', 'approved_date', 'comments_applicant', 'related_document', 'comments_decision']

LEAVE_FIELDS_HR_HOURLY = ['applicant', 'created_date', 'status', 'start', 'reference_year', 'reference_month', 'ref',
                          'number_of_hours', 'in_day', 'approved_by', 'approved_date', 'comments_applicant', 'comments_decision']

LEAVE_FIELDS_HR_PARENTAL = ['applicant', 'created_date', 'status', 'start', 'reference_year', 'reference_month', 'ref',
                            'number_of_hours', 'approved_by', 'approved_date', 'comments_applicant', 'related_document','comments_decision']

LEAVE_FIELDS_HR_SPECIAL = ['applicant', 'created_date', 'status', 'sub_type', 'start', 'end', 'reference_year', 'reference_month', 'ref',
                           'number_of_days', 'approved_by', 'approved_date', 'comments_applicant', 'related_document', 'comments_decision']

LEAVE_FIELDS_HR_SICK_BY_DECLARATION = ['applicant', 'created_date', 'status', 'start', 'related_document', 'reference_year', 'reference_month', 'ref',
                                  'approved_by', 'approved_date', 'comments_applicant', 'comments_decision']

class EmployeeForm(ModelForm):

    class Meta:

        model = Employee

        fields = ['given_name', 'surname', 'fathers_name', 
                  'email', 'department', 
                  'limit_class', 'category', 
                  'single_parent','gender', 'is_invalid', 'no_invalid']

        labels= {'given_name' : 'Όνομα',
                 'surname' : 'Επώνυμο',
                 'department' : 'Τμήμα',
                 'email' : 'E-mail',
                 'fathers_name' : 'Πατρώνυμο',
                 'limit_class' : 'Κλάση ορίων',
                 'category' : 'Ειδικότητα',
                 'gender' : 'Φύλο',
                 'single_parent' : 'Μονογονεϊκή Οικογένεια',
                 'is_invalid' : 'Με αναπηρία',
                 'no_invalid' : 'Αριθμός ατόμων με αναπηρία',

                 }
        widgets = {'department' : autocomplete.ModelSelect2(url='leavesapp:department-autocomplete'),
                   'limit_class' : autocomplete.ModelSelect2(url='leavesapp:limitclass-autocomplete') }

class ChildForm(ModelForm):

    class Meta:
        model = Child

        fields =['given_name', 'surname', 'birth_date', 'parents' ]

        labels = {
            'given_name' : 'Όνομα',
            'surname' : 'Επώνυμο',
            'birth_date' : 'Ημερομηνία γέννησης',
            'parents' : 'Γονείς'
        }

        widgets = {'parents' : autocomplete.ModelSelect2Multiple(url='leavesapp:employee-autocomplete')}

class DepartmentForm(ModelForm):

    class Meta:

        model = Department

        fields = ['title', 'short_code', 'supervisor', 'above']

        labels= {'title' : 'Τίτλος',
                 'short_code' : 'Συντομογραφία',
                 'supervisor' : 'Προϊστάμενος',
                 'above' : 'Ανώτερος'
                 }
        widgets = {'supervisor' : autocomplete.ModelSelect2(url='leavesapp:employee-autocomplete'),
                   'above' : autocomplete.ModelSelect2(url='leavesapp:employee-autocomplete') }

class LimitClassForm(ModelForm):

    class Meta:

        model = LimitClass

        fields = ['title', 'this_year_max', 'last_year_max', 'sick_declaration_max', 'hourly_max']

        labels= {'this_year_max' : 'Όριο κανονικής άδειας τρέχοντος έτους (Ημέρες)',
                 'last_year_max' : 'Όριο κανονικής άδειας προηγούμενου έτους (Ημέρες)',
                 'sick_declaration_max'  : 'Όριο αναρρωτικής με Υ/Δ',
                 'hourly_max'  : 'Όριο ωραίας άδειας εντός μήνα (Ώρες)',                 
                 'title' : 'Τίτλος Κλάσης Ορίων'
                 }
        
class HolidayForm(ModelForm):

    class Meta:

        model = Holiday

        fields = ['title', 'date']

        labels= {'title' : 'Ονομασία (προαιρετικό)',
                 'date' : 'Ημερομηνία',
                 }

class LeaveForm(ModelForm):

    class Meta:

        model = Leave

        fields = ['applicant', 'created_date', 'ref', 'leave_type', 
                'status', 'start', 'end', 'number_of_hours',
                'number_of_days', 'approved_by', 'approved_date',
                'related_document', 'comments_applicant', 
                'comments_decision']
        
        labels = LEAVE_LABELS
        widgets = {'applicant' : autocomplete.ModelSelect2(url='leavesapp:employee-autocomplete'),
            'approved_by' : autocomplete.ModelSelect2(url='leavesapp:employee-autocomplete')                  
            }



class TimeOffForm(ModelForm):

        
    def clean(self):

        cleaned_data = super().clean()        
        
        # Check if dates are in the right order
        start = cleaned_data.get('start')
        end = cleaned_data.get('end')

        if (not start) or (not end):
            raise ValidationError("Συμπληρώστε τις ημερομηνίες")

        if start > end:
            msg = "H ημερομηνία στο πεδίο Από πρέπει να είναι προγενέστερη ή ίδια με την ημερομηνία στο πεδίο Εώς"
            self.add_error('start', msg)
            self.add_error('end', msg)

        # Check whether the employee has asked for start or end dates not within the current year
        current_year = datetime.datetime.now().year
        if start.year < current_year - 1:
            msg = "Θα πρέπει η ημερομηνία να είναι εντός του %d και του %d" %(current_year-1, current_year)           
            self.add_error('start', msg)

        if end.year < current_year - 1:
            msg = "Θα πρέπει η ημερομηνία να είναι εντός του %d και του %d" %(current_year-1, current_year)           
            self.add_error('end', msg)    

        # Check to see if employee asks for more days than allowed
        wd = working_days(start, end)
        limit = self.limit
        taken = self.taken

        if  wd + taken > limit:
            raise ValidationError("Με αυτή την επιλογή ξεπερνάτε το όριο σας!")

    class Meta:

        model = Leave

        fields = ['start', 'end', 'comments_applicant' ]
        
        labels = LEAVE_LABELS

class DetailTimeOffForm(LeaveForm):

    def __init__(self, *args, **kwargs):
        disabled = kwargs.pop('disabled', True)

        super().__init__(*args, **kwargs)
        for key in self.fields:
           self.fields[key].disabled = disabled

    class Meta:

        model = Leave

        fields = ['created_date', 'leave_type', 
                  'status', 'start', 'end', 'reference_year', 
                  'number_of_days', 'approved_by', 'approved_date',
                  'comments_applicant', 
                  'comments_decision']

        labels = LEAVE_LABELS

class SickByDeclarationForm(ModelForm):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['related_document'].required = True
    
    def clean(self):

        cleaned_data = super().clean()
        
        
        # Check if dates are in the right order
        start = cleaned_data.get('start')
        print('Start:', start)
        if not start:
            self.add_error('start', 'Συμπληρώστε την ημερομηνία')
            return 
        # Check whether the employee has asked for start or end dates not within the current year
        current_year = datetime.datetime.now().year
        if start.year < current_year - 1:
            msg = "Θα πρέπει η ημερομηνία να είναι εντός του %d και του %d" %(current_year-1, current_year)           
            self.add_error('start', msg)
            return

        limit = self.limit
        taken = self.taken

        if  1 + taken > limit:
            raise ValidationError("Δεν μπορείτε να ζητήσετε άλλη άδεια εντός του τρέχοντος έτους!")
        
    class Meta:

        model = Leave

        fields = ['start', 'comments_applicant', 'related_document' ]
        
        labels = LEAVE_LABELS_SICK_BY_DECLARATION

class DetailSickByDeclarationForm(LeaveForm):

    def __init__(self, *args, **kwargs):
        disabled = kwargs.pop('disabled', True)

        super().__init__(*args, **kwargs)
        for key in self.fields:
           self.fields[key].disabled = disabled

    class Meta:

        model = Leave

        fields = ['created_date', 'leave_type', 
                  'status', 'start', 'related_document',
                  'approved_by', 'approved_date',
                  'comments_applicant', 
                  'comments_decision']

        labels = LEAVE_LABELS
        
class SickForm(ModelForm):

    def clean(self):

        cleaned_data = super().clean()

        # Check if dates are in the right order
        start = cleaned_data.get('start')
        end = cleaned_data.get('end')

        if (not start) or (not end):
            raise ValidationError("Συμπληρώστε τις ημερομηνίες")

        if start > end:
            msg = "H ημερομηνία στο πεδίο Από πρέπει να είναι προγενέστερη ή ίδια με την ημερομηνία στο πεδίο Εώς"
            self.add_error('start', msg)
            self.add_error('end', msg)
        
        return cleaned_data

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['related_document'].required = True
        
    class Meta:

        model = Leave

        fields = ['start', 'end', 'comments_applicant', 'related_document' ]
        
        labels = LEAVE_LABELS

class DetailSickForm(ModelForm):

    def __init__(self, *args, **kwargs):
        disabled = kwargs.pop('disabled', True)

        super().__init__(*args, **kwargs)
        for key in self.fields:
           self.fields[key].disabled = disabled

    class Meta:

        model = Leave

        fields = ['created_date', 'leave_type', 
                  'status', 'start', 'end',
                  'number_of_days', 'approved_by', 'approved_date',
                  'related_document', 'comments_applicant', 
                  'comments_decision']
     
        labels = LEAVE_LABELS

class HourlyForm(ModelForm):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['in_day'].required = True

    def clean(self):

        cleaned_data = super().clean()
        print(cleaned_data)

        # Check if dates are in the right order
        start = cleaned_data.get('start')
        if not start:
             raise ValidationError("Πρέπει να επιλέξετε ημερομηνία")
        
        # Check whether the employee has asked for start or end dates not within the current year
        current_year = datetime.datetime.now().year
        if start.year != current_year:
            msg = "Θα πρέπει η ημερομηνία να είναι εντός του %d" %current_year           
            self.add_error('start', msg)
        
        # Check whether the employee has for leave within the current or the next month
        current_month = datetime.datetime.now().month

        if start.month not in [current_month, current_month + 1]:
            msg = "Θα πρέπει η ημερομηνία να είναι εντός του τρέχοντος ή του επόμενου μήνα"           
            self.add_error('start', msg)

        # Check to see if employee asks for more hours than allowed
        
        no_hours = cleaned_data.get('number_of_hours')
        if no_hours <= 0:
            msg = "Δεν μπορείτε να δηλώσετε αρνητικό ή μηδενικό αριθμό ωρών!"           
            self.add_error('number_of_hours', msg)

        
        taken_this_month = self.taken_this_month
        taken_next_month = self.taken_next_month
        limit = self.limit

        if start.month == current_month:
            if  no_hours + taken_this_month > limit:
                raise ValidationError("Με αυτή την επιλογή ξεπερνάτε το όριο σας εντός του μήνα!")
        
        elif start.month == current_month + 1:
            if  no_hours + taken_next_month > limit:
                raise ValidationError("Με αυτή την επιλογή ξεπερνάτε το όριο σας εντός του μήνα!")   
        
    class Meta:
        
        model = Leave

        fields = ['start', 'number_of_hours', 'in_day',
                  'comments_applicant']
        
        labels = LEAVE_LABELS_HOURLY
                
class DetailHourlyForm(ModelForm):

    def __init__(self, *args, **kwargs):
        disabled = kwargs.pop('disabled', True)

        super().__init__(*args, **kwargs)
        for key in self.fields:
           self.fields[key].disabled = disabled

    class Meta:

        model = Leave

        fields = ['created_date', 'leave_type', 
                  'status', 'start',
                  'number_of_hours', 'in_day', 'approved_by', 'approved_date',
                  'comments_applicant', 
                  'comments_decision']
     
        labels = LEAVE_LABELS_HOURLY

class ParentalForm(ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        #self.fields['related_document'].required = True
        
    def clean(self):

        cleaned_data = super().clean()

        # Check if dates are in the right order
        start = cleaned_data.get('start')
        if not start:
             raise ValidationError("Πρέπει να επιλέξετε ημερομηνία")
        
        # Check whether the employee has asked for start or end dates not within the current year
        current_year = datetime.datetime.now().year
        if start.year != current_year:
            msg = "Θα πρέπει η ημερομηνία να είναι εντός του %d" %current_year           
            self.add_error('start', msg)
            
        # Check whether the employee has for leave within the current or the next month
        current_month = datetime.datetime.now().month

        if start.month not in [current_month, current_month + 1]:
            msg = "Θα πρέπει η ημερομηνία να είναι εντός του τρέχοντος ή του επόμενου μήνα"           
            self.add_error('start', msg)

        # Check to see if employee asks for more hours than allowed
        
        no_hours = cleaned_data.get('number_of_hours')
        if no_hours <= 0:
            msg = "Δεν μπορείτε να δηλώσετε αρνητικό ή μηδενικό αριθμό ωρών!"                 
            self.add_error('number_of_hours', msg)
        
        taken_this_year = self.taken_this_year
        limit = self.limit

        if start.month == current_month:
            if  no_hours + taken_this_year > limit:
                raise ValidationError("Με αυτή την επιλογή ξεπερνάτε το όριο σας εντός του έτους!")
               
    class Meta:
        
        model = Leave

        fields = ['start', 'number_of_hours',
                  'comments_applicant', 'related_document']
        
        labels = LEAVE_LABELS_HOURLY
                
class DetailParentalForm(ModelForm):

    def __init__(self, *args, **kwargs):
        disabled = kwargs.pop('disabled', True)

        super().__init__(*args, **kwargs)
        for key in self.fields:
           self.fields[key].disabled = disabled

    class Meta:

        model = Leave

        fields = ['created_date', 'leave_type', 
                  'status', 'start',
                  'number_of_hours', 'approved_by', 'approved_date',
                  'comments_applicant', 
                  'comments_decision']
     
        labels = LEAVE_LABELS_HOURLY


# Form for special leaves
class SpecialForm(ModelForm):

    def clean(self):

        year = datetime.datetime.now().year
        cleaned_data = super().clean()

        # Check if dates are in the right order
        start = cleaned_data.get('start')
        end = cleaned_data.get('end')

        
        if (not start) or (not end):
            raise ValidationError("Συμπληρώστε τις ημερομηνίες")

        if start > end:
            msg = "H ημερομηνία στο πεδίο Από πρέπει να είναι προγενέστερη ή ίδια με την ημερομηνία στο πεδίο Εώς"
            self.add_error('start', msg)
            self.add_error('end', msg)
        
        no_days = working_days(start, end)
        sub_type = cleaned_data['sub_type']
        yearly_max = self.employee.special_yearly_max(sub_type)
        each_max = self.employee.special_each_max(sub_type)
        pending = self.employee.special_pending(sub_type)
        taken = self.employee.special_taken(sub_type, year)
        print(sub_type)
        print(no_days, each_max, yearly_max)

        if pending:
            raise forms.ValidationError("""
                Έχετε ήδη μία ειδική άδεια αυτής της κατηγορίας υπό έγκριση. Θα πρέπει να εγκριθεί ή να απορριφθεί πρώτα αυτή πριν προχωρήσετε σε νέα αίτηση.
                """)

        if each_max:
            if no_days > each_max:
                raise forms.ValidationError('Στο συγκεκριμένο τύπο άδειας δεν μπορείτε να ζητήσετε παραπάνω από %d μέρες.' %each_max)

            if no_days > each_max:
                raise forms.ValidationError('Στο συγκεκριμένο τύπο άδειας δεν μπορείτε να ζητήσετε παραπάνω από %d μέρες.' %each_max)
            
        if yearly_max:
            if no_days > yearly_max:
                raise forms.ValidationError('Στο συγκεκριμένο τύπο άδειας δεν μπορείτε να ζητήσετε παραπάνω από %d μέρες κατ έτος.' %yearly_max)

            if no_days + taken > yearly_max:
                raise forms.ValidationError("""
                 Στο συγκεκριμένο τύπο άδειας ζητάτε %d μέρες ενώ έχετε ήδη %d μέρες εγκεκριμένης άδειας και δεν μπορείτε να ζητήσετε παραπάνω από %d μέρες κατ' έτος'
                 """ %(no_days, taken, yearly_max) )
            
        if sub_type == Leave.SPECIAL_SICK_CHILD:
            related_document = self.cleaned_data.get('related_document')
            if not related_document:
                self.add_error('related_document', 'Για αυτό το είδος άδειας πρέπει να επισυνάψεται το σχετικό έγγραφο')
                
            
        return cleaned_data

    class Meta:
        
        model = Leave

        fields = ['sub_type', 'start', 'end', 'comments_applicant', 'related_document']
        
        labels = LEAVE_LABELS

    def __init__(self, *args, **kwargs):

        employee = kwargs.pop('employee', None)
        super().__init__(*args, **kwargs)

        self.employee = employee
        self.fields['sub_type'].choices = self.employee.special_leave_choices()
    

class DetailSpecialForm(SpecialForm):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        for f in self.fields:
            self.fields[f].disabled = True

    class Meta:

        model = Leave

        fields = ['sub_type', 'created_date', 'leave_type', 
                  'status', 'start', 'end',
                  'number_of_days', 'approved_by', 'approved_date',
                  'comments_applicant', 'related_document',
                  'comments_decision']
     
        labels = LEAVE_LABELS

# Form to be used for commenting when deciding for a leave.
class CommentForm(ModelForm):

    class Meta:

        model = Leave

        fields = ['comments_decision']

        labels = LEAVE_LABELS

class HrModelForm(ModelForm):

    def __init__(self, *args, **kwargs):
        disabled = kwargs.pop('disabled', True)
        super().__init__(*args, **kwargs)
        for key in self.fields:
           self.fields[key].disabled = disabled

    class Meta:

        model = Leave
        fields = LEAVE_FIELDS
        labels = LEAVE_LABELS
        widgets = {'applicant' : autocomplete.ModelSelect2(url='leavesapp:employee-autocomplete'),
                   'approved_by' : autocomplete.ModelSelect2(url='leavesapp:employee-autocomplete')                  
                  }

class HrTimeOffForm(HrModelForm):

    class Meta(HrModelForm.Meta):

        fields = LEAVE_FIELDS_HR_TIMEOFF        

class HrSickForm(HrModelForm):

    class Meta(HrModelForm.Meta):

        fields = LEAVE_FIELDS_HR_SICK          

class HrHourlyForm(HrModelForm):

    class Meta(HrModelForm.Meta):

        fields = LEAVE_FIELDS_HR_HOURLY
        labels = LEAVE_LABELS_HOURLY          

class HrParentalForm(HrModelForm):

    class Meta(HrModelForm.Meta):

        fields = LEAVE_FIELDS_HR_PARENTAL          
        labels = LEAVE_LABELS_HOURLY

class HrSpecialForm(HrModelForm):

    class Meta(HrModelForm.Meta):

        fields = LEAVE_FIELDS_HR_SPECIAL          

class HrSickByDeclarationForm(HrModelForm):
    
    class Meta(HrModelForm.Meta):

        fields = LEAVE_FIELDS_HR_SICK_BY_DECLARATION         
        labels = LEAVE_LABELS_SICK_BY_DECLARATION    

     
def leave_detail_form(*args, leave_type=None, **kwargs):
    if leave_type == Leave.TIMEOFF_LEAVE:
        return HrTimeOffForm(*args, **kwargs)
    elif leave_type == Leave.SICK_LEAVE:
        return HrSickForm(*args, **kwargs)
    elif leave_type == Leave.HOURLY_LEAVE:
        return HrHourlyForm(*args, **kwargs)
    elif leave_type == Leave.PARENTAL_LEAVE:
        return HrParentalForm(*args, **kwargs)
    elif leave_type == Leave.SPECIAL_LEAVE:
        return HrSpecialForm(*args, **kwargs)
    elif leave_type == Leave.SICK_BY_DEC_LEAVE:
        return HrSickByDeclarationForm(*args, **kwargs)

    
    
class StatsForm(Form):
    display_name = forms.ModelChoiceField(queryset = Employee.objects.all(),
                                          required=False,
                                          label = 'Εργαζόμενος', widget=autocomplete.ModelSelect2(url='leavesapp:employee-autocomplete'))    
    reference_year = forms.IntegerField(label = 'Έτος αναφοράς', required=False)
    reference_month = forms.IntegerField(label = 'Μήνας αναφοράς', required=False)
    leave_type = forms.ChoiceField(label = 'Τύπος Άδειας', required=False, choices = [(None, '-----')] + Leave.LEAVE_CHOICES)
    status = forms.ChoiceField(label = 'Κατάσταση', required=False, choices = [(None, '-----')] + Leave.STATUS_CHOICES)
    subm_start = forms.DateField(label = 'Ημερομηνία αίτησης: Από ', required = False, input_formats=settings.DATE_INPUT_FORMATS)
    subm_end = forms.DateField(label = 'Ημερομηνία αίτησης: Εώς ', required = False, input_formats=settings.DATE_INPUT_FORMATS)
    
    
   
    
       
            
