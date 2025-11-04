from django import forms
from django.contrib.auth.models import User
from products.models import Product, Category
from .models import UserProfile


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'name', 'slug', 'sku', 'category', 'brand', 'description', 
            'composition', 'usage_instructions', 'price', 'discount_percentage',
            'stock_quantity', 'low_stock_threshold', 'prescription_required',
            'expiry_date', 'image', 'status', 'featured'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'ঔষধের নাম'}),
            'slug': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'URL slug (স্বয়ংক্রিয়)'}),
            'sku': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'SKU কোড'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'brand': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'ব্র্যান্ড নাম'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'ঔষধের বিবরণ'}),
            'composition': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'উপাদান সমূহ'}),
            'usage_instructions': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'ব্যবহারের নিয়ম'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': 'মূল্য'}),
            'discount_percentage': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'max': '100', 'placeholder': 'ছাড় (%)'}),
            'stock_quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'placeholder': 'স্টক পরিমাণ'}),
            'low_stock_threshold': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'placeholder': 'কম স্টক সতর্কতা'}),
            'prescription_required': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'expiry_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'featured': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'name': 'ঔষধের নাম',
            'slug': 'URL Slug',
            'sku': 'SKU কোড',
            'category': 'ক্যাটাগরি',
            'brand': 'ব্র্যান্ড',
            'description': 'বিবরণ',
            'composition': 'উপাদান',
            'usage_instructions': 'ব্যবহারের নিয়ম',
            'price': 'মূল্য (৳)',
            'discount_percentage': 'ছাড় (%)',
            'stock_quantity': 'স্টক পরিমাণ',
            'low_stock_threshold': 'কম স্টক সতর্কতা',
            'prescription_required': 'প্রেসক্রিপশন প্রয়োজন',
            'expiry_date': 'মেয়াদ শেষের তারিখ',
            'image': 'ছবি',
            'status': 'স্ট্যাটাস',
            'featured': 'ফিচার্ড',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['slug'].help_text = 'খালি রাখলে নাম থেকে স্বয়ংক্রিয়ভাবে তৈরি হবে'


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'slug', 'icon', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'ক্যাটাগরির নাম'}),
            'slug': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'URL slug (স্বয়ংক্রিয়)'}),
            'icon': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'FontAwesome icon class (যেমন: fas fa-pills)'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'ক্যাটাগরির বিবরণ'}),
        }
        labels = {
            'name': 'ক্যাটাগরির নাম',
            'slug': 'URL Slug',
            'icon': 'আইকন',
            'description': 'বিবরণ',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['slug'].help_text = 'খালি রাখলে নাম থেকে স্বয়ংক্রিয়ভাবে তৈরি হবে'


class UserEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'is_active', 'is_staff']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_staff': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'first_name': 'নামের প্রথম অংশ',
            'last_name': 'নামের শেষ অংশ',
            'email': 'ইমেইল ঠিকানা',
            'is_active': 'সক্রিয়',
            'is_staff': 'স্টাফ',
        }


class UserProfileEditForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['phone', 'address', 'date_of_birth']
        widgets = {
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'date_of_birth': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }
        labels = {
            'phone': 'ফোন নম্বর',
            'address': 'ঠিকানা',
            'date_of_birth': 'জন্মতারিখ',
        }


class BulkActionForm(forms.Form):
    ACTION_CHOICES = [
        ('', 'একটি অ্যাকশন নির্বাচন করুন'),
        ('activate', 'সক্রিয় করুন'),
        ('deactivate', 'নিষ্ক্রিয় করুন'),
        ('delete', 'মুছে ফেলুন'),
        ('featured', 'ফিচার্ড করুন'),
        ('unfeatured', 'ফিচার্ড তালিকা থেকে সরান'),
    ]
    
    action = forms.ChoiceField(
        choices=ACTION_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    selected_items = forms.CharField(widget=forms.HiddenInput())