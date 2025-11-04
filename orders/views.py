from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.core.mail import send_mail
from django.conf import settings
from django.views.decorators.http import require_POST
from .models import Cart, CartItem, Order, OrderItem
from products.models import Product


def get_or_create_cart(user):
    """Get or create cart for user"""
    cart, created = Cart.objects.get_or_create(user=user)
    return cart


@login_required
def cart_detail(request):
    """Display shopping cart"""
    cart = get_or_create_cart(request.user)
    
    # Check if any item requires prescription
    prescription_required = cart.items.filter(product__prescription_required=True).exists()
    
    context = {
        'cart': cart,
        'prescription_required': prescription_required,
    }
    return render(request, 'orders/cart.html', context)


@login_required
@require_POST
def add_to_cart(request, product_id):
    """Add product to cart"""
    product = get_object_or_404(Product, id=product_id)
    quantity = int(request.POST.get('quantity', 1))
    
    if not product.is_in_stock:
        messages.error(request, 'এই ঔষধটি স্টকে নেই।')
        return redirect('products:product_detail', slug=product.slug)
    
    if quantity > product.stock_quantity:
        messages.error(request, f'স্টকে মাত্র {product.stock_quantity}টি পণ্য রয়েছে।')
        return redirect('products:product_detail', slug=product.slug)
    
    cart = get_or_create_cart(request.user)
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={'quantity': quantity}
    )
    
    if not created:
        new_quantity = cart_item.quantity + quantity
        if new_quantity > product.stock_quantity:
            messages.error(request, f'স্টকে মাত্র {product.stock_quantity}টি পণ্য রয়েছে।')
            return redirect('products:product_detail', slug=product.slug)
        cart_item.quantity = new_quantity
        cart_item.save()
    
    messages.success(request, f'{product.name} কার্টে যোগ করা হয়েছে।')
    return redirect('orders:cart_detail')


@login_required
@require_POST
def update_cart(request, item_id):
    """Update cart item quantity"""
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    quantity = int(request.POST.get('quantity', 1))
    
    if quantity > cart_item.product.stock_quantity:
        messages.error(request, f'স্টকে মাত্র {cart_item.product.stock_quantity}টি পণ্য রয়েছে।')
        return redirect('orders:cart_detail')
    
    if quantity > 0:
        cart_item.quantity = quantity
        cart_item.save()
        messages.success(request, 'কার্ট আপডেট করা হয়েছে।')
    else:
        cart_item.delete()
        messages.success(request, 'পণ্যটি কার্ট থেকে সরানো হয়েছে।')
    
    return redirect('orders:cart_detail')


@login_required
def remove_from_cart(request, item_id):
    """Remove item from cart"""
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    product_name = cart_item.product.name
    cart_item.delete()
    messages.success(request, f'{product_name} কার্ট থেকে সরানো হয়েছে।')
    return redirect('orders:cart_detail')


@login_required
@require_POST
def clear_cart(request):
    """Clear entire cart"""
    cart = get_or_create_cart(request.user)
    cart.clear()
    messages.success(request, 'কার্ট সফলভাবে খালি করা হয়েছে।')
    return redirect('orders:cart_detail')


@login_required
def checkout(request):
    """Checkout process"""
    cart = get_or_create_cart(request.user)
    
    if not cart.items.exists():
        messages.error(request, 'আপনার কার্ট খালি।')
        return redirect('orders:cart_detail')
    
    if request.method == 'POST':
        # Process checkout
        customer_name = request.POST.get('customer_name')
        customer_email = request.POST.get('customer_email')
        customer_phone = request.POST.get('customer_phone')
        shipping_address = request.POST.get('shipping_address')
        city = request.POST.get('city')
        postal_code = request.POST.get('postal_code', '')
        notes = request.POST.get('notes', '')
        
        # Validate stock availability
        for item in cart.items.all():
            if item.quantity > item.product.stock_quantity:
                messages.error(request, f'{item.product.name} এর মাত্র {item.product.stock_quantity}টি পণ্য স্টকে রয়েছে।')
                return redirect('orders:checkout')
        
        # Create order
        order = Order.objects.create(
            user=request.user,
            customer_name=customer_name,
            customer_email=customer_email,
            customer_phone=customer_phone,
            shipping_address=shipping_address,
            city=city,
            postal_code=postal_code,
            notes=notes,
            subtotal=cart.subtotal,
            total_amount=cart.subtotal,  # For now, no tax or shipping cost
        )
        
        # Create order items and reduce stock
        for item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
            )
            # Reduce stock
            item.product.reduce_stock(item.quantity)
        
        # Clear cart
        cart.clear()
        
        # Send confirmation email (in development, this will print to console)
        try:
            send_mail(
                f'অর্डার নিশ্চিতকরণ - {order.order_number}',
                f'আপনার অর্ডারের জন্য ধন্যবাদ। অর্ডার নম্বর: {order.order_number}',
                settings.DEFAULT_FROM_EMAIL or 'bokkor.pharmacy@gmail.com',
                [customer_email],
                fail_silently=False,
            )
        except Exception as e:
            print(f"Email sending failed: {e}")
        
        messages.success(request, 'অর্ডার সফলভাবে সম্পন্ন হয়েছে!')
        return redirect('orders:order_success', order_number=order.order_number)
    
    # Pre-fill form with user data and check prescription requirement
    user_profile = getattr(request.user, 'profile', None)
    prescription_required = cart.items.filter(product__prescription_required=True).exists()
    
    context = {
        'cart': cart,
        'user_profile': user_profile,
        'prescription_required': prescription_required,
    }
    return render(request, 'orders/checkout.html', context)


def order_success(request, order_number):
    """Order success page"""
    order = get_object_or_404(Order, order_number=order_number)
    context = {
        'order': order,
    }
    return render(request, 'orders/order_success.html', context)


@login_required
def my_orders(request):
    """User's order history"""
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    context = {
        'orders': orders,
    }
    return render(request, 'orders/my_orders.html', context)


@login_required
def order_detail(request, order_number):
    """Order detail page"""
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    context = {
        'order': order,
    }
    return render(request, 'orders/order_detail.html', context)
