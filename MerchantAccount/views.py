# views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .forms import MerchantProfileForm 
from django.contrib import messages
from django.contrib.auth import password_validation
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.core.exceptions import ValidationError

from .models import PropertyManagement, PropertyListing, PropertyListImages, Favorite
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger

from .forms import PropertyListingForm, PropertyListImagesFormSet, PropertyImageForm, IdentificationForm
import random
from django.db.models import Count
from django.db.models import Q
from django.core.mail import send_mail
from django.http import JsonResponse
from django.http import HttpResponseForbidden
from django.forms import inlineformset_factory
from django.http import HttpResponse
from django.conf import settings


@login_required
def merchant_properties(request):
    property_listings = PropertyListing.objects.filter(user=request.user)[:6]  # Limit to the first 6 property listings

    # Pagination
    paginator = Paginator(property_listings, 10)  # Show 10 properties per page
    page_number = request.GET.get('page')
    try:
        property_listings = paginator.page(page_number)
    except PageNotAnInteger:
        property_listings = paginator.page(1)
    except EmptyPage:
        property_listings = paginator.page(paginator.num_pages)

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

    return render(request, 'my_properties.html', {'property_listings_with_images': property_listings_with_images})



@login_required
def user_profile(request):
    if request.method == 'POST':
        form = MerchantProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been successfully updated.')  # Add success message
            return redirect('user_profile')  # Redirect to the profile page after saving
    else:
        form = MerchantProfileForm(instance=request.user)
    return render(request, 'user_profile.html', {'form': form})




def upload_identification(request):
    if request.method == 'POST':
        identification_form = IdentificationForm(request.POST, request.FILES)
        if identification_form.is_valid():
            identification = identification_form.save(commit=False)
            identification.user = request.user
            identification.save()

            # Send email to admin
            subject = 'Verification Request'
            message = f'A verification request has been submitted by {request.user.email}. Please review.'
            sender = request.user.email
            recipient_list = [settings.EMAIL_HOST_USER]  # Replace with your admin's email address
            send_mail(subject, message, sender, recipient_list, fail_silently=True)

            messages.success(request, 'Your identification has been uploaded successfully. An email has been sent to the admin for verification.')
            return redirect('user_profile')  # Redirect to user's profile page
    else:
        identification_form = IdentificationForm()
    
    return render(request, 'upload_identification.html', {'form': identification_form})




def change_password(request):
    if request.method == 'POST':
        new_password1 = request.POST.get('new_password1')
        new_password2 = request.POST.get('new_password2')

        if new_password1 != new_password2:
            messages.error(request, "The two passwords didn't match.")
            return redirect('change_password')

        try:
            password_validation.validate_password(new_password2, request.user)
        except ValidationError as error:
            messages.error(request, error)
            return redirect('change_password')

        # If both passwords match and pass validation, update the user's password
        request.user.set_password(new_password1)
        request.user.save()

        # Update the session auth hash to prevent the user from being logged out
        update_session_auth_hash(request, request.user)

        messages.success(request, 'Your password was successfully updated!')
        return redirect('user_profile')  # Redirect to my-properties page after successful password change

    # If the request method is not POST, render the change password form
    return render(request, 'user_profile.html')




def property_management_list(request):
    property_managements = PropertyManagement.objects.all()
    for management in property_managements:
        management.property_listing_count = management.properties.count()  # Add property_listing_count attribute

    paginator = Paginator(property_managements, 4)  # 10 items per page
    page = request.GET.get('page')
    try:
        property_managements = paginator.page(page)
    except PageNotAnInteger:
        # If page is not an integer, deliver first page.
        property_managements = paginator.page(1)
    except EmptyPage:
        # If page is out of range (e.g. 9999), deliver last page of results.
        property_managements = paginator.page(paginator.num_pages)
    
    return render(request, 'property_management_list.html', {'property_managements': property_managements})




