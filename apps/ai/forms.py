"""Forms for AI provider setup and task execution."""
from django import forms

from apps.ai.crypto import encrypt_api_key
from apps.ai.models import AIProvider


class AIProviderForm(forms.ModelForm):
    """Configure an AI provider credential for an organization."""

    api_key = forms.CharField(widget=forms.PasswordInput(render_value=False))

    class Meta:
        model = AIProvider
        fields = ["provider", "display_name", "default_model", "api_key", "is_active"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")

    def save(self, commit: bool = True) -> AIProvider:
        provider = super().save(commit=False)
        provider.encrypted_api_key = encrypt_api_key(self.cleaned_data["api_key"])
        if commit:
            provider.save()
        return provider


class AITaskRunForm(forms.Form):
    """Run a prompt against an AI employee."""

    title = forms.CharField(max_length=255)
    prompt = forms.CharField(widget=forms.Textarea(attrs={"rows": 6}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
