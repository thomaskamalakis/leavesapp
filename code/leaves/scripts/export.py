from django.conf import settings
from leavesapp.models import Employee, LimitClass, Child, Department
import csv


def export_to_csv(model, filename):
    objs = model.objects.all()
    fields = objs[0].export_dict().keys()
    obj_dicts = []
    for obj in objs:
        print(obj)
        obj_dicts.append( obj.export_dict() )

    with open(filename, 'w') as f:
        writer = csv.DictWriter(f, fieldnames=fields, delimiter=';', quoting=csv.QUOTE_ALL)
        writer.writeheader()
        for obj_dict in obj_dicts:
            print(obj_dict)
            writer.writerow(obj_dict)

    
def run():
    export_to_csv(Employee, 'employees.csv.init')
    export_to_csv(Child, 'children.csv.init')
    export_to_csv(LimitClass, 'limitclass.csv.init')
    export_to_csv(Department, 'departments.csv.init')
    
    
