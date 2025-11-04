from django.core.management.base import BaseCommand
from products.models import Product, Category


class Command(BaseCommand):
    help = 'সব ঔষধ মুছে ফেলুন (Clear all medicines from database)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--confirm',
            action='store_true',
            help='নিশ্চিত করুন যে আপনি সব ঔষধ মুছে ফেলতে চান',
        )
        parser.add_argument(
            '--keep-categories',
            action='store_true',
            help='ক্যাটেগরিগুলো রেখে দিন',
        )

    def handle(self, *args, **options):
        if not options['confirm']:
            self.stdout.write(
                self.style.WARNING(
                    'সতর্কতা: এই কমান্ড সব ঔষধ মুছে ফেলবে!\n'
                    'নিশ্চিত করতে --confirm ব্যবহার করুন:\n'
                    'python manage.py clear_medicines --confirm'
                )
            )
            return

        # Count existing data
        product_count = Product.objects.count()
        category_count = Category.objects.count()

        self.stdout.write(f'বর্তমানে {product_count} টি ঔষধ এবং {category_count} টি ক্যাটেগরি আছে।')

        # Clear products
        if product_count > 0:
            Product.objects.all().delete()
            self.stdout.write(
                self.style.SUCCESS(f'{product_count} টি ঔষধ সফলভাবে মুছে ফেলা হয়েছে।')
            )
        else:
            self.stdout.write('কোন ঔষধ পাওয়া যায়নি।')

        # Clear categories if not keeping them
        if not options['keep_categories'] and category_count > 0:
            Category.objects.all().delete()
            self.stdout.write(
                self.style.SUCCESS(f'{category_count} টি ক্যাটেগরি সফলভাবে মুছে ফেলা হয়েছে।')
            )
        elif options['keep_categories']:
            self.stdout.write('ক্যাটেগরিগুলো রেখে দেওয়া হয়েছে।')

        self.stdout.write(
            self.style.SUCCESS(
                '\n✅ ডাটাবেস পরিষ্কার সম্পন্ন!'
                '\nএখন আপনি admin panel থেকে নতুন ঔষধ যোগ করতে পারেন।'
            )
        )