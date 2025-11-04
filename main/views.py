from django.shortcuts import render, redirect
from django.contrib import messages
from django.db.models import Q
from products.models import Product, Category


def home(request):
    """Bokkor Pharmacy Homepage with featured products and search"""
    featured_products = Product.objects.filter(
        featured=True, 
        status='active'
    ).select_related('category')[:8]
    
    categories = Category.objects.all()[:6]
    
    # Get latest products
    latest_products = Product.objects.filter(
        status='active'
    ).select_related('category')[:6]
    
    context = {
        'featured_products': featured_products,
        'categories': categories,
        'latest_products': latest_products,
    }
    return render(request, 'main/home.html', context)


def about(request):
    """About Bokkor Pharmacy page"""
    return render(request, 'main/about.html')


def contact(request):
    """Contact page for Bokkor Pharmacy"""
    if request.method == 'POST':
        # Handle contact form submission
        name = request.POST.get('name')
        email = request.POST.get('email')
        message = request.POST.get('message')
        
        # In a real application, you'd send this to email or save to database
        messages.success(request, 'আপনার বার্তার জন্য ধন্যবাদ। আমরা শীঘ্রই আপনার সাথে যোগাযোগ করব!')
        return redirect('main:contact')
    
    return render(request, 'main/contact.html')


def search_products(request):
    """Search products in Bokkor Pharmacy"""
    query = request.GET.get('q', '')
    products = Product.objects.none()
    
    if query:
        products = Product.objects.filter(
            Q(name__icontains=query) | 
            Q(description__icontains=query) |
            Q(composition__icontains=query) |
            Q(brand__icontains=query),
            status='active'
        ).select_related('category')
    
    context = {
        'products': products,
        'query': query,
    }
    return render(request, 'main/search.html', context)
