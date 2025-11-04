from django.core.management.base import BaseCommand
from products.models import Category, Product, ProductImage
import os
from django.conf import settings


class Command(BaseCommand):
    help = 'Add sample medicine data to the pharmacy database'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Adding sample medicine data...'))

        # Create categories
        categories_data = [
            {
                'name': 'ব্যথার ওষুধ',
                'slug': 'pain-medicine',
                'description': 'সকল প্রকার ব্যথা নাশক ওষুধ',
                'icon': 'fas fa-capsules'
            },
            {
                'name': 'জ্বরের ওষুধ',
                'slug': 'fever-medicine',
                'description': 'জ্বর ও সর্দি-কাশির ওষুধ',
                'icon': 'fas fa-thermometer-half'
            },
            {
                'name': 'হজমের ওষুধ',
                'slug': 'digestive-medicine',
                'description': 'পেটের সমস্যা ও হজমের ওষুধ',
                'icon': 'fas fa-stomach'
            },
            {
                'name': 'চর্মরোগের ওষুধ',
                'slug': 'skin-medicine',
                'description': 'চর্মরোগ ও অ্যালার্জির ওষুধ',
                'icon': 'fas fa-hand-holding-medical'
            },
            {
                'name': 'ভিটামিন ও মিনারেল',
                'slug': 'vitamins-minerals',
                'description': 'ভিটামিন, মিনারেল ও সাপ্লিমেন্ট',
                'icon': 'fas fa-pills'
            },
            {
                'name': 'ডায়াবেটিসের ওষুধ',
                'slug': 'diabetes-medicine',
                'description': 'ডায়াবেটিস নিয়ন্ত্রণের ওষুধ',
                'icon': 'fas fa-syringe'
            }
        ]

        created_categories = {}
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults={
                    'slug': cat_data['slug'],
                    'description': cat_data['description'],
                    'icon': cat_data['icon']
                }
            )
            created_categories[cat_data['name']] = category
            if created:
                self.stdout.write(f"Created category: {category.name}")
            else:
                self.stdout.write(f"Category already exists: {category.name}")

        # Create products
        products_data = [
            # ব্যথার ওষুধ
            {
                'name': 'প্যারাসিটামল ৫০০ মিগ্রা',
                'brand': 'স্কয়ার',
                'category': 'ব্যথার ওষুধ',
                'description': 'জ্বর, মাথাব্যথা, দাঁতের ব্যথা এবং সাধারণ ব্যথার জন্য কার্যকর ওষুধ।',
                'price': 2.50,
                'discount_price': 2.00,
                'stock': 500,
                'prescription_required': False,
                'featured': True,
                'generic_name': 'Paracetamol',
                'dosage_form': 'ট্যাবলেট',
                'strength': '৫০০ মিগ্রা',
                'manufacturer': 'স্কয়ার ফার্মাসিউটিক্যালস লিমিটেড',
                'side_effects': 'সাধারণত কোন পার্শ্ব প্রতিক্রিয়া নেই।',
                'usage_instructions': 'দিনে ৩-৪ বার ১টি করে ট্যাবলেট সেবন করুন।'
            },
            {
                'name': 'আইবুপ্রোফেন ৪০০ মিগ্রা',
                'brand': 'বেক্সিমকো',
                'category': 'ব্যথার ওষুধ',
                'description': 'প্রদাহ ও ব্যথা কমানোর জন্য কার্যকর ওষুধ।',
                'price': 5.00,
                'discount_price': 4.50,
                'stock': 300,
                'prescription_required': False,
                'featured': False,
                'generic_name': 'Ibuprofen',
                'dosage_form': 'ট্যাবলেট',
                'strength': '৪০০ মিগ্রা',
                'manufacturer': 'বেক্সিমকো ফার্মা',
                'side_effects': 'পেট খারাপ, বমি বমি ভাব হতে পারে।',
                'usage_instructions': 'দিনে ২-ৃ বার খাবারের পর সেবন করুন।'
            },
            # জ্বরের ওষুধ
            {
                'name': 'নাপা এক্সটেন্ড ৬৬৫ মিগ্রা',
                'brand': 'বিইএমএস',
                'category': 'জ্বরের ওষুধ',
                'description': 'দীর্ঘমেয়াদী জ্বর ও ব্যথার উপশমের জন্য।',
                'price': 4.00,
                'discount_price': 3.50,
                'stock': 200,
                'prescription_required': False,
                'featured': True,
                'generic_name': 'Paracetamol Extended Release',
                'dosage_form': 'ট্যাবলেট',
                'strength': '৬৬৫ মিগ্রা',
                'manufacturer': 'বিইএমএস',
                'side_effects': 'সাধারণত নিরাপদ।',
                'usage_instructions': '১২ ঘন্টা পর পর ১টি করে ট্যাবলেট সেবন করুন।'
            },
            {
                'name': 'হিস্টাসিন সিরাপ',
                'brand': 'স্কয়ার',
                'category': 'জ্বরের ওষুধ',
                'description': 'সর্দি-কাশি ও অ্যালার্জির জন্য কার্যকর সিরাপ।',
                'price': 65.00,
                'discount_price': 60.00,
                'stock': 150,
                'prescription_required': False,
                'featured': False,
                'generic_name': 'Chlorpheniramine + Dextromethorphan',
                'dosage_form': 'সিরাপ',
                'strength': '১০০ মিলি',
                'manufacturer': 'স্কয়ার ফার্মাসিউটিক্যালস',
                'side_effects': 'তন্দ্রাচ্ছন্নতা হতে পারে।',
                'usage_instructions': 'দিনে ৩ বার ১ চা চামচ করে সেবন করুন।'
            },
            # হজমের ওষুধ
            {
                'name': 'অ্যান্টাসিড প্লাস',
                'brand': 'রেনাটা',
                'category': 'হজমের ওষুধ',
                'description': 'গ্যাস্ট্রিক ও অম্বলের জন্য তাৎক্ষণিক উপশম।',
                'price': 3.00,
                'discount_price': 2.50,
                'stock': 400,
                'prescription_required': False,
                'featured': True,
                'generic_name': 'Aluminum Hydroxide + Magnesium Hydroxide',
                'dosage_form': 'ট্যাবলেট',
                'strength': '৫০০ মিগ্রা',
                'manufacturer': 'রেনাটা লিমিটেড',
                'side_effects': 'কোষ্ঠকাঠিন্য হতে পারে।',
                'usage_instructions': 'খাবারের ১ ঘন্টা পর বা প্রয়োজনে সেবন করুন।'
            },
            {
                'name': 'ডমপেরিডন ১০ মিগ্রা',
                'brand': 'ইনসেপ্টা',
                'category': 'হজমের ওষুধ',
                'description': 'বমি বমি ভাব ও বদহজমের জন্য কার্যকর।',
                'price': 4.50,
                'discount_price': 4.00,
                'stock': 250,
                'prescription_required': True,
                'featured': False,
                'generic_name': 'Domperidone',
                'dosage_form': 'ট্যাবলেট',
                'strength': '১০ মিগ্রা',
                'manufacturer': 'ইনসেপ্টা ফার্মাসিউটিক্যালস',
                'side_effects': 'মাথাব্যথা, পেট ব্যথা হতে পারে।',
                'usage_instructions': 'খাবারের আগে দিনে ৩ বার সেবন করুন।'
            },
            # ভিটামিন ও মিনারেল
            {
                'name': 'ভিটামিন সি ৫০০ মিগ্রা',
                'brand': 'একমি',
                'category': 'ভিটামিন ও মিনারেল',
                'description': 'রোগ প্রতিরোধ ক্ষমতা বৃদ্ধি ও স্কার্ভি প্রতিরোধে।',
                'price': 6.00,
                'discount_price': 5.50,
                'stock': 350,
                'prescription_required': False,
                'featured': True,
                'generic_name': 'Vitamin C',
                'dosage_form': 'ট্যাবলেট',
                'strength': '৫০০ মিগ্রা',
                'manufacturer': 'একমি ল্যাবরেটরিজ',
                'side_effects': 'অতিরিক্ত সেবনে পেট খারাপ হতে পারে।',
                'usage_instructions': 'দিনে ১টি ট্যাবলেট সেবন করুন।'
            },
            {
                'name': 'ক্যালসিয়াম প্লাস ডি৩',
                'brand': 'স্কয়ার',
                'category': 'ভিটামিন ও মিনারেল',
                'description': 'হাড় ও দাঁতের মজবুতির জন্য ক্যালসিয়াম ও ভিটামিন ডি৩।',
                'price': 8.00,
                'discount_price': 7.50,
                'stock': 200,
                'prescription_required': False,
                'featured': False,
                'generic_name': 'Calcium Carbonate + Vitamin D3',
                'dosage_form': 'ট্যাবলেট',
                'strength': '৫০০ মিগ্রা + ২০০ আইইউ',
                'manufacturer': 'স্কয়ার ফার্মাসিউটিক্যালস',
                'side_effects': 'কোষ্ঠকাঠিন্য হতে পারে।',
                'usage_instructions': 'দিনে ১-২টি ট্যাবলেট খাবারের সাথে সেবন করুন।'
            },
            # ডায়াবেটিসের ওষুধ
            {
                'name': 'মেটফরমিন ৫০০ মিগ্রা',
                'brand': 'বেক্সিমকো',
                'category': 'ডায়াবেটিসের ওষুধ',
                'description': 'টাইপ ২ ডায়াবেটিস নিয়ন্ত্রণের জন্য কার্যকর ওষুধ।',
                'price': 3.50,
                'discount_price': 3.00,
                'stock': 300,
                'prescription_required': True,
                'featured': True,
                'generic_name': 'Metformin HCl',
                'dosage_form': 'ট্যাবলেট',
                'strength': '৫০০ মিগ্রা',
                'manufacturer': 'বেক্সিমকো ফার্মা',
                'side_effects': 'বমি বমি ভাব, পেট খারাপ হতে পারে।',
                'usage_instructions': 'খাবারের সাথে বা পরে চিকিৎসকের পরামর্শ অনুযায়ী সেবন করুন।'
            },
            # চর্মরোগের ওষুধ
            {
                'name': 'বেটনোভেট ক্রিম',
                'brand': 'গ্ল্যাক্সো স্মিথক্লাইন',
                'category': 'চর্মরোগের ওষুধ',
                'description': 'একজিমা, ডার্মাটাইটিস ও অন্যান্য চর্মরোগের চিকিৎসায়।',
                'price': 45.00,
                'discount_price': 42.00,
                'stock': 100,
                'prescription_required': True,
                'featured': False,
                'generic_name': 'Betamethasone Valerate',
                'dosage_form': 'ক্রিম',
                'strength': '০.১% (১৫ গ্রাম)',
                'manufacturer': 'গ্ল্যাক্সো স্মিথক্লাইন',
                'side_effects': 'চামড়া পাতলা হওয়া, জ্বালাপোড়া হতে পারে।',
                'usage_instructions': 'প্রভাবিত স্থানে দিনে ২ বার পাতলা স্তরে প্রয়োগ করুন।'
            }
        ]

        # Create products
        for prod_data in products_data:
            category = created_categories[prod_data['category']]
            
            # Generate unique SKU and slug
            product_count = Product.objects.count() + 1
            sku = f"MED-{prod_data['generic_name'][:3].upper()}-{product_count:04d}"
            # Create English slug from generic name (clean special characters)
            slug_text = prod_data['generic_name'].lower().replace(' ', '-').replace('+', 'plus').replace('&', 'and').replace('.', '').replace('(', '').replace(')', '')
            slug = f"{slug_text}-{product_count}"
            
            product, created = Product.objects.get_or_create(
                name=prod_data['name'],
                defaults={
                    'sku': sku,
                    'slug': slug,
                    'brand': prod_data['brand'],
                    'category': category,
                    'description': prod_data['description'],
                    'composition': f"{prod_data['generic_name']} - {prod_data['strength']}",
                    'usage_instructions': prod_data['usage_instructions'],
                    'price': prod_data['price'],
                    'discount_percentage': ((prod_data['price'] - prod_data.get('discount_price', prod_data['price'])) / prod_data['price'] * 100) if prod_data.get('discount_price') else 0,
                    'stock_quantity': prod_data['stock'],
                    'prescription_required': prod_data['prescription_required'],
                    'featured': prod_data['featured']
                }
            )
            
            if created:
                self.stdout.write(f"Created product: {product.name}")
            else:
                self.stdout.write(f"Product already exists: {product.name}")

        self.stdout.write(self.style.SUCCESS('Successfully added sample medicine data!'))
        self.stdout.write(self.style.WARNING('Note: Product images need to be added manually to the media folder.'))