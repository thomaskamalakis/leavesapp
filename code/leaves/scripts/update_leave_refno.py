from leavesapp.models import Leave
import datetime
import time

def run():
    L = Leave.objects.filter(leave_type=Leave.SICK_LEAVE)
    for l in L:
        l.ref = None
        l.reference_number = None
        l.created_date = datetime.datetime.combine( l.start, datetime.datetime.min.time() )
        l.save(assign_ref=False)

    W = Leave.objects.filter(leave_type = Leave.SICK_LEAVE, ref__isnull=False)
        
    for l in Leave.objects.filter(leave_type=Leave.SICK_LEAVE).order_by('created_date'):
        year = l.reference_year
        ref_no = Leave.objects.next_ref_no_sick(year, date=l.created_date)
        l.ref = ref_no
        l.reference_number = 'ΑΝ' + str(l.reference_year) + '/' + str(l.ref)
        print(l.created_date,l.reference_number, year, Leave.objects.previous_ref_no_sick(year))
        l.save()
