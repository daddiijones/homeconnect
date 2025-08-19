from django.urls import path
from . import views


urlpatterns = [
    path('my-properties/', views.merchant_properties, name='merchant_properties'),
    path('user-profile/', views.user_profile, name='user_profile'),
    path('change-password/', views.change_password, name='change_password'),
    path('property-we-manage/', views.property_management_list, name='property_management_list'),
    path('add-property/', views.add_property_listing, name='add_property_listing'),
    path('properties/', views.property_listing_list, name='property-list'),
    path('property/<slug:slug>/', views.property_listing_detail, name='property_listing_detail'),
    path('favorites/', views.favorite_properties, name='favorite_properties'),
    path('add_to_favorites/<int:property_id>/', views.add_to_favorites, name='add_to_favorites'),
    path('remove_from_favorites/<int:property_id>/', views.remove_from_favorites, name='remove_from_favorites'),
    path('update_property/<int:property_id>/', views.update_property_listing, name='update_property_listing'),
    path('favorite-properties/', views.favorite_properties, name='favorite_properties'),
    path('all-property/gallery/', views.property_images, name='property_images'),
    path('property-images/', views.property_images, name='property_images'),
    path('update-property-image/<int:image_id>/', views.update_property_image, name='update_property_image'),
    path('delete-property-image/<int:image_id>/', views.delete_property_image, name='delete_property_image'),
    path('add-property-image/', views.add_property_image, name='add_property_image'),

    path('delete/<int:property_id>/', views.delete_property, name='delete_property'),
    path('confirm-delete/<int:property_id>/', views.confirm_delete_property, name='confirm_delete_property'),

    path('upload_identification/', views.upload_identification, name='upload_identification'),

]