@login_required
def add_property_listing(request):
    if not hasattr(request.user, 'identification') or not request.user.identification.is_verified:
        return redirect('upload_identification')  # Redirect to upload identification page if not verified

    property_id = generate_unique_property_id()
    
    if request.method == 'POST':
        listing_form = PropertyListingForm(request.POST)
        formset = PropertyListImagesFormSet(request.POST, request.FILES)
        if listing_form.is_valid() and formset.is_valid():
            listing = listing_form.save(commit=False)
            listing.user = request.user
            listing.property_id = property_id  # Assign the generated property_id
            listing.save()
            formset.instance = listing
            formset.save()
            return redirect('merchant_properties')
        else:
            print("Listing Form Errors:", listing_form.errors)
            print("Formset Errors:", formset.errors)
    else:
        listing_form = PropertyListingForm()
        formset = PropertyListImagesFormSet()
    return render(request, 'add_property_listing.html', {'listing_form': listing_form, 'property_id': property_id, 'formset': formset})



# @login_required
# def add_property_listing(request):
#     property_id = generate_unique_property_id()
    
#     if request.method == 'POST':
#         listing_form = PropertyListingForm(request.POST)
#         formset = PropertyListImagesFormSet(request.POST, request.FILES)
#         if listing_form.is_valid() and formset.is_valid():
#             listing = listing_form.save(commit=False)
#             listing.user = request.user
#             listing.property_id = property_id  # Assign the generated property_id
#             listing.save()
#             formset.instance = listing
#             formset.save()
#             return redirect('merchant_properties')
#         else:
#             print("Listing Form Errors:", listing_form.errors)
#             print("Formset Errors:", formset.errors)
#     else:
#         listing_form = PropertyListingForm()
#         formset = PropertyListImagesFormSet()
#     return render(request, 'add_property_listing.html', {'listing_form': listing_form, 'property_id': property_id, 'formset': formset})

def generate_unique_property_id():
    while True:
        property_id = ''.join(random.choices('0123456789', k=10))
        if not PropertyListing.objects.filter(property_id=property_id).exists():
            break
    return property_id



@login_required
def add_property_image(request):
    # Retrieve property listings associated with the logged-in user
    user_property_listings = PropertyListing.objects.filter(user=request.user)
    
    if request.method == 'POST':
        form = PropertyImageForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            property_image = form.save()
            return redirect('property_images')  # Redirect to property images page after successful addition
    else:
        form = PropertyImageForm(user=request.user)
    
    return render(request, 'add_property_image.html', {'form': form, 'property_listings': user_property_listings})


@login_required
def property_images(request):
    all_property_images_page = True 
    # Get all property listings belonging to the current user
    user_property_listings = PropertyListing.objects.filter(user=request.user)

    # Create a list to store all property images
    all_property_images = []

    # Loop through each property listing and retrieve its associated images
    for property_listing in user_property_listings:
        property_images = PropertyListImages.objects.filter(property_listing=property_listing)
        all_property_images.extend(property_images)

    # Paginate the list of property images
    paginator = Paginator(all_property_images, 10)  # Show 10 images per page
    page_number = request.GET.get('page')
    try:
        property_images = paginator.page(page_number)
    except PageNotAnInteger:
        # If page is not an integer, deliver first page.
        property_images = paginator.page(1)
    except EmptyPage:
        # If page is out of range (e.g. 9999), deliver last page of results.
        property_images = paginator.page(paginator.num_pages)

    context = {
        'property_images': property_images,
        'all_property_images_page':all_property_images_page,
    }
    return render(request, 'all_property_images.html', context)


@login_required
def update_property_image(request, image_id):
    # Get the property image object
    property_image = get_object_or_404(PropertyListImages, id=image_id)

    if request.method == 'POST':
        # Assuming your form sends image data through a file input field named 'image'
        new_image = request.FILES.get('image')
        if new_image:
            property_image.image = new_image
            property_image.save()
            return redirect('property_images')  # Redirect to property images page after update

    # Render your HTML template with the form
    context = {
        'property_image': property_image,
    }
    return render(request, 'update_property_image.html', context)



@login_required
def delete_property_image(request, image_id):
    # Get the property image object
    property_image = get_object_or_404(PropertyListImages, id=image_id)

    if request.method == 'POST':
        # Assuming your HTML form sends a POST request to confirm deletion
        property_image.delete()
        return redirect('property_images')  # Redirect to property images page after deletion

    # If the request method is not POST, render a confirmation page
    context = {
        'property_image': property_image,
    }
    return render(request, 'confirm_delete_property_image.html', context)


