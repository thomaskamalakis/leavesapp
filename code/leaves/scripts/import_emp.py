from django.conf import settings
from leavesapp.models import Employee, LimitClass, Department
import csv

MAP = {'ΕΠΩΝΥΜΟ': 'surname',
       'ΟΝΟΜΑ':	'given_name',
       'ΟΝΟΜΑ ΠΑΤΡΟΣ' : 'fathers_name',
       'ΣΧΕΣΗ ΕΡΓΑΣΙΑΣ' : 'category',
       'ΚΑΤΗΓΟΡΙΑ-' : 'limit_class',
       'EMAIL' : 'email',
       'ΤΜΗΜΑ/ΜΟΝΑΔΑ' : 'department'
}

FILENAME = 'etep2.csv'
orig_keys = []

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
                emp_dicts.append(e)

    for e in emp_dicts:
        print(e)
        exists = Employee.objects.filter(email=e['email']).count() > 0
        if not exists:
            E = Employee(surname = e['surname'],
                        given_name = e['given_name'],
                        email = e['email'],
                        fathers_name = e['fathers_name'],
                        category = e['category'])
            E.limit_class = LimitClass.objects.get(title=e['limit_class'])
            if e['department'] != '':
                E.department = Department.objects.get(title=e['department'])

            E.save()
            print('Create employee with email ', e['email'])
        else:
            print(e['email'], 'already exists')
        

            