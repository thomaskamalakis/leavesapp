from django.conf import settings
from leavesapp.models import Employee, LimitClass, Leave, Department
import csv
from datetime import datetime
import traceback
from django.utils import timezone

MAP = {'Eπώνυμο': 'surname',
       'Όνομα':	'given_name',
       'Τύπος Άδειας' : 'leave_type',
       'Ημερομηνία Έναρξης' : 'start',
       'Ημερομηνία Λήξης' : 'end',
       'Ώρες Άδειας' : 'no_hours',
       'Έτος' : 'reference_year'
       }

M = {v : k for k,v in MAP.items()}

USER_FILE = 'users.csv.init'
LEAVE_FILES = ['hourly_leaves.csv.init']
LEAVE_TYPES = 'hourly_types.csv.init'
OTHER_DEPARTMENT = Department.objects.get(title='Άλλο')

errors = []
def ma(d):
    tz=timezone.get_current_timezone()
    return timezone.make_aware(d, timezone=tz)

def run():
        
    with open(USER_FILE, 'r') as f:
        reader = csv.DictReader(f, delimiter=',')
        users_csv = [u for u in reader]

    users = { k['display_name'].strip() : k['email'].strip() for k in users_csv }

    with open(LEAVE_TYPES, 'r') as f:
        reader = csv.DictReader(f, delimiter=',')
        leave_types = [l for l in reader]

    type_map = { l['csv'] : l['type'] for l in leave_types}

    leaves = []
    for leave_file in LEAVE_FILES:
        with open (leave_file, 'r') as f:
            reader = csv.DictReader(f, delimiter=',')
            leaves += [l for l in reader]
        print('Leaves', len(leaves))

    for l in leaves:
        try:
            display_name = l['display_name'].strip()
            email = users[display_name]
            start = ma( datetime.strptime(l[M['start']],'%d/%m/%Y') )
            ltype = l[M['leave_type']]
            t = type_map[ltype]

            year = l[M['reference_year']]
                
            if year == '':
                year = start.year
            else:
                year = int(year)
            
            try:
                end = ma( datetime.strptime(l[M['end']],'%d/%m/%Y') )
            except ValueError:
                end = start
            
            no_hours = l[M['no_hours']]

            if ',' in no_hours:
                no_hours = no_hours.split(',')[0]
            
            if '.' in no_hours:
                no_hours = no_hours.split('.')[0]
            

            leave_type = eval('Leave.' + t + '_LEAVE')
            if email != '':
                P = Employee.objects.filter(email = email)
                if len(P) == 0:
                    print('There is no employee %s with email: %s' %(display_name,email) )
                    split_d = display_name.strip().split(' ')
                    surname = split_d[0]
                    given_name = split_d[1]
                    print('Creating profile with %s %s ' %(surname, given_name))
                    P = Employee(email=email, surname=surname, given_name=given_name, department = OTHER_DEPARTMENT)
                    P.save()
                else:
                    P=P[0]
                    
                L = Leave(
                    start = start,
                    end = end,
                    number_of_days = 0,
                    number_of_hours = no_hours,
                    status = Leave.APPROVED,
                    reference_year = year,
                    reference_month = start.month,
                    leave_type = leave_type,
                    applicant = P
                )

                L.save()    
                
        except:
            print('Could not import leave: ',display_name, start, end, no_hours, t , year)
            errors.append([display_name, email, start, end, no_hours, t, year])
            traceback.print_exc()
    print(errors)

