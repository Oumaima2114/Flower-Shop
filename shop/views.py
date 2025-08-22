from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, CreateView, DetailView, TemplateView
from django.urls import reverse_lazy
from .models import Flower, Order, FlowerComponent, CustomBouquet
from django.contrib import messages
from django.http import JsonResponse
from django.db import models
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login, logout
from django.db.models import Sum
from django.contrib.auth.models import User
from .forms import OrderForm
from django.contrib.auth import authenticate

# Create your views here.

class FlowerListView(ListView):
    model = Flower
    template_name = 'shop/flower_list.html'
    context_object_name = 'flowers'

    def get_queryset(self):
        # Vérifier si des fleurs existent déjà
        if not Flower.objects.exists():
            messages.info(self.request, "Création des bouquets...")
            # Créer les nouvelles fleurs avec des images locales
            flowers_data = [
                {'name': 'Bouquet Bréhat', 'price': 459.00, 'description': 'Un magnifique bouquet inspiré par l\'île de Bréhat, composé de roses rouges et blanches, symbolisant la beauté sauvage de la Bretagne.', 'image': 'images/Bouquet Bréhat.jpg'},
                {'name': 'Bouquet Calgary', 'price': 359.00, 'description': 'Un bouquet dynamique aux couleurs vives, évoquant l\'énergie de Calgary, mêlant tulipes et marguerites dans une composition joyeuse.', 'image': 'images/Bouquet Calgary.jpg'},
                {'name': 'Bouquet Etretat', 'price': 599.00, 'description': 'Un arrangement élégant inspiré des falaises d\'Étretat, associant des lys blancs et des roses pâles pour une composition raffinée.', 'image': 'images/Bouquet Etretat.jpg'},
                {'name': 'Bouquet Guérande', 'price': 899.00, 'description': 'Un bouquet luxueux évoquant les marais salants de Guérande, mêlant orchidées exotiques et roses dans des tons dorés et blancs.', 'image': 'images/Bouquet Guérande.jpg'},
                {'name': 'Bouquet Interlaken', 'price': 459.00, 'description': 'Un bouquet frais et coloré inspiré des paysages suisses d\'Interlaken, composé de fleurs alpines et de roses dans des tons vifs.', 'image': 'images/Bouquet Interlaken.jpg'},
                {'name': 'Bouquet Lago di Como', 'price': 799.00, 'description': 'Un arrangement romantique évoquant le lac de Côme, associant des roses rouges et des œillets dans une composition élégante.', 'image': 'images/Bouquet Lago di Como.jpg'},
                {'name': 'Bouquet Santorin', 'price': 999.00, 'description': 'Un bouquet somptueux aux couleurs de Santorin, mêlant pivoines blanches et roses dans des tons bleus et blancs, évoquant la mer Égée.', 'image': 'images/Bouquet Santorin.jpg'},
                {'name': 'Bouquet Grimaud', 'price': 699.00, 'description': 'Un bouquet délicat inspiré par le village provençal de Grimaud, associant iris et lavande dans une composition parfumée.', 'image': 'images/Bouquet Grimaud.jpg'},
                {'name': 'Bouquet Casablanca', 'price': 549.00, 'description': 'Un bouquet exotique aux couleurs du Maroc, mêlant roses et fleurs tropicales dans une composition chaleureuse et envoûtante.', 'image': 'images/Bouquet Casablanca.jpg'},
            ]
            for flower_data in flowers_data:
                Flower.objects.create(**flower_data)
            messages.success(self.request, f"{len(flowers_data)} bouquets ont été créés avec succès!")

        # Maintenant que nous sommes sûrs d'avoir des fleurs, faisons la recherche
        queryset = Flower.objects.all()
        search_query = self.request.GET.get('search', '')
        
        if search_query:
            messages.info(self.request, f"Recherche de : {search_query}")
            queryset = queryset.filter(
                models.Q(name__icontains=search_query) |
                models.Q(description__icontains=search_query)
            )
            messages.info(self.request, f"Nombre de résultats trouvés : {queryset.count()}")
        
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        cart = self.request.session.get('cart', {})
        total_items = sum(cart.values())
        context['cart_items_count'] = total_items
        context['search_query'] = self.request.GET.get('search', '')
        return context

class FlowerDetailView(DetailView):
    model = Flower
    template_name = 'shop/flower_detail.html'
    context_object_name = 'flower'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        cart = self.request.session.get('cart', {})
        total_items = sum(cart.values())
        context['cart_items_count'] = total_items
        return context

