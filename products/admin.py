from django.contrib import admin
from .models import Category, Product, ProductImage


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'icon', 'created_at']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name']
    list_filter = ['created_at']


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'brand', 'price', 'discounted_price', 'stock_quantity', 'status', 'featured']
    list_filter = ['status', 'featured', 'category', 'prescription_required', 'created_at']
    search_fields = ['name', 'brand', 'sku', 'description']
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ['status', 'featured', 'stock_quantity']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [ProductImageInline]
    list_per_page = 25
    actions = ['make_active', 'make_inactive', 'mark_as_featured', 'unmark_as_featured', 'delete_selected_medicines']
    
    fieldsets = (
        ('বেসিক তথ্য', {
            'fields': ('name', 'slug', 'sku', 'category', 'brand', 'status', 'featured')
        }),
        ('বর্ণনা', {
            'fields': ('description', 'composition', 'usage_instructions')
        }),
        ('মূল্য ও স্টক', {
            'fields': ('price', 'discount_percentage', 'stock_quantity', 'low_stock_threshold')
        }),
        ('ঔষধের তথ্য', {
            'fields': ('prescription_required', 'expiry_date')
        }),
        ('ছবি', {
            'fields': ('image',)
        }),
        ('টাইমস্ট্যাম্প', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def discounted_price(self, obj):
        return f"৳{obj.discounted_price}"
    discounted_price.short_description = "ছাড়ের পর দাম"

    # Custom Actions
    def make_active(self, request, queryset):
        updated = queryset.update(status='active')
        self.message_user(request, f'{updated} টি ঔষধ সক্রিয় করা হয়েছে।')
    make_active.short_description = "নির্বাচিত ঔষধগুলো সক্রিয় করুন"

    def make_inactive(self, request, queryset):
        updated = queryset.update(status='inactive')
        self.message_user(request, f'{updated} টি ঔষধ নিষ্ক্রিয় করা হয়েছে।')
    make_inactive.short_description = "নির্বাচিত ঔষধগুলো নিষ্ক্রিয় করুন"

    def mark_as_featured(self, request, queryset):
        updated = queryset.update(featured=True)
        self.message_user(request, f'{updated} টি ঔষধ ফিচার্ড করা হয়েছে।')
    mark_as_featured.short_description = "নির্বাচিত ঔষধগুলো ফিচার্ড করুন"

    def unmark_as_featured(self, request, queryset):
        updated = queryset.update(featured=False)
        self.message_user(request, f'{updated} টি ঔষধ ফিচার্ড তালিকা থেকে সরানো হয়েছে।')
    unmark_as_featured.short_description = "নির্বাচিত ঔষধগুলো ফিচার্ড তালিকা থেকে সরান"

    def delete_selected_medicines(self, request, queryset):
        count = queryset.count()
        queryset.delete()
        self.message_user(request, f'{count} টি ঔষধ সফলভাবে মুছে ফেলা হয়েছে।')
    delete_selected_medicines.short_description = "নির্বাচিত ঔষধগুলো মুছে ফেলুন"
