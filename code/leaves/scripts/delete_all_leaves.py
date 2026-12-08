from leavesapp.models import Leave

def run():
    for l in Leave.objects.all():
        l.delete()