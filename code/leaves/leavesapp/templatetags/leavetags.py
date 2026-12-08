from django import template
from django.template.loader import render_to_string
from django.shortcuts import reverse, get_object_or_404
from leavesapp.models import Leave
from leavesapp.forms import TimeOffForm, SickByDeclarationForm, SickForm, HourlyForm, SpecialForm
from django.utils.safestring import mark_safe

def leave_form(leave_type):
    if leave_type == Leave.TIMEOFF_LEAVE:
        return TimeOffForm
    elif leave_type == Leave.SICK_LEAVE:
        return SickForm
    elif leave_type == Leave.HOURLY_LEAVE:
        return HourlyForm
    elif leave_type == Leave.PARENTAL_LEAVE:
        return HourlyForm
    elif leave_type == Leave.SPECIAL_LEAVE:
        return SpecialForm
    elif leave_type == Leave.SICK_BY_DEC_LEAVE:
        return SickByDeclarationForm


register = template.Library()

@register.filter
def bootstrap4_table(data):
    html = render_to_string('leavesapp/datatable.html', context= {'data': data})    
    return html

@register.filter
def leave_data(leave):
    html = ""
    form_class = leave_form(leave.leave_type)
    for k in form_class.Meta.fields:
        html += '%s : %s\n' %( form_class.Meta.labels[k], getattr(leave, k, '') )
    
    return mark_safe(html)

@register.filter
def leave_info(leave):
    return leave.info()
