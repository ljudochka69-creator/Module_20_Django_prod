from random import random

from django.contrib.auth.decorators import login_required, permission_required, user_passes_test
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.views import LogoutView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.http import HttpRequest, HttpResponse
from django.contrib.auth import authenticate, login
from django.urls import reverse_lazy, reverse
from django.views import View
from django.http.response import JsonResponse, HttpResponseRedirect
from django.views.generic import CreateView, ListView, DetailView, UpdateView
from django.utils.translation import gettext as _, ngettext
from django.views.decorators.cache import cache_page

from .models import Profile
from .forms import ProfileUpdateForm, UserUpdateForm


class HelloView(View):
    welcome_message = _("welcome hello world")
    
    def get(self, request: HttpRequest) -> HttpResponse:
        items_str = request.GET.get("items") or 0 
        items = int(items_str)
        products_line = ngettext(
            "one product",
            "{count} products",
            items,                       
        )
        products_line = products_line.format(count=items)
        return HttpResponse(
            f"<h1>{self.welcome_message}</h1>"
            f"\n<h2>{products_line}</h2>"
            )
 

class AboutMeView(LoginRequiredMixin, UpdateView):
    model = Profile
    form_class = ProfileUpdateForm
    template_name = "myauth/about_me.html"
    
    def get_object(self, queryset=None):
        profile, _ = Profile.objects.get_or_create(user=self.request.user)
        return profile

    def get_success_url(self):
        return reverse("myauth:about-me")


class UsersListView(ListView):
    template_name = "myauth/users-list.html"
    context_object_name = "users"
    queryset = (
        Profile.objects.select_related("user")
        .all()
        .order_by("user__username")
    )


class UserDetailView(DetailView):
    template_name = "myauth/user-details.html"
    model = Profile
    context_object_name = "profile"


class ProfileUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Profile
    form_class = ProfileUpdateForm
    template_name = "myauth/profile_update_form.html"

    def test_func(self):
        profile = self.get_object()
        return can_edit_profile(self.request.user, profile.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if "user_form" not in context:
            context["user_form"] = UserUpdateForm(instance=self.object.user)
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        profile_form = ProfileUpdateForm(
            request.POST,
            request.FILES,
            instance=self.object,
        )
        user_form = UserUpdateForm(
            request.POST,
            instance=self.object.user,
        )
        if profile_form.is_valid() and user_form.is_valid():
            profile_form.save()
            user_form.save()
            return HttpResponseRedirect(self.get_success_url())
        return self.render_to_response(
            self.get_context_data(
                form=profile_form,
                user_form=user_form,
            )
        )

    def get_success_url(self):
        return reverse("myauth:user-details", kwargs={"pk": self.object.pk})


class RegisterView(CreateView):
    form_class = UserCreationForm
    template_name = "myauth/register.html"
    success_url = reverse_lazy("myauth:about-me")

    def form_valid(self, form):
        response = super().form_valid(form)
        Profile.objects.get_or_create(user=self.object)
        username = form.cleaned_data.get("username")
        password = form.cleaned_data.get("password1")
        user = authenticate(
            self.request,
            username=username,
            password=password,
        )
        login(request=self.request, user=user)
        return response


class MyLogoutView(LogoutView):
    next_page = reverse_lazy("myauth:login")


@user_passes_test(lambda u: u.is_superuser)
def set_cookie_view(request: HttpRequest) -> HttpResponse:
    response = HttpResponse("Cookie set")
    response.set_cookie("fizz", "buzz", max_age=3600)
    return response


@cache_page(60 * 2)
def get_cookie_view(request: HttpRequest) -> HttpResponse:
    value = request.COOKIES.get("fizz", "default value")
    return HttpResponse(f"Cookie value: {value!r} + {random()}")


@permission_required("myauth.view_profile", raise_exception=True)
def set_session_view(request: HttpRequest) -> HttpResponse:
    request.session["foobar"] = "spameggs"
    return HttpResponse("Session set!")


@login_required
def get_session_view(request: HttpRequest) -> HttpResponse:
    value = request.session.get("foobar", "default")
    return HttpResponse(f"Session value: {value!r}")


class FooBarView(View):
    def get(self, request: HttpRequest) -> JsonResponse:
        return JsonResponse({"foo": "bar", "spam": "eggs"})
    
    
def can_edit_profile(request_user, profile_user) -> bool:
    return request_user.is_staff or request_user == profile_user    
