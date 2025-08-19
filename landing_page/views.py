from django.shortcuts import render
from MerchantAccount.models import PropertyManagement, PropertyListing, PropertyListImages


def about(request):
    return render(request, 'about.html')

def contact(request):
    return render(request, 'contact.html')




def home(request):
    property_listings = PropertyListing.objects.all()[:6]  # Limit to the first 6 property listings

    # Get first image URL for each property listing
    property_listings_with_images = []
    for property_listing in property_listings:
        first_image_url = None
        property_images = PropertyListImages.objects.filter(property_listing=property_listing)
        if property_images.exists():
            first_image_url = property_images.first().image.url
        property_listings_with_images.append({
            'property_listing': property_listing,
            'first_image_url': first_image_url
        })

    # Get up to 4 properties for each city
    cities = ['Awka North', 'Eastern Obolo', 'Abaji', 'Gayuk']  # List of cities
    property_listings_by_city = []

    for city in cities:
        city_properties = PropertyListing.objects.filter(location_city=city)[:4]
        city_listings_with_images = []

        for property_listing in city_properties:
            first_image_url = None
            property_images = PropertyListImages.objects.filter(property_listing=property_listing)
            if property_images.exists():
                first_image_url = property_images.first().image.url
            city_listings_with_images.append({
                'property_listing': property_listing,
                'first_image_url': first_image_url
            })

        property_count = len(city_listings_with_images)  # Count properties for the city

        property_listings_by_city.append({
            'city': city,
            'property_listings_with_images': city_listings_with_images,
            'property_count': property_count
        })

    return render(request, 'home.html', {'property_listings_with_images': property_listings_with_images, 'property_listings_by_city': property_listings_by_city})