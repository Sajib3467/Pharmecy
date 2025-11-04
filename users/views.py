from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.contrib.auth.models import User
from django.db import transaction
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.db.models import Q, Sum, Count, F, Case, When, DecimalField
from django.db.models.functions import TruncMonth
import datetime
from .models import UserProfile
from .forms import CustomUserCreationForm, UserProfileForm, UserUpdateForm
from .admin_forms import ProductForm, CategoryForm, UserEditForm, UserProfileEditForm, BulkActionForm
from .utils import send_otp_email, verify_user_email
from orders.models import Order
from products.models import Product, Category


def verify_email(request, user_id):
    """Email verification with OTP"""
    try:
        user = get_object_or_404(User, id=user_id)
        
        if user.profile.email_verified:
            messages.info(request, 'আপনার ইমেইল ইতিমধ্যে যাচাই করা হয়েছে।')
            return redirect('users:login')
        
        if request.method == 'POST':
            otp_code = request.POST.get('otp_code', '').strip()
            
            if not otp_code:
                messages.error(request, 'OTP কোড প্রবেশ করান।')
            elif len(otp_code) != 6 or not otp_code.isdigit():
                messages.error(request, 'OTP কোড ৬ ডিজিটের হতে হবে।')
            elif verify_user_email(user, otp_code):
                messages.success(request, 'আপনার ইমেইল সফলভাবে যাচাই হয়েছে! এখন লগইন করুন।')
                return redirect('users:login')
            else:
                messages.error(request, 'OTP কোড ভুল বা মেয়াদ উত্তীর্ণ। আবার চেষ্টা করুন।')
        
        context = {
            'user': user,
            'email': user.email,
        }
        return render(request, 'users/verify_email.html', context)
        
    except User.DoesNotExist:
        messages.error(request, 'ব্যবহারকারী পাওয়া যায়নি।')
        return redirect('users:register')


def resend_otp(request, user_id):
    """Resend OTP code"""
    try:
        user = get_object_or_404(User, id=user_id)
        
        if user.profile.email_verified:
            messages.info(request, 'আপনার ইমেইল ইতিমধ্যে যাচাই করা হয়েছে।')
            return redirect('users:login')
        
        if send_otp_email(user):
            messages.success(request, f'নতুন OTP কোড আপনার ইমেইল {user.email} এ পাঠানো হয়েছে।')
        else:
            messages.error(request, 'OTP পাঠাতে সমস্যা হয়েছে। আবার চেষ্টা করুন।')
        
        return redirect('users:verify_email', user_id=user.id)
        
    except User.DoesNotExist:
        messages.error(request, 'ব্যবহারকারী পাওয়া যায়নি।')
        return redirect('users:register')


def register(request):
    """User registration for Bokkor Pharmacy"""
    if request.method == 'POST':
        user_form = CustomUserCreationForm(request.POST)
        profile_form = UserProfileForm(request.POST)
        
        if user_form.is_valid() and profile_form.is_valid():
            try:
                with transaction.atomic():
                    # Save the user (this will trigger profile creation via signals)
                    user = user_form.save()
                    
                    # Update the automatically created profile with form data
                    profile = user.profile
                    profile.phone = profile_form.cleaned_data['phone']
                    profile.address = profile_form.cleaned_data['address']
                    if profile_form.cleaned_data['date_of_birth']:
                        profile.date_of_birth = profile_form.cleaned_data['date_of_birth']
                    profile.save()
                    
                    # Deactivate user until email is verified
                    user.is_active = False
                    user.save()
                    
                    # Send OTP email
                    if send_otp_email(user):
                        messages.success(request, 
                            f'অভিনন্দন {user.get_full_name()}! আপনার রেজিস্ট্রেশন সফল হয়েছে। '
                            f'আপনার ইমেইল {user.email} এ একটি OTP কোড পাঠানো হয়েছে। '
                            f'অ্যাকাউন্ট সক্রিয় করতে OTP দিয়ে যাচাই করুন।')
                        return redirect('users:verify_email', user_id=user.id)
                    else:
                        messages.error(request, 'OTP ইমেইল পাঠাতে সমস্যা হয়েছে। আবার চেষ্টা করুন।')
                        user.delete()  # Delete user if email sending fails
                        
            except Exception as e:
                messages.error(request, f'নিবন্ধনে সমস্যা হয়েছে: {str(e)}। আবার চেষ্টা করুন।')
        else:
            # Show form validation errors
            if user_form.errors:
                for field, errors in user_form.errors.items():
                    for error in errors:
                        messages.error(request, f'{field}: {error}')
            if profile_form.errors:
                for field, errors in profile_form.errors.items():
                    for error in errors:
                        messages.error(request, f'{field}: {error}')
    else:
        user_form = CustomUserCreationForm()
        profile_form = UserProfileForm()
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form,
    }
    return render(request, 'users/register.html', context)


