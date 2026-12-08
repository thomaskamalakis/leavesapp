# from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
from .models import Leave
from mailer.gmail import notify
from .modelinfo import leave_info

def just_send_email(to, subj=settings.EMAIL_LEAVE_REQUEST_SUBJ, template=settings.EMAIL_LEAVE_DEFAULT_TEMPLATE, context = {}):
    if 'url' not in context:
        context['url'] = settings.EMAIL_DEFAULT_URL
    print(context['url'])
    html_message = render_to_string(template, context)
    plain_message = strip_tags(html_message)
    if not settings.DEBUG_EMAIL:    
        notify(to, subj, plain_message, cc=settings.EMAIL_LEAVE_ALWAYS_CC)
    else:
        print('To:', to)
        print('Subj:', subj)
        print('CC:', settings.EMAIL_LEAVE_ALWAYS_CC)
        print('Message:')
        print(plain_message)
        
def notify_for_leave(leave):

    for e in leave.must_inform.all():
        just_send_email(e.email, 
                        context = {'leave_type' : leave.leave_type,
                                   'display_name' : leave.applicant.display_name,
                                   'leave_desc' : leave_info(leave)})            
def notify_for_decision(leave):
    if leave.status == Leave.APPROVED:
        title = 'Έγκριση Άδειας'
        email_action = 'εγκρίθηκε'
    elif leave.status == Leave.DECLINED:
        title = 'Απόρριψη Άδειας'
        email_action = 'απορρίφθηκε'
    just_send_email(leave.applicant.email,
                    subj=title,
                    template='leavesapp/mail_decision.html', 
                    context = {'leave_type' : leave.leave_type,
                                'action' : email_action,
                                'created_date' : leave.created_date,
                                'leave_desc' : leave_info(leave)}) 
