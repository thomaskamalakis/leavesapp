from django.urls import path

from .views import staffLeave, staffLeavesLeft
from rest_framework.authtoken import views

app_name = "api"
urlpatterns = [

    path('leaves/', staffLeave.as_view() ),
    path('leaves/left/', staffLeavesLeft.as_view() ),
    path('auth/', views.obtain_auth_token)             
]