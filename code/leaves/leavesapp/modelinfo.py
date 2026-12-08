from .models import Leave

def leave_info(leave):
    m = ""
    l = leave
    m = f"""
Αιτών: {l.applicant}
Ημερομηνία Αίτησης: {l.created_date.strftime('%Y-%m-%d')}
Τύπος Άδειας: {l.leave_type}
Κατάσταση: {l.status}
Σχόλια Αίτησης: {l.comments_applicant}
Τμήμα: {l.applicant.department}
Έτος Αναφοράς: {l.reference_year}
Μήνας Αναφοράς: {l.reference_month}
"""
    if l.leave_type == Leave.SPECIAL_LEAVE:
        m += f'Τύπος Άδειας: {l.sub_type}'
    
    if l.leave_type in [Leave.HOURLY_LEAVE, Leave.PARENTAL_LEAVE]:
        m += f'Ημερομηνία Άδειας: {l.start.strftime('%Y-%m-%d')}\n'
        m += f'Aριθμός Ώρων: {l.number_of_hours}\n'
    else:
        m += f'Ημερομηνία Άδειας: {l.start.strftime('%Y-%m-%d')} εώς {l.end.strftime('%Y-%m-%d')}\n'
        m += f'Aριθμός Ημερών: {l.number_of_days}\n'
    return m    



    


