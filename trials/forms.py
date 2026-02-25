from django import forms
from .models import Trial


class TrialForm(forms.ModelForm):
    primary_endpoints_text = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 3}))
    secondary_endpoints_text = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 3}))

    class Meta:
        model = Trial
        fields = [
            "name", "protocol_number", "phase", "status",
            "therapeutic_area", "sponsor", "principal_investigator",
            "start_date", "original_end_date", "current_end_date",
            "original_budget", "current_budget",
            "original_enrollment_target", "current_enrollment",
            "original_sites_count", "current_sites_count",
            "notes",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # prefill text areas from JSON lists
        if self.instance and self.instance.pk:
            self.fields["primary_endpoints_text"].initial = "\n".join(self.instance.primary_endpoints or [])
            self.fields["secondary_endpoints_text"].initial = "\n".join(self.instance.secondary_endpoints or [])

    def clean(self):
        cleaned = super().clean()
        p = cleaned.get("primary_endpoints_text") or ""
        s = cleaned.get("secondary_endpoints_text") or ""
        cleaned["primary_endpoints"] = [x.strip() for x in p.splitlines() if x.strip()]
        cleaned["secondary_endpoints"] = [x.strip() for x in s.splitlines() if x.strip()]
        return cleaned

    def save(self, commit=True):
        obj = super().save(commit=False)
        obj.primary_endpoints = self.cleaned_data.get("primary_endpoints", [])
        obj.secondary_endpoints = self.cleaned_data.get("secondary_endpoints", [])
        if commit:
            obj.save()
        return obj
