from django.conf import settings
from leavesapp.models import Employee, LimitClass, Department, Scope
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission

employees = [{
    'surname' : 'Vader',
    'given_name' : 'Darth',
    'fathers_name' : 'Palp',
    'email' : 'darth@example.com',
    'category' : ''
    },
    {
    'surname' : 'Skywalker',
    'given_name' : 'Anakin',
    'fathers_name' : 'Palp',
    'email' : 'anakin@example.com',
    'category' : ''
    },
    {
    'surname' : 'Palpatine',
    'given_name' : 'Sheev',
    'fathers_name' : 'Palp',
    'email' : 'sheev@example.com',
    'category' : ''
    },
    {
    'surname' : 'Organa',
    'given_name' : 'Leia',
    'fathers_name' : 'Anakin',
    'email' : 'leia@example.com',
    'category' : ''
    },
    {
    'surname' : 'Solo',
    'given_name' : 'Han',
    'fathers_name' : 'Anakin',
    'email' : 'solo@example.com',
    'category' : ''
    },
    {
    'surname' : 'Yoda',
    'given_name' : 'Master',
    'fathers_name' : 'Force',
    'email' : 'yoda@example.com',
    'category' : ''
    }
]

departments= [
    { 
        'title' : 'Κέντρο Πληροφορικής και Δικτύων',
        'short_code' : 'ΚΠΔ',
    },
    {
        'title' : 'Τμήμα Προσωπικού',
        'short_code' : 'ΤΠ'
    }
]

limit_classes = [
    {   'title' : 'Sith Lord',
        'this_year_max' : 25,
        'last_year_max' : 20,        
        'hourly_max' : 8
     },
     {  'title' : 'Storm Trooper',
        'this_year_max' : 20,
        'last_year_max' : 15,        
        'hourly_max' : 5
     }

]

supervisors =  { 'ΚΠΔ' : 'solo@example.com',
                 'ΤΠ' : 'leia@example.com' }

aboves  =  { 'ΚΠΔ' : 'leia@example.com',
            'ΤΠ' : 'yoda@example.com' }

classes = { 'darth@example.com' : 'Storm Trooper',
            'solo@example.com' : 'Storm Trooper',
            'sheev@example.com' : 'Storm Trooper',
            'anakin@example.com' : 'Storm Trooper',
            'leia@example.com' : 'Sith Lord',
            'yoda@example.com' : 'Sith Lord'            
           }

emp_deps = { 'darth@example.com' : 'ΚΠΔ',
             'solo@example.com' : 'ΚΠΔ',
             'sheev@example.com' : 'ΚΠΔ',
             'anakin@example.com' : 'ΚΠΔ',
             'leia@example.com' : 'ΤΠ',
             'yoda@example.com' : 'ΤΠ'            
           }
def run():
    # Create superuser
    User = get_user_model()
    User.objects.create_superuser('admin', 'admin@example.com', 'hua123##')
    full_hr = Permission.objects.get(codename = 'full_hr')
    user = User.objects.get(username = 'admin')
    user.user_permissions.add(full_hr)


    # Create employees
    for e in employees:
        username = e['email'].split('@')[0]
        U = User.objects.create_user(username, e['email'], "hua123##")
        E = Employee( **e, user = U)
        E.save()
        print(E)

    # Create departments
    for d in departments:
        D = Department( **d )
        D.save()
        print(D)

    # Create classes
    for l in limit_classes:
        L = LimitClass( **l )
        L.save()
        print(L)

    # Assign supervisors and aboves
    for code, sup in supervisors.items():
        department = Department.objects.get(short_code = code)
        supervisor = Employee.objects.get(email = sup)
        department.supervisor = supervisor
        department.save()
        print(department)
        
    for code, above in aboves.items():
        department = Department.objects.get(short_code = code)
        above = Employee.objects.get(email = above)
        department.above = above
        department.save()
        print(department)
    
    # Assign classes and departments
    for e in employees:
        email = e['email']
        E = Employee.objects.get( email = email )
        D = Department.objects.get( short_code = emp_deps[email])
        E.department = D
        C = LimitClass.objects.get( title = classes[email])
        E.limit_class = C
        E.save()
        print(E)

    # Create HR group

    g = Group(name='HR')
    g.save()

    # Add admin to HR group
    u = User.objects.get(username='admin')
    u.groups.add(g)

    # Create an HR user
    u = User.objects.create_user('hr', 'hr@example.com', 'hua123##')
    G = Group.objects.get(name='HR')
    u.groups.add(G)
    u.save()

    # Create test scope
    u = User.objects.get( username = 'hr')
    d = Department.objects.get( short_code = 'ΚΠΔ')
    s = Scope(user = u)
    s.save()
    s.departments.add( d )
    s.save()    
    department_hr = Permission.objects.get(codename = 'department_hr')
    u.user_permissions.add(department_hr)
    s.save()
    