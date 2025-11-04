from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Product, Category


def product_list(request, category_slug=None):
    """List all products with filtering and pagination"""
    products = Product.objects.filter(status='active').select_related('category')
    category_filter = None
    
    # Filter by category (from URL parameter or GET parameter)
    if category_slug:
        category_filter = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category_filter)
    elif request.GET.get('category'):
        category_slug = request.GET.get('category')
        category_filter = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category_filter)
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(brand__icontains=search_query) |
            Q(composition__icontains=search_query)
        )
    
    # Sorting
    sort_by = request.GET.get('sort', '')
    if sort_by == 'name':
        products = products.order_by('name')
    elif sort_by == '-name':
        products = products.order_by('-name')
    elif sort_by == 'price':
        products = products.order_by('price')
    elif sort_by == '-price':
        products = products.order_by('-price')
    elif sort_by == '-created_at':
        products = products.order_by('-created_at')
    else:
        # Default sorting: featured first, then by name
        products = products.order_by('-featured', 'name')
    
    # Filter by stock status
    in_stock_only = request.GET.get('in_stock')
    if in_stock_only:
        products = products.filter(stock_quantity__gt=0)
    
    # Pagination
    paginator = Paginator(products, 12)  # Show 12 products per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get all categories for sidebar
    categories = Category.objects.all().order_by('name')
    
    context = {
        'products': page_obj,  # Changed from page_obj to products to match template
        'page_obj': page_obj,
        'category_filter': category_filter,  # Changed from category to category_filter
        'categories': categories,
        'search_query': search_query,
        'current_sort': sort_by,
        'in_stock_only': in_stock_only,
        'is_paginated': page_obj.has_other_pages(),
    }
    return render(request, 'products/product_list.html', context)


def product_detail(request, slug):
    """Product detail page"""
    product = get_object_or_404(
        Product.objects.select_related('category'),
        slug=slug,
        status='active'
    )
    
    # Get related products from the same category
    related_products = Product.objects.filter(
        category=product.category,
        status='active'
    ).exclude(id=product.id)[:4]
    
    context = {
        'product': product,
        'related_products': related_products,
    }
    return render(request, 'products/product_detail.html', context)
