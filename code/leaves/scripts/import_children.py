from django.conf import settings
from leavesapp.models import Child, Employee
import csv
from datetime import datetime

MAP = {'ΟΝΟΜΑ ΠΑΙΔΙΟΥ': 'given_name',
       'ΕΠΩΝΥΜΟ ΠΑΙΔΙΟΥ':	'surname',
       'ΗΜΕΡΟΜΗΝΙΑ ΓΕΝΝΗΣΗΣ ΠΑΙΔΙΟΥ' : 'birth_date',
       'EMAIL ΥΠΑΛΛΗΛΟΥ': 'emp_mail'
}

FILENAME = 'children.csv'
orig_keys = []

children_dicts =[]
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
                children_dicts.append(e)

    for c in children_dicts:
        c['birth_date'] = datetime.strptime(c['birth_date'], "%d/%m/%Y").date()
        print(c)
        e = Employee.objects.get(email = c['emp_mail'])
        print(e)
        child = Child(given_name = c['given_name'],
                      surname = c['surname'],
                      birth_date = c['birth_date'])
        child.save()
        child.parents.set([e])
        child.save()  


    # for e in emp_dicts:
    #     exists = Employee.objects.filter(email=e['email']).count() > 0
    #     if not exists:
    #         E = Employee(surname = e['surname'],
    #                     given_name = e['given_name'],
    #                     email = e['email'],
    #                     fathers_name = e['fathers_name'],
    #                     category = e['category'])
    #         E.limit_class = LimitClass.objects.get(title=e['limit_class'])
    #         E.save()
    #         print('Create employee with email ', e['email'])
    #     else:
    #         print(e['email'], 'already exists')
        

            