from django.shortcuts import render, redirect, get_object_or_404
from .models import Employee, WorkDay, EmployeePayChange, PayrollRecord
from django import forms
from django.urls import reverse
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login as auth_login, authenticate
from django.contrib.auth.models import User
class EmailAuthenticationForm(forms.Form):
	email = forms.EmailField(label='Email')
	password = forms.CharField(widget=forms.PasswordInput)

	def clean(self):
		cleaned_data = super().clean()
		email = cleaned_data.get('email')
		password = cleaned_data.get('password')
		if email and password:
			try:
				user = User.objects.get(email=email)
			except User.DoesNotExist:
				raise forms.ValidationError('Invalid email or password.')
			user = authenticate(username=user.username, password=password)
			if not user:
				raise forms.ValidationError('Invalid email or password.')
			cleaned_data['user'] = user
		return cleaned_data

def login_email(request):
	if request.method == 'POST':
		form = EmailAuthenticationForm(request.POST)
		if form.is_valid():
			user = form.cleaned_data['user']
			auth_login(request, user)
			return redirect('employee_list')
	else:
		form = EmailAuthenticationForm()
	return render(request, 'payroll/login.html', {'form': form})
from .models import Employee, WorkDay, EmployeePayChange


def home(request):
	return render(request, 'payroll/home.html')

@login_required
def profile(request):
	return render(request, 'payroll/profile.html', {'user': request.user})

@login_required
def employee_detail(request, pk):
	employee = get_object_or_404(Employee, pk=pk)
	return render(request, 'payroll/employee_detail.html', {'employee': employee})


class EmployeeForm(forms.ModelForm):
	class Meta:
		model = Employee
		fields = ['name', 'payrate']

class WorkDayForm(forms.ModelForm):
	class Meta:
		model = WorkDay
		fields = ['employee', 'date']
		widgets = {
			'date': forms.DateInput(attrs={'type': 'date'})
		}


@login_required
def employee_list(request):
	employees = Employee.objects.filter(is_archived=False).order_by('name')
	return render(request, 'payroll/employee_list.html', {'employees': employees})



@login_required
def employee_archived_list(request):
	employees = Employee.objects.filter(is_archived=True).order_by('name')
	return render(request, 'payroll/employee_archived_list.html', {'employees': employees})


@login_required
def employee_add(request):
	if request.method == 'POST':
		form = EmployeeForm(request.POST)
		if form.is_valid():
			form.save()
			return redirect('employee_list')
	else:
		form = EmployeeForm()
	return render(request, 'payroll/employee_form.html', {'form': form})



@login_required
def employee_archive(request, pk):
	employee = get_object_or_404(Employee, pk=pk)
	employee.archive()
	return redirect('employee_list')


@login_required
def employee_unarchive(request, pk):
	employee = get_object_or_404(Employee, pk=pk)
	employee.unarchive()
	return redirect('employee_list')


@login_required
def workday_add(request):
	if request.method == 'POST':
		form = WorkDayForm(request.POST)
		if form.is_valid():
			form.save()
			return redirect('employee_list')
	else:
		form = WorkDayForm()
	return render(request, 'payroll/workday_form.html', {'form': form})

class EmployeePayChangeForm(forms.Form):
	new_payrate = forms.DecimalField(max_digits=10, decimal_places=2, label='New Payrate')
def change_payrate(request, pk):
	employee = get_object_or_404(Employee, pk=pk)
	if request.method == 'POST':
		form = EmployeePayChangeForm(request.POST)
		if form.is_valid():
			new_payrate = form.cleaned_data['new_payrate']
			old_payrate = employee.payrate
			if new_payrate != old_payrate:
				EmployeePayChange.objects.create(
					employee=employee,
					old_payrate=old_payrate,
					new_payrate=new_payrate
				)
				employee.payrate = new_payrate
				employee.save()
			return redirect('employee_detail', pk=employee.pk)
	else:
		form = EmployeePayChangeForm()
	return render(request, 'payroll/change_payrate.html', {'employee': employee, 'form': form})
@login_required
def change_payrate(request, pk):
	employee = get_object_or_404(Employee, pk=pk)
	if request.method == 'POST':
		form = EmployeePayChangeForm(request.POST)
		if form.is_valid():
			new_payrate = form.cleaned_data['new_payrate']
			old_payrate = employee.payrate
			if new_payrate != old_payrate:
				EmployeePayChange.objects.create(
					employee=employee,
					old_payrate=old_payrate,
					new_payrate=new_payrate
				)
				employee.payrate = new_payrate
				employee.save()
			return redirect('employee_detail', pk=employee.pk)
	else:
		form = EmployeePayChangeForm()
	return render(request, 'payroll/change_payrate.html', {'employee': employee, 'form': form})



import datetime

@login_required
def payroll_list(request):
	employees = Employee.objects.filter(is_archived=False)
	payroll = []
	today = timezone.now().date()
	last_saturday = today - datetime.timedelta(days=(today.weekday() + 2) % 7)
	this_friday = last_saturday + datetime.timedelta(days=6)
	for emp in employees:
		days = emp.total_days_worked(start_date=last_saturday, end_date=this_friday)
		pay = emp.calculate_pay(start_date=last_saturday, end_date=this_friday)
		payroll.append({
			'employee': emp,
			'days': days,
			'pay': pay,
			'period_start': last_saturday,
			'period_end': this_friday
		})
	return render(request, 'payroll/payroll_list.html', {
		'payroll': payroll,
		'period_start': last_saturday,
		'period_end': this_friday
	})

class EmailUserCreationForm(forms.ModelForm):
	password1 = forms.CharField(label='Password', widget=forms.PasswordInput)
	password2 = forms.CharField(label='Confirm Password', widget=forms.PasswordInput)

	class Meta:
		model = User
		fields = ('username', 'email')

	def clean_email(self):
		email = self.cleaned_data.get('email')
		if User.objects.filter(email=email).exists():
			raise forms.ValidationError('Email already exists.')
		return email

	def clean(self):
		cleaned_data = super().clean()
		password1 = cleaned_data.get('password1')
		password2 = cleaned_data.get('password2')
		if password1 and password2 and password1 != password2:
			self.add_error('password2', 'Passwords do not match.')
		return cleaned_data

	def save(self, commit=True):
		user = super().save(commit=False)
		user.set_password(self.cleaned_data['password1'])
		if commit:
			user.save()
		return user

def signup(request):
	if request.method == 'POST':
		form = EmailUserCreationForm(request.POST)
		if form.is_valid():
			user = form.save()
			auth_login(request, user)
			return redirect('employee_list')
	else:
		form = EmailUserCreationForm()
	return render(request, 'payroll/signup.html', {'form': form})

@login_required
def finalize_payroll(request):
	import datetime
	today = timezone.now().date()
	last_saturday = today - datetime.timedelta(days=(today.weekday() + 2) % 7)
	this_friday = last_saturday + datetime.timedelta(days=6)
	employees = Employee.objects.filter(is_archived=False)
	for emp in employees:
		days = emp.total_days_worked(start_date=last_saturday, end_date=this_friday)
		pay = emp.calculate_pay(start_date=last_saturday, end_date=this_friday)
		PayrollRecord.objects.create(
			employee=emp,
			total_days=days,
			total_pay=pay,
			period_start=last_saturday,
			period_end=this_friday
		)
	return redirect('payroll_history')

@login_required
def payroll_history(request):
	records = PayrollRecord.objects.order_by('-period_end', '-employee__name')
	return render(request, 'payroll/payroll_history.html', {'records': records})