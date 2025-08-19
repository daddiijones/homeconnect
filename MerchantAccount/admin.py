from django.contrib import admin
from .models import PropertyManagement, PropertyListing, PropertyListImages

@admin.register(PropertyManagement)
class PropertyManagementAdmin(admin.ModelAdmin):
    list_display = ('title', 'address', 'phone_number', 'email', 'website')
    search_fields = ('title', 'address', 'phone_number', 'email', 'website')


@admin.register(PropertyListing)
class PropertyListingAdmin(admin.ModelAdmin):
    list_display = ('title', 'location_address', 'status', 'price_per_month', 'property_id', 'user')
    search_fields = ('title', 'location_address', 'status', 'property_id', 'user__username') 


@admin.register(PropertyListImages)
class PropertyListImagesAdmin(admin.ModelAdmin):
    list_display = ['property_listing', 'image']