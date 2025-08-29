from django.urls import path

from . import views
from django.contrib.auth.views import LogoutView


urlpatterns = [
    path('', views.home, name='home'),
    path('profile/', views.profile, name='profile'),
    path('employees/', views.employee_list, name='employee_list'),
    path('employee/<int:pk>/', views.employee_detail, name='employee_detail'),
    path('employee/<int:pk>/change_payrate/', views.change_payrate, name='change_payrate'),
    path('employees/archived/', views.employee_archived_list, name='employee_archived_list'),
    path('employee/add/', views.employee_add, name='employee_add'),
    path('employee/<int:pk>/archive/', views.employee_archive, name='employee_archive'),
    path('employee/<int:pk>/unarchive/', views.employee_unarchive, name='employee_unarchive'),
    path('workday/add/', views.workday_add, name='workday_add'),
    path('payroll/', views.payroll_list, name='payroll_list'),
    path('signup/', views.signup, name='signup'),
    path('login/', views.login_email, name='login'),
    path('logout/', LogoutView.as_view(next_page='login'), name='logout'),
    path('payroll/finalize/', views.finalize_payroll, name='finalize_payroll'),
    path('payroll/history/', views.payroll_history, name='payroll_history'),
]