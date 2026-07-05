"""Organization views for tenant onboarding and switching."""
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404, HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import DetailView, ListView, UpdateView
from django.views.generic.edit import FormView

from apps.organizations.forms import OrganizationForm
from apps.organizations.models import Organization
from apps.organizations.selectors import organizations_for_user, user_can_access_organization
from apps.organizations.services import create_organization


class OrganizationListView(LoginRequiredMixin, ListView):
    """List organizations available to the current user."""

    template_name = "organizations/organization_list.html"
    context_object_name = "organizations"

    def get_queryset(self):
        return organizations_for_user(self.request.user).select_related("owner")


class OrganizationCreateView(LoginRequiredMixin, FormView):
    """Create a new organization and set it as the active tenant."""

    form_class = OrganizationForm
    template_name = "organizations/organization_form.html"
    success_url = reverse_lazy("organizations:list")

    def form_valid(self, form):
        organization = create_organization(owner=self.request.user, **form.cleaned_data)
        self.request.session["active_organization_id"] = organization.pk
        messages.success(self.request, f"{organization.name} is ready.")
        return HttpResponseRedirect(reverse("organizations:detail", kwargs={"slug": organization.slug}))


class OrganizationDetailView(LoginRequiredMixin, DetailView):
    """Show the selected tenant workspace overview."""

    template_name = "organizations/organization_detail.html"
    context_object_name = "organization"
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def get_queryset(self):
        return organizations_for_user(self.request.user).select_related("owner")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["memberships"] = self.object.memberships.select_related("user").order_by("role", "user__email")
        return context


class OrganizationUpdateView(LoginRequiredMixin, UpdateView):
    """Update organization settings for accessible tenants."""

    form_class = OrganizationForm
    template_name = "organizations/organization_form.html"
    context_object_name = "organization"
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def get_queryset(self):
        return organizations_for_user(self.request.user)

    def get_success_url(self):
        messages.success(self.request, "Organization settings updated.")
        return reverse("organizations:detail", kwargs={"slug": self.object.slug})


class OrganizationSwitchView(LoginRequiredMixin, View):
    """Persist the active organization in the user's session."""

    def post(self, request, slug: str):
        organization = get_object_or_404(Organization, slug=slug, is_active=True)
        if not user_can_access_organization(request.user, organization):
            raise Http404("Organization not found.")
        request.session["active_organization_id"] = organization.pk
        messages.success(request, f"Switched to {organization.name}.")
        return redirect("organizations:detail", slug=organization.slug)

class OrganizationMemberListView(LoginRequiredMixin, DetailView):
    """Manage organization members for owners and admins."""

    template_name = "organizations/member_list.html"
    context_object_name = "organization"
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def get_queryset(self):
        return organizations_for_user(self.request.user)

    def dispatch(self, request, *args, **kwargs):
        self.object = self.get_object()
        from apps.organizations.permissions import can_manage_members

        if not can_manage_members(request.user, self.object):
            raise Http404("Organization not found.")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        from apps.organizations.forms import OrganizationMemberForm, OrganizationMemberRoleForm

        context = super().get_context_data(**kwargs)
        context["member_form"] = OrganizationMemberForm()
        context["role_form"] = OrganizationMemberRoleForm()
        context["memberships"] = self.object.memberships.select_related("user").filter(is_active=True).order_by("role", "user__email")
        return context


class OrganizationMemberAddView(LoginRequiredMixin, FormView):
    """Add an existing user to an organization."""

    from apps.organizations.forms import OrganizationMemberForm

    form_class = OrganizationMemberForm

    def dispatch(self, request, *args, **kwargs):
        self.organization = get_object_or_404(Organization, slug=kwargs["slug"], is_active=True)
        from apps.organizations.permissions import can_manage_members

        if not can_manage_members(request.user, self.organization):
            raise Http404("Organization not found.")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        from django.contrib.auth import get_user_model
        from apps.organizations.services import add_existing_user_to_organization

        email = form.cleaned_data["email"]
        if not get_user_model().objects.filter(email__iexact=email).exists():
            form.add_error("email", "No active platform user exists with this email address.")
            return self.form_invalid(form)
        add_existing_user_to_organization(
            organization=self.organization,
            email=email,
            role=form.cleaned_data["role"],
            invited_by=self.request.user,
        )
        messages.success(self.request, f"{email} was added to {self.organization.name}.")
        return redirect("organizations:members", slug=self.organization.slug)

    def form_invalid(self, form):
        messages.error(self.request, "Please correct the member invitation form.")
        return redirect("organizations:members", slug=self.organization.slug)


class OrganizationMemberRoleUpdateView(LoginRequiredMixin, FormView):
    """Update an organization member role."""

    from apps.organizations.forms import OrganizationMemberRoleForm

    form_class = OrganizationMemberRoleForm

    def dispatch(self, request, *args, **kwargs):
        from apps.organizations.permissions import can_change_membership
        from apps.organizations.models import OrganizationMembership

        self.membership = get_object_or_404(
            OrganizationMembership.objects.select_related("organization", "user"),
            pk=kwargs["membership_id"],
            organization__slug=kwargs["slug"],
            is_active=True,
        )
        if not can_change_membership(request.user, self.membership):
            raise Http404("Membership not found.")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        from apps.organizations.services import update_member_role

        update_member_role(membership=self.membership, role=form.cleaned_data["role"])
        messages.success(self.request, "Member role updated.")
        return redirect("organizations:members", slug=self.membership.organization.slug)


class OrganizationMemberDeactivateView(LoginRequiredMixin, View):
    """Deactivate a member's access to an organization."""

    def post(self, request, slug: str, membership_id: int):
        from apps.organizations.models import OrganizationMembership
        from apps.organizations.permissions import can_change_membership
        from apps.organizations.services import deactivate_membership

        membership = get_object_or_404(
            OrganizationMembership.objects.select_related("organization", "user"),
            pk=membership_id,
            organization__slug=slug,
            is_active=True,
        )
        if not can_change_membership(request.user, membership):
            raise Http404("Membership not found.")
        deactivate_membership(membership=membership)
        messages.success(request, f"{membership.user.email} was removed from {membership.organization.name}.")
        return redirect("organizations:members", slug=membership.organization.slug)
