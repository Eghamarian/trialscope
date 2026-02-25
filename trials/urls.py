from django.urls import path
from .views import (
    DashboardView, TrialCreateView, TrialDetailView, TrialUpdateView,
    VersionHistoryView, ScopeDashboardView
)

urlpatterns = [
    path("", DashboardView.as_view(), name="dashboard"),
    path("trials/new/", TrialCreateView.as_view(), name="trial_create"),
    path("trials/<int:trial_id>/", TrialDetailView.as_view(), name="trial_detail"),
    path("trials/<int:trial_id>/edit/", TrialUpdateView.as_view(), name="trial_edit"),
    path("trials/<int:trial_id>/versions/", VersionHistoryView.as_view(), name="trial_versions"),
    path("scope/", ScopeDashboardView.as_view(), name="scope_dashboard"),
]
