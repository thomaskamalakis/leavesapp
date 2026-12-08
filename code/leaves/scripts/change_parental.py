from leavesapp.models import Leave

def run():
    parental_leaves = Leave.objects.filter(leave_type = Leave.PARENTAL_LEAVE)
    for l in parental_leaves:
        l.number_of_hours = 8
        l.save()