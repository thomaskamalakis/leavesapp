from django.conf import settings
from leavesapp.models import Employee, LimitClass, Leave
import csv
import difflib
from datetime import datetime

MAP = {'Eπώνυμο': 'surname',
       'Όνομα':	'given_name',
       'Τύπος Άδειας' : 'leave_type',
       'Ημερομηνία Έναρξης' : 'start',
       'Ημερομηνία Λήξης' : 'end',
       'Ημέρες Άδειας' : 'no_days'
}

FILENAME = 'leaves2023.csv'
orig_keys = []

PUNC = {'Ά': 'Α',
        'Έ': 'Ε',
        'Ή' : 'Η',
        'Ί' : 'Ι',
        'Υ' : 'Υ',
        'Ο' : 'Ο',
        'Ώ' : 'Ω'
        }

def remove_punc(s):
    u = s
    for k, v in PUNC.items():
        u = u.replace(k, v)
    return u.upper()

emp_dicts =[]
def run():
    with open(FILENAME,'r') as f:
        reader = csv.reader(f, delimiter= ';')
        for i, row in enumerate(reader):
            if i==0:
                for k in row:
                    orig_keys.append(k)
            else:
                e = {}
                for j, v in enumerate(row):
                    k = orig_keys[j]
                    if k in MAP:
                        e[ MAP[k] ] = row[j]    
                print(e) 
                emp_dicts.append(e)
    print(emp_dicts)

    all_employees = Employee.objects.all()
    employee_surnames = [remove_punc(x.surname.upper()) for x in all_employees]
    
    for leave in emp_dicts:
        leave_surname = remove_punc(leave['surname'])
        matches = difflib.get_close_matches(remove_punc(leave_surname), employee_surnames, cutoff=0.8)
        if len(matches) > 0:
            match = matches[0]
            i = employee_surnames.index(match)
            leave_type = leave['leave_type']
            employee = Employee.objects.all()[i]
            print(employee, match)
                
            if leave_type == 'ΚΑΝΟΝΙΚΗ':
                start = datetime.strptime(leave['start'],'%d/%m/%Y')
                end = datetime.strptime(leave['end'],'%d/%m/%Y')
                no_days = leave['no_days']
                L = Leave(applicant = employee,
                          created_date = datetime.now(),
                          leave_type = Leave.TIMEOFF_LEAVE,
                          status = Leave.APPROVED,
                          number_of_days = no_days,
                          start = start,
                          end = end,
                          reference_year = start.year,
                          reference_month = start.month)
                L.save()
            if leave_type=='ΑΝΑΡΡΩΤΙΚΗ Υ.Δ.':
                start = datetime.strptime(leave['start'],'%d/%m/%Y')
                end = start
                no_days = 1
                L = Leave(applicant = employee,
                          created_date = datetime.now(),
                          leave_type = Leave.SICK_BY_DEC_LEAVE,
                          status = Leave.APPROVED,
                          number_of_days = no_days,
                          start = start,
                          end = end,
                          reference_year = start.year,
                          reference_month = start.month)
                L.save()
            if leave_type in ['ΕΠΙΜΟΡΦΩΤΙΚΗ', 'ΕΞΕΤΑΣΕΩΝ', 'ΑΔΕΙΑ ΕΞΕΤΑΣΕΩΝ', 'ΕΚΠΑΙΔΕΥΤΙΚΗ']:
                start = datetime.strptime(leave['start'],'%d/%m/%Y')
                end = start
                no_days = 1
                L = Leave(applicant = employee,
                          created_date = datetime.now(),
                          leave_type = Leave.SPECIAL_LEAVE,
                          sub_type = Leave.LEAVE_SUBTYPE_CHOICES,
                          status = Leave.APPROVED,
                          number_of_days = no_days,
                          start = start,
                          end = end,
                          reference_year = start.year,
                          reference_month = start.month)
                L.save()
            


        

            