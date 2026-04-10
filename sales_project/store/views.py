# Create your views here.
from django.shortcuts import render, redirect
from .models import Product, Order, OrderItem
from django.contrib.auth.decorators import login_required

def store(request):
    products = Product.objects.all()
    return render(request, 'store.html', {'products': products})

@login_required
def cart(request):
    order, created = Order.objects.get_or_create(user=request.user,complete=False)
    items = OrderItem.objects.filter(order=order)

    total = sum([item.get_total() for item in items])

    return render(request, 'cart.html', {
        'items': items,
        'total': total
    })


def add_to_cart(request, product_id):
    product = Product.objects.get(id=product_id)
    order, created = Order.objects.get_or_create(complete=False)

    item, created = OrderItem.objects.get_or_create(
        product=product,
        order=order
    )

    item.quantity += 1
    item.save()

    return redirect('cart')


def checkout(request):
    order = Order.objects.get(complete=False)
    order.complete = True
    order.save()
    return render(request, 'checkout.html')

@login_required
def orders(request):
    orders = Order.objects.filter(user=request.user, complete=True)
    return render(request, 'orders.html', {'orders': orders})

import stripe
from django.conf import settings
from django.http import JsonResponse

stripe.api_key = settings.STRIPE_SECRET_KEY

def create_checkout_session(request):
    order = Order.objects.get(user=request.user, complete=False)
    total = int(sum([item.get_total() for item in order.orderitem_set.all()]) * 100)

    session = stripe.checkout.Session.create(
        payment_method_types=['card'],
        line_items=[{
            'price_data': {
                'currency': 'usd',
                'product_data': {'name': 'Order Payment'},
                'unit_amount': total,
            },
            'quantity': 1,
        }],
        mode='payment',
        success_url='http://127.0.0.1:8000/success/',
        cancel_url='http://127.0.0.1:8000/cart/',
    )

    return JsonResponse({'id': session.id})

# myapp/views.py


from django.shortcuts import render

from django.shortcuts import redirect

# your product list (same as store)
PRODUCTS = [
    {"id": 1, "name": "Shirts", "price": 150},
    {"id": 2, "name": "Frocks", "price": 30},
    {"id": 3, "name": "Jeans", "price": 70},
]
def store(request):
    return render(request, "store.html", {"products": PRODUCTS})
def add_to_cart(request, id):
    cart = request.session.get('cart', [])

    # find product
    product = next((p for p in PRODUCTS if p["id"] == id), None)

    if product:
        cart.append(product)

    request.session['cart'] = cart

    return redirect('store')

def cart(request):
    cart = request.session.get('cart', [])
    return render(request, "cart.html", {"cart": cart})
from django.shortcuts import redirect


from django.shortcuts import redirect

def place_order(request):
    if request.method == "POST":
        cart = request.session.get('cart', [])

        if not cart:
            return redirect('cart')

        orders = request.session.get('orders', [])
        orders.append(cart)

        request.session['orders'] = orders
        request.session['cart'] = []

        return redirect('orders')


def orders(request):
    orders = request.session.get('orders', [])
    return render(request, "orders.html", {"orders": orders})


from django.shortcuts import render

def checkout(request):
    cart = request.session.get('cart', [])

    total = sum(item['price'] for item in cart)

    return render(request, "checkout.html", {
        "cart": cart,
        "total": total
    })