@login_required
def update_property_listing(request, property_id):
    # Fetch the existing property listing object
    property_listing = get_object_or_404(PropertyListing, id=property_id, user=request.user)

    # Check if the property belongs to the current user
    if property_listing.user != request.user:
        # If the property does not belong to the current user, deny access
        messages.error(request, "You don't have permission to access this property.")
        return HttpResponseForbidden("You don't have permission to access this property.")

    if request.method == 'POST':
        listing_form = PropertyListingForm(request.POST, instance=property_listing)
        if listing_form.is_valid():
            listing_form.save()
            messages.success(request, 'Property listing updated successfully!')
            return redirect('merchant_properties')  # Redirect to property management list page
        else:
            messages.error(request, 'Error updating property listing. Please correct the errors below.')
    else:
        listing_form = PropertyListingForm(instance=property_listing)
    
    return render(request, 'add_property_listing.html', {'listing_form': listing_form, 'property_listing': property_listing})


def property_listing_list(request):
    # Get filter values from the request
    location_state = request.GET.get('location_state')
    status = request.GET.get('status')
    property_category = request.GET.get('property_category')
    sort = request.GET.get('sort')
    num_bedrooms = request.GET.get('num_bedrooms')
    num_bathrooms = request.GET.get('num_bathrooms')
    new_building = request.GET.get('new_building')
    require_renovation = request.GET.get('require_renovation')
    # Default queryset
    property_listings = PropertyListing.objects.all()

    # Apply sorting based on the selected option
    if sort == 'price_low_to_high':
        property_listings = property_listings.order_by('price_per_month')
    elif sort == 'price_high_to_low':
        property_listings = property_listings.order_by('-price_per_month')

    # Filter by location state
    if location_state:
        property_listings = property_listings.filter(location_state__icontains=location_state)

    # Filter by status
    if status:
        property_listings = property_listings.filter(status=status)

    # Filter by property category
    if property_category:
        property_listings = property_listings.filter(property_category=property_category)

    # Filter by number of bedrooms
    if num_bedrooms:
        property_listings = property_listings.filter(num_bedrooms=num_bedrooms)

    # Filter by number of bathrooms
    if num_bathrooms:
        property_listings = property_listings.filter(num_bathrooms=num_bathrooms)

    # Filter by new building status
    if new_building:
        property_listings = property_listings.filter(new_building=new_building)

    # Filter by renovation requirement
    if require_renovation:
        property_listings = property_listings.filter(require_renovation=require_renovation)

    # Pagination
    paginator = Paginator(property_listings, 10)  # Show 10 properties per page
    page_number = request.GET.get('page')
    try:
        property_listings = paginator.page(page_number)
    except PageNotAnInteger:
        property_listings = paginator.page(1)
    except EmptyPage:
        property_listings = paginator.page(paginator.num_pages)

    # Get city, status, and category counts for filtering
    city_counts = PropertyListing.objects.values('location_city').annotate(property_count=Count('location_city')).order_by('location_city')
    status_counts = PropertyListing.objects.values('status').annotate(property_count=Count('status')).order_by('status')
    category_counts = PropertyListing.objects.values('property_category').annotate(property_count=Count('property_category')).order_by('property_category')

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

    return render(request, 'property_listing_list.html', {
        'property_listings_with_images': property_listings_with_images,
        'city_counts': city_counts,
        'status_counts': status_counts,
        'category_counts': category_counts,
        'paginator': paginator,
        'page_number': page_number,
        'location_state': location_state,  # Pass filter values to the template
        'status': status,
        'property_category': property_category,
        'num_bedrooms': num_bedrooms,
        'num_bathrooms': num_bathrooms,
        'new_building': new_building,
        'require_renovation': require_renovation,
    })


@login_required
def delete_property(request, property_id):
    # Get the PropertyListing object to delete
    property_listing = get_object_or_404(PropertyListing, id=property_id)
    
    # Check if the property belongs to the logged-in user
    if property_listing.user != request.user:
        # Return a response indicating access denied
        return HttpResponse("You do not have permission to delete this property.")
    
    # Perform the deletion
    property_listing.delete()
    
    # Redirect to the property listing page or any other appropriate URL
    return redirect('merchant_properties')




