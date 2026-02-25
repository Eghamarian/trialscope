from django.shortcuts import get_object_or_404, redirect, render
from django.views import View
from django.db import transaction

from .models import Trial, TrialVersion, ScopeCheck
from .forms import TrialForm
from .scope import compute_scope_alerts, status_from_alerts


def snapshot_trial(trial: Trial) -> dict:
    return {
        "name": trial.name,
        "protocol_number": trial.protocol_number,
        "phase": trial.phase,
        "status": trial.status,
        "therapeutic_area": trial.therapeutic_area,
        "sponsor": trial.sponsor,
        "principal_investigator": trial.principal_investigator,
        "start_date": str(trial.start_date) if trial.start_date else None,
        "original_end_date": str(trial.original_end_date) if trial.original_end_date else None,
        "current_end_date": str(trial.current_end_date) if trial.current_end_date else None,
        "original_budget": str(trial.original_budget) if trial.original_budget is not None else None,
        "current_budget": str(trial.current_budget) if trial.current_budget is not None else None,
        "original_enrollment_target": trial.original_enrollment_target,
        "current_enrollment": trial.current_enrollment,
        "original_sites_count": trial.original_sites_count,
        "current_sites_count": trial.current_sites_count,
        "primary_endpoints": trial.primary_endpoints or [],
        "secondary_endpoints": trial.secondary_endpoints or [],
        "notes": trial.notes,
    }


class DashboardView(View):
    def get(self, request):
        q = (request.GET.get("q") or "").strip()
        phase = (request.GET.get("phase") or "").strip()
        status = (request.GET.get("status") or "").strip()

        trials = Trial.objects.all().order_by("-updated_at")
        if q:
            trials = trials.filter(name__icontains=q)
        if phase:
            trials = trials.filter(phase=phase)
        if status:
            trials = trials.filter(status=status)

        # attach latest scope check (if any)
        trial_rows = []
        for t in trials:
            latest = t.scope_checks.order_by("-checked_at").first()
            trial_rows.append((t, latest))

        return render(request, "dashboard.html", {"trial_rows": trial_rows, "q": q, "phase": phase, "status": status})


class TrialCreateView(View):
    def get(self, request):
        form = TrialForm()
        return render(request, "trial_form.html", {"form": form, "mode": "create"})

    @transaction.atomic
    def post(self, request):
        form = TrialForm(request.POST)
        if not form.is_valid():
            return render(request, "trial_form.html", {"form": form, "mode": "create"})

        editor = (request.POST.get("editor") or "").strip()
        note = (request.POST.get("note") or "").strip()

        trial = form.save()

        TrialVersion.objects.create(
            trial=trial,
            editor=editor,
            note=note,
            snapshot=snapshot_trial(trial),
        )
        return redirect("trial_detail", trial_id=trial.id)


class TrialDetailView(View):
    def get(self, request, trial_id):
        trial = get_object_or_404(Trial, id=trial_id)
        latest_check = trial.scope_checks.order_by("-checked_at").first()
        return render(request, "trial_detail.html", {"trial": trial, "latest_check": latest_check})


class TrialUpdateView(View):
    def get(self, request, trial_id):
        trial = get_object_or_404(Trial, id=trial_id)
        form = TrialForm(instance=trial)
        return render(request, "trial_form.html", {"form": form, "mode": "edit", "trial": trial})

    @transaction.atomic
    def post(self, request, trial_id):
        trial = get_object_or_404(Trial, id=trial_id)
        form = TrialForm(request.POST, instance=trial)
        if not form.is_valid():
            return render(request, "trial_form.html", {"form": form, "mode": "edit", "trial": trial})

        editor = (request.POST.get("editor") or "").strip()
        note = (request.POST.get("note") or "").strip()

        trial = form.save()

        TrialVersion.objects.create(
            trial=trial,
            editor=editor,
            note=note,
            snapshot=snapshot_trial(trial),
        )
        return redirect("trial_detail", trial_id=trial.id)


class VersionHistoryView(View):
    def get(self, request, trial_id):
        trial = get_object_or_404(Trial, id=trial_id)
        versions = trial.versions.order_by("-saved_at")
        return render(request, "versions.html", {"trial": trial, "versions": versions})


class ScopeDashboardView(View):
    def get(self, request):
        trials = Trial.objects.all().order_by("-updated_at")
        rows = []
        for t in trials:
            latest = t.scope_checks.order_by("-checked_at").first()
            rows.append((t, latest))
        return render(request, "scope_dashboard.html", {"rows": rows})

    def post(self, request):
        # Run checks for all trials
        trials = Trial.objects.all()
        for t in trials:
            alerts = compute_scope_alerts(t)
            status = status_from_alerts(alerts)
            ScopeCheck.objects.create(trial=t, status=status, alerts=[list(x) for x in alerts])
        return redirect("scope_dashboard")
