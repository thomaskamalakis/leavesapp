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
       'Ημέρες Άδειας' : 'no_days',
       'Έτος' : 'reference_year'
       }

M = {v : k for k,v in MAP.items()}

USER_FILE = 'users.csv.init'
LEAVE_FILES = ['leaves2024new.csv.init']
LEAVE_TYPES = 'leave_types2.csv.init'
OTHER_DEPARTMENT = Department.objects.get(title='Άλλο')
REMOVE_FROM = datetime(2024,1,1)

errors = []
def ma(d):
    tz=timezone.get_current_timezone()
    return timezone.make_aware(d, timezone=tz)

def run():

    leaves_to_delete = Leave.objects.filter(start__gt = REMOVE_FROM)
    for leave in leaves_to_delete:
        leave.delete()
        
    with open(USER_FILE, 'r') as f:
        reader = csv.DictReader(f, delimiter=',')
        users_csv = [u for u in reader]

    users = { k['display_name'].strip() : k['email'].strip() for k in users_csv }

    with open(LEAVE_TYPES, 'r') as f:
        reader = csv.DictReader(f, delimiter=',')
        leave_types = [l for l in reader]

    type_map = { l['csv'] : (l['type'], l['sub_type']) for l in leave_types}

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
            t, s = type_map[ltype]

            year = l[M['reference_year']]
                
            if year == '':
                year = start.year
            else:
                year = int(year)
            
            try:
                end = ma( datetime.strptime(l[M['end']],'%d/%m/%Y') )
            except ValueError:
                end = start
            
            no_days = l[M['no_days']]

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
                    P = P[0]
                    
                L = Leave(
                    start = start,
                    end = end,
                    number_of_days = no_days,
                    number_of_hours = 0,
                    status = Leave.APPROVED,
                    reference_year = year,
                    reference_month = start.month,
                    leave_type = leave_type,
                    applicant = P
                )

                   
                if t == 'SPECIAL':
                    if s == 'CHECK_DATE':
                        if start.month == 1 or start.month == 12:
                            L.sub_type = Leave.SPECIAL_CHRISTMAS
                        else:
                            L.sub_type = Leave.SPECIAL_EASTER
                    else:
                        sub_type = eval('Leave.SPECIAL_' + s) 
                        L.sub_type = sub_type   

                L.save()    
                
        except:
            print('Could not import leave: ',display_name, email, start, end, no_days, t , s, year)
            errors.append([display_name, email, start, end, no_days, t , s, year])
            traceback.print_exc()
    print(errors)

    