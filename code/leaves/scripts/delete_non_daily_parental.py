from leavesapp.models import Leave

def run():
    for l in Leave.objects.filter(leave_type = Leave.PARENTAL_LEAVE).exclude(number_of_hours = 8):
        print(l)
        l.delete()