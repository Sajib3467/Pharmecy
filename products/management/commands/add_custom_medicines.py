from django.core.management.base import BaseCommand
from products.models import Product, Category
from decimal import Decimal


class Command(BaseCommand):
    help = 'Add custom medicines to the database'

    def add_arguments(self, parser):
        parser.add_argument(
            '--file',
            type=str,
            help='JSON ফাইল থেকে ঔষধের তথ্য লোড করুন',
        )
        parser.add_argument(
            '--sample',
            action='store_true',
            help='কিছু নমুনা ঔষধ যোগ করুন',
        )

    def handle(self, *args, **options):
        if options['file']:
            self.load_from_file(options['file'])
        elif options['sample']:
            self.add_sample_medicines()
        else:
            self.stdout.write(
                self.style.WARNING(
                    'কোন অপশন নির্বাচন করুন:\n'
                    '--sample : নমুনা ঔষধ যোগ করুন\n'
                    '--file filename.json : JSON ফাইল থেকে লোড করুন'
                )
            )

    def add_sample_medicines(self):
        """Add some basic sample medicines"""
        
        # Create basic categories
        categories_data = [
            {'name': 'ব্যথানাশক', 'slug': 'painkiller', 'icon': 'fas fa-tablets'},
            {'name': 'জ্বরের ঔষধ', 'slug': 'fever-medicine', 'icon': 'fas fa-thermometer-half'},
            {'name': 'ভিটামিন', 'slug': 'vitamin', 'icon': 'fas fa-capsules'},
            {'name': 'এন্টিবায়োটিক', 'slug': 'antibiotic', 'icon': 'fas fa-pills'},
            {'name': 'হজমের ঔষধ', 'slug': 'digestive', 'icon': 'fas fa-stomach'},
        ]

        categories = {}
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                slug=cat_data['slug'],
                defaults={
                    'name': cat_data['name'],
                    'icon': cat_data['icon']
                }
            )
            categories[cat_data['slug']] = category
            if created:
                self.stdout.write(f'✅ ক্যাটেগরি তৈরি: {category.name}')

        # Sample medicines
        medicines_data = [
            {
                'name': 'নাপা ৫০০ মিগ্রা',
                'category': 'painkiller',
                'brand': 'স্কয়ার ফার্মাসিউটিক্যালস',
                'price': Decimal('3.00'),
                'stock_quantity': 100,
                'description': 'ব্যথা ও জ্বরের জন্য কার্যকর ঔষধ',
                'composition': 'প্যারাসিটামল ৫০০ মিগ্রা',
                'usage_instructions': 'দিনে ৩ বার ১টি করে খাবার পর সেবন করুন',
                'prescription_required': False,
            },
            {
                'name': 'অ্যাসিডিন ২০ মিগ্রা',
                'category': 'digestive',
                'brand': 'স্কয়ার ফার্মাসিউটিক্যালস',
                'price': Decimal('5.00'),
                'stock_quantity': 50,
                'description': 'গ্যাস ও অম্বলের জন্য',
                'composition': 'অমিপ্রাজল ২০ মিগ্রা',
                'usage_instructions': 'দিনে ১ বার খালি পেটে সেবন করুন',
                'prescription_required': True,
            },
            {
                'name': 'ভিটা সি প্লাস',
                'category': 'vitamin',
                'brand': 'বেক্সিমকো ফার্মা',
                'price': Decimal('120.00'),
                'stock_quantity': 30,
                'description': 'ভিটামিন সি সাপ্লিমেন্ট',
                'composition': 'ভিটামিন সি ৫০০ মিগ্রা + জিংক',
                'usage_instructions': 'দিনে ১টি খাবার পর সেবন করুন',
                'prescription_required': False,
            },
        ]

        created_count = 0
        for med_data in medicines_data:
            try:
                category = categories[med_data['category']]
                # Generate unique slug from name
                from django.utils.text import slugify
                import uuid
                base_slug = slugify(med_data['name'])
                slug = f"{base_slug}-{str(uuid.uuid4())[:8]}"
                
                # Generate unique SKU
                sku = f"MED-{str(uuid.uuid4())[:8].upper()}"
                
                medicine, created = Product.objects.get_or_create(
                    slug=slug,
                    defaults={
                        'name': med_data['name'],
                        'sku': sku,
                        'category': category,
                        'brand': med_data['brand'],
                        'price': med_data['price'],
                        'stock_quantity': med_data['stock_quantity'],
                        'description': med_data['description'],
                        'composition': med_data['composition'],
                        'usage_instructions': med_data['usage_instructions'],
                        'prescription_required': med_data['prescription_required'],
                        'status': 'active',
                        'featured': False,
                    }
                )
                if created:
                    created_count += 1
                    self.stdout.write(f'✅ ঔষধ যোগ করা হয়েছে: {medicine.name}')
                else:
                    self.stdout.write(f'⚠️  ইতিমধ্যে আছে: {medicine.name}')
            except Exception as e:
                self.stdout.write(f'❌ Error adding {med_data["name"]}: {e}')

        self.stdout.write(
            self.style.SUCCESS(
                f'\n🎉 সফলভাবে {created_count} টি নমুনা ঔষধ যোগ করা হয়েছে!'
                f'\nএখন admin panel এ গিয়ে এগুলো সম্পাদনা করুন অথবা নতুন ঔষধ যোগ করুন।'
            )
        )

    def load_from_file(self, filename):
        """Load medicines from JSON file"""
        try:
            import json
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Process the data
            self.stdout.write(f'JSON ফাইল থেকে ডেটা লোড করা হচ্ছে: {filename}')
            # TODO: Implement JSON loading logic
            
        except FileNotFoundError:
            self.stdout.write(
                self.style.ERROR(f'ফাইল পাওয়া যায়নি: {filename}')
            )
        except json.JSONDecodeError:
            self.stdout.write(
                self.style.ERROR('JSON ফাইল সঠিক নয়')
            )