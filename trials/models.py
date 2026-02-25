from django.db import models


class Trial(models.Model):
    PHASE_CHOICES = [
        ("Phase I", "Phase I"),
        ("Phase II", "Phase II"),
        ("Phase III", "Phase III"),
        ("Phase IV", "Phase IV"),
        ("Other", "Other"),
    ]
    STATUS_CHOICES = [
        ("Planning", "Planning"),
        ("Active", "Active"),
        ("Paused", "Paused"),
        ("Closed", "Closed"),
    ]

    # Basic info
    name = models.CharField(max_length=200, unique=True)
    protocol_number = models.CharField(max_length=100, blank=True)
    phase = models.CharField(max_length=20, choices=PHASE_CHOICES, default="Other")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Planning")
    therapeutic_area = models.CharField(max_length=200, blank=True)
    sponsor = models.CharField(max_length=200, blank=True)
    principal_investigator = models.CharField(max_length=200, blank=True)

    # Timeline
    start_date = models.DateField(null=True, blank=True)
    original_end_date = models.DateField(null=True, blank=True)
    current_end_date = models.DateField(null=True, blank=True)

    # Budget / resources
    original_budget = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    current_budget = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)

    # Enrollment / sites
    original_enrollment_target = models.IntegerField(null=True, blank=True)
    current_enrollment = models.IntegerField(null=True, blank=True)
    original_sites_count = models.IntegerField(null=True, blank=True)
    current_sites_count = models.IntegerField(null=True, blank=True)

    # Endpoints (store as lists)
    primary_endpoints = models.JSONField(default=list, blank=True)
    secondary_endpoints = models.JSONField(default=list, blank=True)

    notes = models.TextField(blank=True)

    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class TrialVersion(models.Model):
    trial = models.ForeignKey(Trial, on_delete=models.CASCADE, related_name="versions")
    saved_at = models.DateTimeField(auto_now_add=True)
    editor = models.CharField(max_length=200, blank=True)
    note = models.CharField(max_length=500, blank=True)
    snapshot = models.JSONField()  # full snapshot of trial fields

    def __str__(self):
        return f"{self.trial.name} v{self.id}"


class ScopeCheck(models.Model):
    trial = models.ForeignKey(Trial, on_delete=models.CASCADE, related_name="scope_checks")
    checked_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10)  # GREEN/RED
    alerts = models.JSONField(default=list, blank=True)

    def __str__(self):
        return f"{self.trial.name} {self.status}"
