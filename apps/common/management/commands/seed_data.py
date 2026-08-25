"""
Management command to seed the database with demo data.

Usage: python manage.py seed_data
"""

from decimal import Decimal

from django.core.management.base import BaseCommand

from apps.accounts.models import User, UserRole
from apps.categories.models import Category
from apps.providers.models import ProviderProfile
from apps.services.models import PriceType, Service


class Command(BaseCommand):
    help = 'Seed the database with demo categories, providers, and services.'

    def handle(self, *args, **options):
        self.stdout.write('Seeding database...\n')

        # --- Categories ---
        categories_data = [
            {'name': 'IT xizmatlari', 'slug': 'it-xizmatlari', 'description': 'Kompyuter, dasturlash, tarmoq xizmatlari', 'icon': 'laptop'},
            {'name': "Ta'mirlash", 'slug': 'tamirlash', 'description': "Uy-joy, texnika ta'mirlash xizmatlari", 'icon': 'wrench'},
            {'name': "Ta'lim", 'slug': 'talim', 'description': "Repetitorlik, kurs, ta'lim xizmatlari", 'icon': 'book'},
            {'name': "Go'zallik", 'slug': 'gozallik', 'description': "Sartaroshlik, makiyaj, spa xizmatlari", 'icon': 'scissors'},
            {'name': 'Tozalash', 'slug': 'tozalash', 'description': 'Uy va ofis tozalash xizmatlari', 'icon': 'broom'},
            {'name': 'Transport', 'slug': 'transport', 'description': "Yuk tashish, ko'chirish xizmatlari", 'icon': 'truck'},
            {'name': 'Dizayn', 'slug': 'dizayn', 'description': 'Grafik dizayn, web dizayn xizmatlari', 'icon': 'palette'},
            {'name': 'Foto va video', 'slug': 'foto-va-video', 'description': "Foto va video suratga olish xizmatlari", 'icon': 'camera'},
            {'name': 'Uy xizmatlari', 'slug': 'uy-xizmatlari', 'description': 'Santexnik, elektrik, usta xizmatlari', 'icon': 'home'},
            {'name': 'Biznes xizmatlari', 'slug': 'biznes-xizmatlari', 'description': "Buxgalteriya, yuridik, marketing xizmatlari", 'icon': 'briefcase'},
        ]

        categories = {}
        for cat_data in categories_data:
            cat, created = Category.objects.get_or_create(
                slug=cat_data['slug'],
                defaults=cat_data,
            )
            categories[cat.slug] = cat
            status = 'Created' if created else 'Exists'
            self.stdout.write(f'  Category: {cat.name} — {status}')

        # --- Demo Providers ---
        providers_data = [
            {
                'email': 'provider1@demo.com',
                'first_name': 'Aziz',
                'last_name': 'Karimov',
                'phone_number': '+998901234567',
                'profile': {
                    'business_name': 'AzizTech Solutions',
                    'bio': "10 yillik tajribaga ega IT mutaxassisi. Windows, Linux, tarmoq sozlash.",
                    'city': 'Toshkent',
                    'experience_years': 10,
                },
            },
            {
                'email': 'provider2@demo.com',
                'first_name': 'Malika',
                'last_name': 'Rahimova',
                'phone_number': '+998901234568',
                'profile': {
                    'business_name': 'Malika Design Studio',
                    'bio': "Professional grafik dizayner. Logo, branding, web dizayn.",
                    'city': 'Toshkent',
                    'experience_years': 5,
                },
            },
            {
                'email': 'provider3@demo.com',
                'first_name': 'Bobur',
                'last_name': 'Aliyev',
                'phone_number': '+998901234569',
                'profile': {
                    'business_name': 'Bobur Repair Master',
                    'bio': "Uy-joy ta'mirlash, santexnik va elektrik ishlari bo'yicha usta.",
                    'city': 'Samarqand',
                    'experience_years': 8,
                },
            },
        ]

        provider_profiles = []
        for prov_data in providers_data:
            profile_data = prov_data.pop('profile')
            user, created = User.objects.get_or_create(
                email=prov_data['email'],
                defaults={**prov_data, 'role': UserRole.PROVIDER},
            )
            if created:
                user.set_password('Demo12345!')
                user.save()
                self.stdout.write(f'  Provider: {user.full_name} — Created')
            else:
                self.stdout.write(f'  Provider: {user.full_name} — Exists')

            profile, _ = ProviderProfile.objects.get_or_create(user=user)
            for key, value in profile_data.items():
                setattr(profile, key, value)
            profile.save()
            provider_profiles.append(profile)

        # --- Demo Customer ---
        customer, created = User.objects.get_or_create(
            email='customer@demo.com',
            defaults={
                'first_name': 'Jasur',
                'last_name': 'Toshmatov',
                'phone_number': '+998901234570',
                'role': UserRole.CUSTOMER,
            },
        )
        if created:
            customer.set_password('Demo12345!')
            customer.save()
            self.stdout.write(f'  Customer: {customer.full_name} — Created')
        else:
            self.stdout.write(f'  Customer: {customer.full_name} — Exists')

        # --- Demo Services ---
        services_data = [
            {
                'provider': provider_profiles[0],
                'category': categories['it-xizmatlari'],
                'title': "Kompyuter Windows o'rnatish",
                'description': "Windows 10/11 o'rnatish, drayverlar, zarur dasturlar. Uyga chaqirish mumkin.",
                'price': Decimal('150000'),
                'price_type': PriceType.FIXED,
                'location': 'Toshkent',
            },
            {
                'provider': provider_profiles[0],
                'category': categories['it-xizmatlari'],
                'title': 'Kompyuter ta\'mirlash va tezlashtirish',
                'description': "Kompyuter sekinlashgan? Viruslardan tozalash, SSD o'rnatish, RAM qo'shish.",
                'price': Decimal('200000'),
                'price_type': PriceType.FROM,
                'location': 'Toshkent',
            },
            {
                'provider': provider_profiles[1],
                'category': categories['dizayn'],
                'title': 'Logo dizayn',
                'description': "Professional logo dizayn. 3 ta variant, cheksiz tuzatish.",
                'price': Decimal('500000'),
                'price_type': PriceType.FIXED,
                'location': 'Online',
            },
            {
                'provider': provider_profiles[1],
                'category': categories['dizayn'],
                'title': 'SMM dizayn — Instagram post',
                'description': "Instagram uchun professional postlar. Oylik paket mavjud.",
                'price': Decimal('50000'),
                'price_type': PriceType.FROM,
                'location': 'Online',
            },
            {
                'provider': provider_profiles[2],
                'category': categories['uy-xizmatlari'],
                'title': 'Santexnik xizmati',
                'description': "Kran, truba, kanalizatsiya ta'mirlash. Tezkor chaqirish.",
                'price': Decimal('100000'),
                'price_type': PriceType.FROM,
                'location': 'Samarqand',
            },
            {
                'provider': provider_profiles[2],
                'category': categories['tamirlash'],
                'title': 'Elektrik ishlari',
                'description': "Rozetka, vikluchatel o'rnatish, simlarni almashtirish.",
                'price': Decimal('80000'),
                'price_type': PriceType.NEGOTIABLE,
                'location': 'Samarqand',
            },
        ]

        for svc_data in services_data:
            svc, created = Service.objects.get_or_create(
                provider=svc_data['provider'],
                title=svc_data['title'],
                defaults=svc_data,
            )
            status = 'Created' if created else 'Exists'
            self.stdout.write(f'  Service: {svc.title} — {status}')

        self.stdout.write(self.style.SUCCESS(
            '\nSeed data created successfully!\n'
            '\nDemo accounts:\n'
            '  Customer: customer@demo.com / Demo12345!\n'
            '  Provider: provider1@demo.com / Demo12345!\n'
            '  Provider: provider2@demo.com / Demo12345!\n'
            '  Provider: provider3@demo.com / Demo12345!\n'
        ))
