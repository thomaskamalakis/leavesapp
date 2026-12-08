from rest_framework import serializers
from django.contrib.auth.models import User
from leavesapp.models import Leave, Employee

class LeaveSerializer(serializers.ModelSerializer):
    leave_id = serializers.IntegerField(source='id', read_only=True)
    username = serializers.CharField(source='applicant.user.username', read_only=True)
    class Meta:
        model = Leave
        fields = ['leave_id', 'username', 'status', 'created_date', 'approved_date', 
                  'leave_type', 'start', 'end', 'sub_type', 'number_of_hours',
                  'in_day', 'reference_year', 'reference_month', 'comments_applicant', 'comments_decision']

class StaffLeavesLeftSerializer(serializers.Serializer):
    username = serializers.CharField()
    stats = serializers.JSONField(required=False)