class OrderCreateView(CreateView):
    model = Order
    template_name = 'shop/order_form.html'
    fields = ['flower', 'quantity', 'customer_name', 'customer_email']
    success_url = reverse_lazy('flower_list')

def add_to_cart(request, flower_id):
    flower = get_object_or_404(Flower, id=flower_id)
    cart = request.session.get('cart', {})
    
    # Convertir flower_id en string car les clés de session doivent être des strings
    flower_id_str = str(flower_id)
    
    if flower_id_str in cart:
        cart[flower_id_str] += 1
    else:
        cart[flower_id_str] = 1
    
    request.session['cart'] = cart
    request.session.modified = True  # S'assurer que la session est sauvegardée
    messages.success(request, f'{flower.name} a été ajouté au panier!')
    return redirect('flower_list')

def cart_view(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total = 0
    
    # Créer une liste des IDs à supprimer
    items_to_remove = []
    
    # D'abord, vérifier quelles fleurs existent encore
    for flower_id, quantity in cart.items():
        try:
            flower = Flower.objects.get(id=flower_id)
            item_total = flower.price * quantity
            cart_items.append({
                'flower': flower,
                'quantity': quantity,
                'total': item_total
            })
            total += item_total
        except Flower.DoesNotExist:
            items_to_remove.append(flower_id)
    
    # Ensuite, supprimer les fleurs qui n'existent plus
    if items_to_remove:
        for flower_id in items_to_remove:
            del cart[flower_id]
        request.session['cart'] = cart
        request.session.modified = True
    
    context = {
        'cart_items': cart_items,
        'total': total,
        'cart_items_count': sum(cart.values())
    }
    return render(request, 'shop/cart.html', context)

def remove_from_cart(request, flower_id):
    cart = request.session.get('cart', {})
    flower_id_str = str(flower_id)
    
    if flower_id_str in cart:
        del cart[flower_id_str]
        request.session['cart'] = cart
        request.session.modified = True
        messages.success(request, 'Article supprimé du panier avec succès!')
    
    return redirect('cart')

class CustomBouquetView(TemplateView):
    template_name = 'shop/custom_bouquet.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Create initial flower components if they don't exist
        if not FlowerComponent.objects.exists():
            components = [
                # Fleurs principales
                {'name': 'Rose rouge', 'price': 150.00, 'description': 'Rose rouge classique', 'category': 'main_flower'},
                {'name': 'Rose blanche', 'price': 150.00, 'description': 'Rose blanche élégante', 'category': 'main_flower'},
                {'name': 'Pivoine', 'price': 200.00, 'description': 'Pivoine luxueuse', 'category': 'main_flower'},
                {'name': 'Orchidée', 'price': 250.00, 'description': 'Orchidée exotique', 'category': 'main_flower'},
                
                # Fleurs secondaires
                {'name': 'Lys', 'price': 100.00, 'description': 'Lys parfumé', 'category': 'secondary_flower'},
                {'name': 'Tulipes', 'price': 80.00, 'description': 'Tulipes colorées', 'category': 'secondary_flower'},
                {'name': 'Iris', 'price': 90.00, 'description': 'Iris délicat', 'category': 'secondary_flower'},
                
                # Fleurs de remplissage
                {'name': 'Gypsophile', 'price': 50.00, 'description': 'Gypsophile aérien', 'category': 'filler'},
                {'name': 'Statice', 'price': 40.00, 'description': 'Statice coloré', 'category': 'filler'},
                {'name': 'Alstroemeria', 'price': 60.00, 'description': 'Alstroemeria délicat', 'category': 'filler'},
                
                # Feuillage
                {'name': 'Eucalyptus', 'price': 30.00, 'description': 'Eucalyptus parfumé', 'category': 'greenery'},
                {'name': 'Fougère', 'price': 25.00, 'description': 'Fougère élégante', 'category': 'greenery'},
                {'name': 'Lierre', 'price': 20.00, 'description': 'Lierre décoratif', 'category': 'greenery'},
                
                # Accessoires
                {'name': 'Ruban satin', 'price': 15.00, 'description': 'Ruban satin élégant', 'category': 'accessory'},
                {'name': 'Papier cadeau', 'price': 10.00, 'description': 'Papier cadeau premium', 'category': 'accessory'},
                {'name': 'Carte personnalisée', 'price': 5.00, 'description': 'Carte avec message personnalisé', 'category': 'accessory'},
            ]
            
            for component in components:
                FlowerComponent.objects.create(**component)
        
        # Get components by category
        context['main_flowers'] = FlowerComponent.objects.filter(category='main_flower')
        context['secondary_flowers'] = FlowerComponent.objects.filter(category='secondary_flower')
        context['filler_flowers'] = FlowerComponent.objects.filter(category='filler')
        context['greenery_choices'] = FlowerComponent.objects.filter(category='greenery')
        context['accessories'] = FlowerComponent.objects.filter(category='accessory')
        
        return context

    def post(self, request, *args, **kwargs):
        # Get form data
        name = request.POST.get('name')
        customer_name = request.POST.get('customer_name')
        customer_email = request.POST.get('customer_email')
        main_flower_id = request.POST.get('main_flower')
        secondary_flower_id = request.POST.get('secondary_flower')
        filler_flower_id = request.POST.get('filler_flower')
        greenery_id = request.POST.get('greenery')
        accessory_id = request.POST.get('accessory')
        special_instructions = request.POST.get('special_instructions')

        # Get flower components
        main_flower = get_object_or_404(FlowerComponent, id=main_flower_id)
        secondary_flower = get_object_or_404(FlowerComponent, id=secondary_flower_id) if secondary_flower_id else None
        filler_flower = get_object_or_404(FlowerComponent, id=filler_flower_id) if filler_flower_id else None
        greenery = get_object_or_404(FlowerComponent, id=greenery_id) if greenery_id else None
        accessory = get_object_or_404(FlowerComponent, id=accessory_id) if accessory_id else None

        # Calculate total price
        total_price = main_flower.price
        if secondary_flower:
            total_price += secondary_flower.price
        if filler_flower:
            total_price += filler_flower.price
        if greenery:
            total_price += greenery.price
        if accessory:
            total_price += accessory.price

        # Create custom bouquet
        custom_bouquet = CustomBouquet.objects.create(
            name=name,
            customer_name=customer_name,
            customer_email=customer_email,
            main_flower=main_flower,
            secondary_flower=secondary_flower,
            filler_flower=filler_flower,
            greenery=greenery,
            accessory=accessory,
            special_instructions=special_instructions,
            total_price=total_price
        )

        messages.success(request, 'Votre bouquet personnalisé a été créé avec succès!')
        return redirect('flower_list')

def get_component_price(request, component_id):
    component = get_object_or_404(FlowerComponent, id=component_id)
    return JsonResponse({'price': float(component.price)})

@login_required
def profile_view(request):
    user_orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'shop/profile.html', {
        'user': request.user,
        'orders': user_orders
    })

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Votre compte a été créé avec succès !')
            return redirect('flower_list')
    else:
        form = UserCreationForm()
    return render(request, 'shop/register.html', {'form': form})

