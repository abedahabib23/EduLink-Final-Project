from django import forms

from accounts.models import Profile
from .choices import Role
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    role = forms.ChoiceField(choices=Role.choices, required=True,widget=forms.RadioSelect)
    
    class Meta:
        model = User
        fields = ['username', 'email']

    def save(self):
            user = super().save()                                     
            Profile.objects.create(user=user, role=self.cleaned_data['role']) 
            return user         


    