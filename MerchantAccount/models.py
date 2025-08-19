from django.db import models
from authentication.models import User
from autoslug import AutoSlugField

class PropertyManagement(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='property_managements')
    card_image = models.ImageField(upload_to='property_images/')
    title = models.CharField(max_length=255)
    address = models.CharField(max_length=255)
    description = models.TextField()
    phone_number = models.CharField(max_length=20)
    email = models.EmailField()
    website = models.URLField()

    def __str__(self):
        return self.title


class PropertyListing(models.Model):
    HOUSE_VILLA = 'House/Villa'
    FLAT = 'Flat'
    PLOT_LAND = 'Plot/Land'
    OFFICE_SPACE = 'Office Space'
    SHOP_SHOWROOM = 'Shop/Showroom'
    COMMERCIAL_LAND = 'Commercial Land'
    WAREHOUSE_GODOWN = 'Warehouse/ Godown'
    INDUSTRIAL_BUILDING = 'Industrial Building'

    PROPERTY_CATEGORY_CHOICES = [
        (HOUSE_VILLA, 'House/Villa'),
        (FLAT, 'Flat'),
        (PLOT_LAND, 'Plot/Land'),
        (OFFICE_SPACE, 'Office Space'),
        (SHOP_SHOWROOM, 'Shop/Showroom'),
        (COMMERCIAL_LAND, 'Commercial Land'),
        (WAREHOUSE_GODOWN, 'Warehouse/ Godown'),
        (INDUSTRIAL_BUILDING, 'Industrial Building'),
    ]

    STATUS_CHOICES = (
        ('For Rent', 'For Rent'),
        ('For Sale', 'For Sale'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='property_listings')
    property_management = models.ForeignKey(PropertyManagement, on_delete=models.CASCADE, null=True, blank=True, related_name='properties')
    # Property Category
    property_category = models.CharField(max_length=100, choices=PROPERTY_CATEGORY_CHOICES, default=None, blank=True)    
    
    title = models.CharField(max_length=255, blank=True)
    slug = AutoSlugField(populate_from='title', unique=True)
    status = models.CharField(max_length=20, blank=True, choices=STATUS_CHOICES)
    price_per_month = models.DecimalField(max_digits=10, decimal_places=2, default=0, blank=True)
    property_id = models.CharField(max_length=20, blank=True)
    area_sq_ft = models.IntegerField(blank=True, default=0, verbose_name='sq ft')
    num_bedrooms = models.IntegerField(blank=True, default=0,)
    num_bathrooms = models.IntegerField(blank=True, default=0,)
    num_floors = models.IntegerField(blank=True, default=0,)
    num_garages = models.IntegerField(blank=True, default=0,)
    description = models.TextField(blank=True, default=0,)
    featured = models.BooleanField(default=None, blank=True)
    size = models.CharField(max_length=50, blank=True, verbose_name='Size')  
    new_building = models.CharField(max_length=20, blank=True)  
    require_renovation = models.CharField(max_length=20, blank=True) 
    video_url = models.URLField(max_length=200, blank=True)  # New field for Video URL

    location_address = models.CharField(max_length=255, blank=True)
    location_country = models.CharField(max_length=255, blank=True)
    location_state = models.CharField(max_length=100, blank=True)
    neighborhood_address = models.CharField(max_length=255, blank=True)
    location_city = models.CharField(max_length=100, blank=True)
    location_zip_code = models.CharField(max_length=20, blank=True)

    # Amenities
    in_room_tea_coffee = models.BooleanField(default=None, blank=True)
    writing_desk = models.BooleanField(default=None, blank=True)
    personal_safe = models.BooleanField(default=None, blank=True)
    minibar = models.BooleanField(default=None, blank=True)
    refrigerator = models.BooleanField(default=None, blank=True)
    electronic_key_card_access = models.BooleanField(default=None, blank=True)
    electricity = models.BooleanField(default=None, blank=True)
    water = models.BooleanField(default=None, blank=True)

    tarred_road = models.BooleanField(default=None, blank=True)  
    unpaved_road = models.BooleanField(default=None, blank=True)  

    # Additional Amenities
    center_cooling = models.BooleanField(default=None, blank=True)
    fire_alarm = models.BooleanField(default=None, blank=True)
    heating = models.BooleanField(default=None, blank=True)
    gym = models.BooleanField(default=None, blank=True)
    balcony = models.BooleanField(default=None, blank=True)
    modern_kitchen = models.BooleanField(default=None, blank=True)
    pool = models.BooleanField(default=None, blank=True)
    elevator = models.BooleanField(default=None, blank=True)
    dryer = models.BooleanField(default=None, blank=True)
    sauna = models.BooleanField(default=None, blank=True)
    dish_washer = models.BooleanField(default=None, blank=True)
    pet_friendly = models.BooleanField(default=None, blank=True)

    back_yard = models.BooleanField(default=None, blank=True)
    car_park = models.BooleanField(default=None, blank=True)
    media_room = models.BooleanField(default=None, blank=True)


    def __str__(self):
        return self.title if self.title else "Untitled Property Listing"





class PropertyListImages(models.Model):
    property_listing = models.ForeignKey(PropertyListing, on_delete=models.CASCADE)
    image = models.ImageField(upload_to='property_images/')

    def __str__(self):
        return f"Image for {self.property_listing.title}"
    




class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    property_listing = models.ForeignKey(PropertyListing, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'property_listing')