@login_required
def order_create(request):
    cart = request.session.get('cart', {})
    if not cart:
        messages.warning(request, 'Votre panier est vide.')
        return redirect('cart')
    
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.total_price = sum(
                Flower.objects.get(id=flower_id).price * quantity
                for flower_id, quantity in cart.items()
            )
            order.save()
            
            # Créer les éléments de la commande
            for flower_id, quantity in cart.items():
                flower = Flower.objects.get(id=flower_id)
                order.items.create(
                    flower=flower,
                    quantity=quantity,
                    price=flower.price
                )
            
            # Vider le panier
            request.session['cart'] = {}
            request.session.modified = True
            
            messages.success(request, 'Votre commande a été créée avec succès !')
            return redirect('profile')
    else:
        form = OrderForm(initial={
            'customer_name': request.user.username,
            'customer_email': request.user.email
        })
    
    return render(request, 'shop/order_form.html', {
        'form': form,
        'cart_items': [
            {
                'flower': Flower.objects.get(id=flower_id),
                'quantity': quantity,
                'total': Flower.objects.get(id=flower_id).price * quantity
            }
            for flower_id, quantity in cart.items()
        ],
        'total': sum(
            Flower.objects.get(id=flower_id).price * quantity
            for flower_id, quantity in cart.items()
        )
    })

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, 'Connexion réussie !')
            return redirect('flower_list')
        else:
            messages.error(request, 'Nom d\'utilisateur ou mot de passe incorrect.')
    return render(request, 'registration/login.html')

def logout_view(request):
    logout(request)
    messages.success(request, 'Vous avez été déconnecté avec succès.')
    return redirect('flower_list')

@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'shop/order_detail.html', {
        'order': order,
        'items': order.items.all()
    })