@login_required
def profile(request):
    """User profile page"""
    try:
        profile_obj = request.user.profile
    except UserProfile.DoesNotExist:
        profile_obj = UserProfile.objects.create(user=request.user)
    
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = UserProfileForm(request.POST, instance=profile_obj)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'প্রোফাইল সফলভাবে আপডেট হয়েছে!')
            return redirect('users:profile')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = UserProfileForm(instance=profile_obj)
    
    # Get user statistics
    recent_orders = Order.objects.filter(user=request.user).order_by('-created_at')[:5]
    total_orders = Order.objects.filter(user=request.user).count()
    total_spent = sum(order.total_amount for order in Order.objects.filter(user=request.user))
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        'recent_orders': recent_orders,
        'total_orders': total_orders,
        'total_spent': total_spent,
    }
    return render(request, 'users/profile.html', context)


def custom_logout(request):
    """Custom logout view that accepts both GET and POST"""
    logout(request)
    messages.success(request, 'আপনি সফলভাবে লগআউট হয়েছেন।')
    return redirect('main:home')


# Admin Views
def is_staff_or_superuser(user):
    """Check if user is staff or superuser"""
    return user.is_staff or user.is_superuser


@login_required
@user_passes_test(is_staff_or_superuser)
def admin_dashboard(request):
    """Admin dashboard with statistics"""
    # Get statistics
    total_products = Product.objects.count()
    total_orders = Order.objects.count()
    total_users = User.objects.count()
    total_revenue = Order.objects.filter(status='delivered').aggregate(
        total=Sum('total_amount'))['total'] or 0
    
    # Recent orders
    recent_orders = Order.objects.select_related('user').order_by('-created_at')[:10]
    
    # Low stock products
    low_stock_products = Product.objects.filter(
        stock_quantity__lte=10
    ).order_by('stock_quantity')[:5]
    
    # Order status counts for better overview
    pending_orders = Order.objects.filter(status='pending').count()
    processing_orders = Order.objects.filter(status='processing').count()
    delivered_orders = Order.objects.filter(status='delivered').count()
    
    context = {
        'total_products': total_products,
        'total_orders': total_orders,
        'total_users': total_users,
        'total_revenue': total_revenue,
        'recent_orders': recent_orders,
        'low_stock_products': low_stock_products,
        'pending_orders': pending_orders,
        'processing_orders': processing_orders,
        'delivered_orders': delivered_orders,
    }
    return render(request, 'users/admin_dashboard.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
def admin_products(request):
    """Admin products management"""
    query = request.GET.get('q', '')
    category_filter = request.GET.get('category', '')
    status_filter = request.GET.get('status', '')
    
    products = Product.objects.select_related('category').all()
    
    if query:
        products = products.filter(
            Q(name__icontains=query) | 
            Q(brand__icontains=query) | 
            Q(sku__icontains=query)
        )
    
    if category_filter:
        products = products.filter(category_id=category_filter)
    
    if status_filter:
        products = products.filter(status=status_filter)
    
    products = products.order_by('-created_at')
    
    # Pagination
    paginator = Paginator(products, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    categories = Category.objects.all()
    
    context = {
        'page_obj': page_obj,
        'categories': categories,
        'query': query,
        'category_filter': category_filter,
        'status_filter': status_filter,
    }
    return render(request, 'users/admin_products.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
def admin_orders(request):
    """Admin orders management"""
    status_filter = request.GET.get('status', '')
    query = request.GET.get('q', '')
    
    orders = Order.objects.select_related('user').all()
    
    if status_filter:
        orders = orders.filter(status=status_filter)
    
    if query:
        orders = orders.filter(
            Q(order_number__icontains=query) |
            Q(customer_name__icontains=query) |
            Q(customer_email__icontains=query) |
            Q(customer_phone__icontains=query)
        )
    
    orders = orders.order_by('-created_at')
    
    # Pagination
    paginator = Paginator(orders, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'status_filter': status_filter,
        'query': query,
    }
    return render(request, 'users/admin_orders.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
def admin_users(request):
    """Admin users management"""
    query = request.GET.get('q', '')
    is_active_filter = request.GET.get('is_active', '')
    
    users = User.objects.select_related('profile').all()
    
    if query:
        users = users.filter(
            Q(username__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(email__icontains=query)
        )
    
    if is_active_filter:
        users = users.filter(is_active=is_active_filter == 'true')
    
    users = users.order_by('-date_joined')
    
    # Pagination
    paginator = Paginator(users, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # User statistics
    from django.utils import timezone
    today = timezone.now().date()
    
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    staff_users = User.objects.filter(is_staff=True).count()
    new_users_today = User.objects.filter(date_joined__date=today).count()
    
    context = {
        'page_obj': page_obj,
        'query': query,
        'is_active_filter': is_active_filter,
        'total_users': total_users,
        'active_users': active_users,
        'staff_users': staff_users,
        'new_users_today': new_users_today,
    }
    return render(request, 'users/admin_users.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
def admin_categories(request):
    """Admin categories management"""
    categories = Category.objects.annotate(
        product_count=Count('products')
    ).order_by('-created_at')
    
    context = {
        'categories': categories,
    }
    return render(request, 'users/admin_categories.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
def admin_reports(request):
    """Admin reports"""
    # Sales by month
    
    # Last 6 months sales
    six_months_ago = datetime.date.today() - datetime.timedelta(days=180)
    monthly_sales = Order.objects.filter(
        created_at__date__gte=six_months_ago,
        status='delivered'
    ).annotate(
        month=TruncMonth('created_at')
    ).values('month').annotate(
        total_sales=Sum('total_amount'),
        order_count=Count('id')
    ).order_by('month')
    
    # Top selling products
    from products.models import Product
    from orders.models import OrderItem
    
    # Calculate total revenue using proper formula
    top_products = OrderItem.objects.values(
        'product__name'
    ).annotate(
        total_quantity=Sum('quantity'),
        total_revenue=Sum(
            Case(
                When(discount_percentage__gt=0, 
                     then=F('quantity') * (F('unit_price') - (F('unit_price') * F('discount_percentage') / 100))
                ),
                default=F('quantity') * F('unit_price'),
                output_field=DecimalField(max_digits=10, decimal_places=2)
            )
        )
    ).order_by('-total_quantity')[:10]
    
    context = {
        'monthly_sales': monthly_sales,
        'top_products': top_products,
    }
    return render(request, 'users/admin_reports.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
def admin_order_detail(request, order_id):
    """Admin order detail view"""
    order = get_object_or_404(Order, id=order_id)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in ['pending', 'processing', 'shipped', 'delivered', 'cancelled']:
            order.status = new_status
            order.save()
            messages.success(request, f'অর্ডার স্ট্যাটাস "{new_status}" এ পরিবর্তন করা হয়েছে।')
            return redirect('users:admin_order_detail', order_id=order.id)
    
    context = {
        'order': order,
    }
    return render(request, 'users/admin_order_detail.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
def admin_low_stock(request):
    """Low stock products"""
    low_stock_products = Product.objects.filter(
        stock_quantity__lte=10
    ).order_by('stock_quantity')
    
    context = {
        'products': low_stock_products,
    }
    return render(request, 'users/admin_low_stock.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
def admin_add_product(request):
    """Add new product"""
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            if not product.slug:
                from django.utils.text import slugify
                product.slug = slugify(product.name)
            product.save()
            messages.success(request, f'নতুন ঔষধ "{product.name}" সফলভাবে যোগ করা হয়েছে!')
            return redirect('users:admin_products')
        else:
            messages.error(request, 'ফর্মে কিছু ত্রুটি আছে। অনুগ্রহ করে ঠিক করুন।')
    else:
        form = ProductForm()
    
    context = {
        'form': form,
        'title': 'নতুন ঔষধ যোগ করুন',
        'action': 'add'
    }
    return render(request, 'users/admin_product_form.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
def admin_edit_product(request, product_id):
    """Edit existing product"""
    product = get_object_or_404(Product, id=product_id)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            product = form.save(commit=False)
            if not product.slug:
                from django.utils.text import slugify
                product.slug = slugify(product.name)
            product.save()
            messages.success(request, f'ঔষধ "{product.name}" সফলভাবে আপডেট করা হয়েছে!')
            return redirect('users:admin_products')
        else:
            messages.error(request, 'ফর্মে কিছু ত্রুটি আছে। অনুগ্রহ করে ঠিক করুন।')
    else:
        form = ProductForm(instance=product)
    
    context = {
        'form': form,
        'product': product,
        'title': f'"{product.name}" সম্পাদনা করুন',
        'action': 'edit'
    }
    return render(request, 'users/admin_product_form.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
def admin_delete_product(request, product_id):
    """Delete product"""
    product = get_object_or_404(Product, id=product_id)
    
    if request.method == 'POST':
        product_name = product.name
        product.delete()
        messages.success(request, f'ঔষধ "{product_name}" সফলভাবে মুছে ফেলা হয়েছে!')
        return redirect('users:admin_products')
    
    context = {
        'product': product,
        'title': 'ঔষধ মুছে ফেলুন'
    }
    return render(request, 'users/admin_delete_confirm.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
def admin_add_category(request):
    """Add new category"""
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save(commit=False)
            if not category.slug:
                from django.utils.text import slugify
                category.slug = slugify(category.name)
            category.save()
            messages.success(request, f'নতুন ক্যাটাগরি "{category.name}" সফলভাবে যোগ করা হয়েছে!')
            return redirect('users:admin_categories')
        else:
            messages.error(request, 'ফর্মে কিছু ত্রুটি আছে। অনুগ্রহ করে ঠিক করুন।')
    else:
        form = CategoryForm()
    
    context = {
        'form': form,
        'title': 'নতুন ক্যাটাগরি যোগ করুন',
        'action': 'add'
    }
    return render(request, 'users/admin_category_form.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
def admin_edit_category(request, category_id):
    """Edit existing category"""
    category = get_object_or_404(Category, id=category_id)
    
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            category = form.save(commit=False)
            if not category.slug:
                from django.utils.text import slugify
                category.slug = slugify(category.name)
            category.save()
            messages.success(request, f'ক্যাটাগরি "{category.name}" সফলভাবে আপডেট করা হয়েছে!')
            return redirect('users:admin_categories')
        else:
            messages.error(request, 'ফর্মে কিছু ত্রুটি আছে। অনুগ্রহ করে ঠিক করুন।')
    else:
        form = CategoryForm(instance=category)
    
    context = {
        'form': form,
        'category': category,
        'title': f'"{category.name}" সম্পাদনা করুন',
        'action': 'edit'
    }
    return render(request, 'users/admin_category_form.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
def admin_delete_category(request, category_id):
    """Delete category"""
    category = get_object_or_404(Category, id=category_id)
    
    if request.method == 'POST':
        if category.products.exists():
            messages.error(request, f'"{category.name}" ক্যাটাগরি মুছে ফেলা যাবে না কারণ এতে ঔষধ আছে!')
            return redirect('users:admin_categories')
        
        category_name = category.name
        category.delete()
        messages.success(request, f'ক্যাটাগরি "{category_name}" সফলভাবে মুছে ফেলা হয়েছে!')
        return redirect('users:admin_categories')
    
    context = {
        'category': category,
        'title': 'ক্যাটাগরি মুছে ফেলুন'
    }
    return render(request, 'users/admin_delete_confirm.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
def admin_edit_user(request, user_id):
    """Edit user details"""
    user_obj = get_object_or_404(User, id=user_id)
    
    try:
        profile = user_obj.profile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=user_obj)
    
    if request.method == 'POST':
        user_form = UserEditForm(request.POST, instance=user_obj)
        profile_form = UserProfileEditForm(request.POST, instance=profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, f'ব্যবহারকারী "{user_obj.get_full_name() or user_obj.username}" সফলভাবে আপডেট করা হয়েছে!')
            return redirect('users:admin_users')
        else:
            messages.error(request, 'ফর্মে কিছু ত্রুটি আছে। অনুগ্রহ করে ঠিক করুন।')
    else:
        user_form = UserEditForm(instance=user_obj)
        profile_form = UserProfileEditForm(instance=profile)
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        'user_obj': user_obj,
        'title': f'"{user_obj.get_full_name() or user_obj.username}" সম্পাদনা করুন'
    }
    return render(request, 'users/admin_user_form.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
def admin_bulk_actions(request):
    """Handle bulk actions"""
    if request.method == 'POST':
        action = request.POST.get('action')
        selected_items = request.POST.getlist('selected_items')
        
        if not action or not selected_items:
            messages.error(request, 'অ্যাকশন বা আইটেম নির্বাচন করুন!')
            return redirect('users:admin_products')
        
        if action == 'activate':
            Product.objects.filter(id__in=selected_items).update(status='active')
            messages.success(request, f'{len(selected_items)} টি পণ্য সক্রিয় করা হয়েছে!')
        
        elif action == 'deactivate':
            Product.objects.filter(id__in=selected_items).update(status='inactive')
            messages.success(request, f'{len(selected_items)} টি পণ্য নিষ্ক্রিয় করা হয়েছে!')
        
        elif action == 'delete':
            deleted_count = Product.objects.filter(id__in=selected_items).count()
            Product.objects.filter(id__in=selected_items).delete()
            messages.success(request, f'{deleted_count} টি পণ্য মুছে ফেলা হয়েছে!')
        
        elif action == 'featured':
            Product.objects.filter(id__in=selected_items).update(featured=True)
            messages.success(request, f'{len(selected_items)} টি পণ্য ফিচার্ড করা হয়েছে!')
        
        elif action == 'unfeatured':
            Product.objects.filter(id__in=selected_items).update(featured=False)
            messages.success(request, f'{len(selected_items)} টি পণ্য ফিচার্ড তালিকা থেকে সরানো হয়েছে!')
    
    return redirect('users:admin_products')


@login_required
@user_passes_test(is_staff_or_superuser)
def admin_backup(request):
    """Database backup functionality"""
    messages.info(request, 'ব্যাকআপ ফিচার শীঘ্রই যোগ করা হবে।')
    return redirect('users:admin_dashboard')


def admin_login(request):
    """Custom admin login view"""
    if request.user.is_authenticated:
        if request.user.is_staff or request.user.is_superuser:
            return redirect('users:admin_dashboard')
        else:
            messages.error(request, 'আপনার অ্যাডমিন অ্যাক্সেস নেই।')
            return redirect('main:home')
    
    if request.method == 'POST':
        from .forms import CustomAuthenticationForm
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if user.is_staff or user.is_superuser:
                login(request, user)
                messages.success(request, f'স্বাগতম, {user.get_full_name() or user.username}!')
                return redirect('users:admin_dashboard')
            else:
                messages.error(request, 'আপনার অ্যাডমিন অ্যাক্সেস নেই।')
    else:
        from .forms import CustomAuthenticationForm
        form = CustomAuthenticationForm()
    
    return render(request, 'users/admin_login.html', {'form': form})
