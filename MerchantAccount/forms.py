from django import forms
from authentication.models import User, Identification
from .models import PropertyListImages, PropertyListing
from django.forms import inlineformset_factory

class MerchantProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'about_me', 'phone', 'location']  


class PropertyListImagesForm(forms.ModelForm):
    class Meta:
        model = PropertyListImages
        fields = ['image']

PropertyListImagesFormSet = inlineformset_factory(
    parent_model=PropertyListing,  # Parent model is PropertyListing
    model=PropertyListImages,
    form=PropertyListImagesForm,
    extra=1,  # Allow one extra form by default
    max_num=10,  # Limit to maximum 10 forms
    can_delete=True  # Allow deletion of forms
)

class IdentificationForm(forms.ModelForm):
    class Meta:
        model = Identification
        fields = ['id_type', 'id_file']


class PropertyImageForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super(PropertyImageForm, self).__init__(*args, **kwargs)
        if user:
            self.fields['property_listing'].queryset = PropertyListing.objects.filter(user=user)

    class Meta:
        model = PropertyListImages
        fields = ['image', 'property_listing']


class PropertyListingForm(forms.ModelForm):
    class Meta:
        model = PropertyListing
        exclude = ['user']
        widgets = {
            'property_category': forms.Select(attrs={'class': 'form-control custom-select'}),
            'status': forms.Select(attrs={'class': 'form-control custom-select'}),
            'featured': forms.Select(choices=((None, '--------'), (True, 'Yes'), (False, 'No')), attrs={'class': 'form-control custom-select'}),

        }

