from django.contrib import admin
from .models import Feature,MembershipType,Card, AdditionalFeature, ReviewRating

# Register your models here.
admin.site.register(Feature)

@admin.register(Card)
class CardAdmin(admin.ModelAdmin):
    list_display = ('title', 'membership_type', 'total_price', 'price_per_month')

admin.site.register(MembershipType)

admin.site.register(AdditionalFeature)

admin.site.register(ReviewRating)