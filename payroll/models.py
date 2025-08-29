from django.db import models

class Employee(models.Model):
    name = models.CharField(max_length=100)
    payrate = models.DecimalField(max_digits=10, decimal_places=2)
    is_archived = models.BooleanField(default=False)

    def __str__(self):
        return self.name

    def archive(self):
        self.is_archived = True
        self.save()

    def unarchive(self):
        self.is_archived = False
        self.save()

    def total_days_worked(self, start_date=None, end_date=None):
        qs = self.workday_set.all()
        if start_date:
            qs = qs.filter(date__gte=start_date)
        if end_date:
            qs = qs.filter(date__lte=end_date)
        return qs.count()

    def calculate_pay(self, start_date=None, end_date=None):
        days = self.total_days_worked(start_date, end_date)
        return self.payrate * days

class WorkDay(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    date = models.DateField()

    def __str__(self):
        return f"{self.employee.name} - {self.date}"

    @property
    def daily_pay(self):
        return self.employee.payrate

class PayrollRecord(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    total_days = models.PositiveIntegerField()
    total_pay = models.DecimalField(max_digits=10, decimal_places=2)
    period_start = models.DateField()
    period_end = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payroll for {self.employee.name} ({self.period_start} to {self.period_end})"

class EmployeePayChange(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='pay_changes')
    old_payrate = models.DecimalField(max_digits=10, decimal_places=2)
    new_payrate = models.DecimalField(max_digits=10, decimal_places=2)
    changed_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if self.pk:
            raise Exception('Pay change records cannot be modified.')
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.employee.name}: {self.old_payrate} → {self.new_payrate} on {self.changed_at}"
