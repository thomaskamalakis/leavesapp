from django.shortcuts import render
from rest_framework import status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from .serializers import LeaveSerializer, StaffLeavesLeftSerializer
from leavesapp.models import Employee, Leave
from django.contrib.auth.models import User
from rest_framework.exceptions import ParseError, NotFound
from datetime import date
import logging

class staffLeave(APIView):

    permission_classes = [permissions.IsAdminUser]

    def get(self, request, *args, **kwargs):
        usernames = request.GET.get('usernames', None)
        from_date = request.GET.get('from_date', None)
        to_date = request.GET.get('to_date', None)

        if not from_date:
            from_date = date.today().isoformat()

        if not to_date:
            to_date = from_date

        from_date = date.fromisoformat(from_date)
        to_date = date.fromisoformat(to_date)

        if usernames:
            username_list = [u.strip() for u in usernames.split(',') if u.strip()]
            users = User.objects.filter(username__in=username_list)
            employees = Employee.objects.filter(user__in=users)
            leaves = Leave.objects.filter(applicant__in=employees, created_date__date__lte=to_date, created_date__date__gte=from_date)
        else:
            leaves = Leave.objects.filter(created_date__date__lte=to_date, created_date__date__gte=from_date)

        leave_serializer = LeaveSerializer(leaves, many=True)
        return Response(leave_serializer.data, status=status.HTTP_200_OK)

class staffLeavesLeft(APIView):

    permission_classes = [permissions.IsAdminUser]

    def get(self, request, *args, **kwargs):
        usernames = request.GET.get('usernames')

        if usernames:
            username_list = [u.strip() for u in usernames.split(',') if u.strip()]
            users = User.objects.filter(username__in=username_list)
            employees = Employee.objects.filter(user__in=users)
        else:
            employees = Employee.objects.all()

        results = []
        for emp in employees:
            try:
                stats = emp.stats()
            except:
                stats = {}

            results.append({
                "username": emp.user.username,
                "stats": stats
            })

        serializer = StaffLeavesLeftSerializer(instance=results, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
