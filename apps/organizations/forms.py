"""Forms for organization onboarding and settings."""
from django import forms

from apps.organizations.models import Organization, OrganizationMembership


class OrganizationForm(forms.ModelForm):
    """Create or update a tenant organization."""

    class Meta:
        model = Organization
        fields = ["name", "industry", "website", "default_timezone"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class OrganizationMemberForm(forms.Form):
    """Add an existing user to an organization by email."""

    email = forms.EmailField()
    role = forms.ChoiceField(choices=OrganizationMembership.Role.choices)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")

    def clean_email(self) -> str:
        return self.cleaned_data["email"].lower()


class OrganizationMemberRoleForm(forms.Form):
    """Update a member role inside an organization."""

    role = forms.ChoiceField(choices=OrganizationMembership.Role.choices)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["role"].widget.attrs.setdefault("class", "form-select")
