from django.contrib import admin
from .models import Flower, FlowerComponent, CustomBouquet

# Enregistrement du modèle Flower dans l'admin
@admin.register(Flower)
class FlowerAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'created_at')
    search_fields = ('name', 'description')
    list_filter = ('created_at',)

# Enregistrement du modèle FlowerComponent dans l'admin
@admin.register(FlowerComponent)
class FlowerComponentAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'category')
    search_fields = ('name', 'description')
    list_filter = ('category',)

# Enregistrement du modèle CustomBouquet dans l'admin
@admin.register(CustomBouquet)
class CustomBouquetAdmin(admin.ModelAdmin):
    list_display = ('name', 'customer_name', 'total_price', 'created_at')
    search_fields = ('name', 'customer_name', 'customer_email')
    list_filter = ('created_at',)
