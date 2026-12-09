
from django import forms
from allauth.account.forms import SignupForm
from allauth.socialaccount.forms import SignupForm as SocialSignupForm


class CustomSignupForm(SignupForm):
    first_name = forms.CharField(
        max_length=150,
        required=True,
        label="First Name",
    )
    last_name = forms.CharField(
        max_length=150,
        required=True,
        label="Last Name",
    )
    phone_number = forms.CharField(
        max_length=15,
        required=False,
        label="Phone Number",
    )

    def save(self, request):
        user = super().save(request)
        user.first_name = self.cleaned_data["first_name"].strip()
        user.last_name = self.cleaned_data["last_name"].strip()
        user.phone_number = self.cleaned_data["phone_number"].strip()
        user.save()
        return user


class CustomSocialSignupForm(SocialSignupForm):
    phone_number = forms.CharField(
        max_length=15,
        required=True,
        label="Phone Number",
    )

    def save(self, request):
        user = super().save(request)
        user.phone_number = self.cleaned_data["phone_number"].strip()
        user.save()
        return user