@login_required
def confirm_delete_property(request, property_id):
    # Get the PropertyListing object to delete
    property_listing = get_object_or_404(PropertyListing, id=property_id)
    
    # Check if the property belongs to the logged-in user
    if property_listing.user != request.user:
        # Return a response indicating access denied
        return HttpResponse("You do not have permission to delete this property.", status=403)
    
    if request.method == 'POST':
        # If the form is submitted (i.e., user confirmed deletion)
        property_listing.delete()
        return redirect('property_listing_list')  # Redirect to property listing page after deletion
    
    # Render the confirmation page
    return render(request, 'confirm_delete_property.html', {'property_listing': property_listing})



def property_listing_detail(request, slug):
    property_listing = get_object_or_404(PropertyListing, slug=slug)
    property_images = PropertyListImages.objects.filter(property_listing=property_listing)
    property_in_favorites = False  # Default value

    if request.user.is_authenticated:
        # Check if the property is in the user's favorites
        property_in_favorites = Favorite.objects.filter(user=request.user, property_listing=property_listing).exists()

        if request.method == 'POST':
            name = request.POST.get('name')
            email = request.POST.get('email')
            phone = request.POST.get('phone')
            message = request.POST.get('message')
            
            # Assuming you have a property_owner_email field in your PropertyListing model
            property_owner_email = property_listing.user.email  # Assuming user is the property owner
            
            # Include property title and ID in the email body
            property_title = property_listing.title
            property_id = property_listing.property_id
            
            email_body = f"""
                Name: {name}
                Email: {email}
                Phone: {phone}
                Message: {message}
                
                Property Title: {property_title}
                Property ID: {property_id}
            """
            
            # Send email
            send_mail(
                'Property Showing Request',
                email_body,
                'support@xigna.io',  # Change this to your email address or use a dedicated email for sending property showing requests
                [property_owner_email],
                fail_silently=False,
            )
            
            messages.success(request, 'Your message has been sent')
            return redirect(request.path)

    
    # Get similar properties based on property category or location
    similar_properties = PropertyListing.objects.filter(
        Q(property_category=property_listing.property_category) | 
        Q(location_state=property_listing.location_state)
    ).exclude(id=property_listing.id)[:3]  # Limiting to 3 similar properties
    
    return render(request, 'property_listing_detail.html', {
        'property_listing': property_listing,
        'property_images': property_images,
        'similar_properties': similar_properties,
        'property_in_favorites': property_in_favorites
    })



@login_required
def add_to_favorites(request, property_id):
    if request.method == 'POST':
        # Check if the property is already in favorites
        if Favorite.objects.filter(user=request.user, property_listing_id=property_id).exists():
            return JsonResponse({'error': 'Property is already in favorites'}, status=400)
        
        # Add the property to favorites
        favorite = Favorite(user=request.user, property_listing_id=property_id)
        favorite.save()
        return JsonResponse({'success': 'Property added to favorites'}, status=200)
    else:
        return JsonResponse({'error': 'Invalid request method'}, status=405)

@login_required
def remove_from_favorites(request, property_id):
    if request.method == 'POST':
        # Check if the property is in favorites
        favorite = Favorite.objects.filter(user=request.user, property_listing_id=property_id).first()
        if not favorite:
            return JsonResponse({'error': 'Property is not in favorites'}, status=400)
        
        # Remove the property from favorites
        favorite.delete()
        return JsonResponse({'success': 'Property removed from favorites'}, status=200)
    else:
        return JsonResponse({'error': 'Invalid request method'}, status=405)




@login_required
def favorite_properties(request):
    favorite_properties = Favorite.objects.filter(user=request.user)
    favorite_properties_with_images = []

    for favorite in favorite_properties:
        property_listing = favorite.property_listing
        first_image_url = None
        property_images = PropertyListImages.objects.filter(property_listing=property_listing)
        if property_images.exists():
            first_image_url = property_images.first().image.url
        favorite_properties_with_images.append({
            'favorite': favorite,
            'property_listing': property_listing,
            'first_image_url': first_image_url
        })

    # Pagination
    paginator = Paginator(favorite_properties_with_images, 10)  # Show 10 properties per page
    page_number = request.GET.get('page')
    try:
        favorite_properties_with_images = paginator.page(page_number)
    except PageNotAnInteger:
        favorite_properties_with_images = paginator.page(1)
    except EmptyPage:
        favorite_properties_with_images = paginator.page(paginator.num_pages)

    return render(request, 'favorite_properties.html', {'favorite_properties_with_images': favorite_properties_with_images})





