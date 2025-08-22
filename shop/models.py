from django.db import models
from django.contrib.auth.models import User

# Create your models here.

class FlowerComponent(models.Model):
    CATEGORY_CHOICES = [
        ('main_flower', 'Fleur principale'),
        ('secondary_flower', 'Fleur secondaire'),
        ('filler', 'Fleur de remplissage'),
        ('greenery', 'Feuillage'),
        ('accessory', 'Accessoire'),
    ]

    name = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    image = models.ImageField(upload_to='components/', null=True, blank=True)

    def __str__(self):
        return self.name

class CustomBouquet(models.Model):
    name = models.CharField(max_length=200)
    customer_name = models.CharField(max_length=200)
    customer_email = models.EmailField()
    main_flower = models.ForeignKey(FlowerComponent, on_delete=models.CASCADE, related_name='main_flower_bouquets')
    secondary_flower = models.ForeignKey(FlowerComponent, on_delete=models.CASCADE, related_name='secondary_flower_bouquets', null=True, blank=True)
    filler_flower = models.ForeignKey(FlowerComponent, on_delete=models.CASCADE, related_name='filler_flower_bouquets', null=True, blank=True)
    greenery = models.ForeignKey(FlowerComponent, on_delete=models.CASCADE, related_name='greenery_bouquets', null=True, blank=True)
    accessory = models.ForeignKey(FlowerComponent, on_delete=models.CASCADE, related_name='accessory_bouquets', null=True, blank=True)
    special_instructions = models.TextField(blank=True)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Bouquet personnalisé - {self.name}"

class Flower(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='images/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('processing', 'En cours de traitement'),
        ('completed', 'Terminée'),
        ('cancelled', 'Annulée'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders', null=True, blank=True)
    customer_name = models.CharField(max_length=200)
    customer_email = models.EmailField()
    address = models.TextField(default='')
    phone_number = models.CharField(max_length=20, default='')
    special_instructions = models.TextField(blank=True)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Commande #{self.id} - {self.customer_name}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    flower = models.ForeignKey(Flower, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.quantity}x {self.flower.name}"
