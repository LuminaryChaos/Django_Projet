from django.core.management.base import BaseCommand
from rooms.models import Room, Amenity, RoomAddOn


class Command(BaseCommand):
    help = 'Seed the database with demo rooms, amenities, and add-ons'

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE('Seeding demo data...'))

        # ── Amenities ────────────────────────────────────────
        amenities_data = [
            ('Free WiFi', 'fas fa-wifi'),
            ('Swimming Pool', 'fas fa-swimming-pool'),
            ('Gym & Fitness', 'fas fa-dumbbell'),
            ('Air Conditioning', 'fas fa-snowflake'),
            ('Room Service', 'fas fa-concierge-bell'),
            ('Parking', 'fas fa-parking'),
            ('Restaurant', 'fas fa-utensils'),
            ('Sea View', 'fas fa-water'),
            ('Smart TV', 'fas fa-tv'),
            ('Mini Bar', 'fas fa-cocktail'),
            ('Safe Box', 'fas fa-lock'),
            ('Spa', 'fas fa-spa'),
        ]
        amenities = {}
        for name, icon in amenities_data:
            a, _ = Amenity.objects.get_or_create(name=name, defaults={'icon': icon})
            amenities[name] = a
        self.stdout.write(f'  ✔ {len(amenities)} amenities')

        # ── Add-ons ──────────────────────────────────────────
        addons_data = [
            ('Breakfast Package', 'Full American breakfast for all guests', 25.00),
            ('Airport Transfer', 'Round-trip airport shuttle service', 60.00),
            ('Spa & Wellness', 'Access to spa, sauna, and wellness center', 80.00),
            ('Late Check-out', 'Check out until 4 PM instead of 12 PM', 35.00),
            ('Romantic Decoration', 'Rose petals, candles, and champagne on arrival', 120.00),
            ('Baby Cot', 'Comfortable baby cot with bedding', 15.00),
            ('Extra Bed', 'High-quality extra bed for an additional guest', 45.00),
            ('Lunch Package', 'Three-course lunch at the hotel restaurant', 40.00),
        ]
        add_on_objs = {}
        for name, desc, price in addons_data:
            ao, _ = RoomAddOn.objects.get_or_create(
                name=name,
                defaults={'description': desc, 'price': price, 'is_active': True}
            )
            add_on_objs[name] = ao
        self.stdout.write(f'  ✔ {len(add_on_objs)} add-ons')

        # ── Rooms ─────────────────────────────────────────────
        rooms_data = [
            {
                'name': 'Ocean Breeze Suite',
                'room_type': 'suite',
                'description': (
                    'Immerse yourself in luxury with our Ocean Breeze Suite. '
                    'Featuring panoramic sea views, a king-size bed with premium linens, '
                    'a spacious living area, and a private balcony overlooking the azure waters. '
                    'A true sanctuary of elegance and comfort.'
                ),
                'capacity': 2,
                'price_per_night': 350.00,
                'location': 'Beachfront Wing, Floor 8',
                'city': 'Miami',
                'floor': 8,
                'area_sqm': 65,
                'amenities': ['Free WiFi', 'Air Conditioning', 'Room Service', 'Sea View', 'Smart TV', 'Mini Bar', 'Safe Box'],
                'add_ons': ['Breakfast Package', 'Romantic Decoration', 'Late Check-out'],
            },
            {
                'name': 'Executive City Room',
                'room_type': 'deluxe',
                'description': (
                    'A refined urban retreat designed for the modern business traveller. '
                    'Equipped with a dedicated work desk, high-speed WiFi, and stunning city views. '
                    'Features a rain shower en-suite, Nespresso machine, and direct access to our fitness centre.'
                ),
                'capacity': 2,
                'price_per_night': 180.00,
                'location': 'Tower Block, Floor 15',
                'city': 'New York',
                'floor': 15,
                'area_sqm': 38,
                'amenities': ['Free WiFi', 'Gym & Fitness', 'Air Conditioning', 'Room Service', 'Smart TV', 'Safe Box'],
                'add_ons': ['Breakfast Package', 'Airport Transfer', 'Late Check-out'],
            },
            {
                'name': 'Royal Penthouse',
                'room_type': 'penthouse',
                'description': (
                    'The pinnacle of luxury living. Our Royal Penthouse spans the entire top floor '
                    'and boasts a private rooftop terrace with a hot tub, a fully equipped kitchen, '
                    'three elegant bedrooms, a grand piano lounge, and butler service. '
                    'An unrivalled experience reserved for those who demand the very best.'
                ),
                'capacity': 6,
                'price_per_night': 1200.00,
                'location': 'South Tower, Floor 30',
                'city': 'Los Angeles',
                'floor': 30,
                'area_sqm': 220,
                'amenities': ['Free WiFi', 'Swimming Pool', 'Gym & Fitness', 'Air Conditioning', 'Room Service', 'Restaurant', 'Sea View', 'Smart TV', 'Mini Bar', 'Safe Box', 'Spa'],
                'add_ons': ['Breakfast Package', 'Airport Transfer', 'Spa & Wellness', 'Romantic Decoration', 'Late Check-out'],
            },
            {
                'name': 'Garden Villa',
                'room_type': 'villa',
                'description': (
                    'Escape to your own private paradise. This standalone villa is nestled among '
                    'lush tropical gardens and features a private plunge pool, outdoor dining terrace, '
                    'a fully equipped kitchen, and three bedrooms. '
                    'Ideal for families or groups seeking privacy and serenity.'
                ),
                'capacity': 8,
                'price_per_night': 680.00,
                'location': 'Garden Estate',
                'city': 'Orlando',
                'floor': 1,
                'area_sqm': 180,
                'amenities': ['Free WiFi', 'Swimming Pool', 'Air Conditioning', 'Room Service', 'Parking', 'Smart TV', 'Mini Bar'],
                'add_ons': ['Breakfast Package', 'Lunch Package', 'Baby Cot', 'Extra Bed', 'Airport Transfer'],
            },
            {
                'name': 'Classic Standard Room',
                'room_type': 'standard',
                'description': (
                    'Comfortable and thoughtfully designed, our Classic Standard Room offers everything '
                    'you need for a relaxing stay. With a queen-size bed, en-suite bathroom, '
                    'complimentary WiFi, and access to all hotel facilities. Perfect value in a prime location.'
                ),
                'capacity': 2,
                'price_per_night': 95.00,
                'location': 'Main Building, Floor 3',
                'city': 'Chicago',
                'floor': 3,
                'area_sqm': 28,
                'amenities': ['Free WiFi', 'Air Conditioning', 'Smart TV', 'Safe Box'],
                'add_ons': ['Breakfast Package', 'Late Check-out', 'Extra Bed'],
            },
            {
                'name': 'Grand Conference Hall',
                'room_type': 'conference',
                'description': (
                    'A sophisticated and fully equipped conference venue accommodating up to 100 delegates. '
                    'Features state-of-the-art AV equipment, a presentation stage, breakout areas, '
                    'and catering services. Ideal for corporate events, seminars, and product launches.'
                ),
                'capacity': 100,
                'price_per_night': 900.00,
                'location': 'Conference Centre, Ground Floor',
                'city': 'San Francisco',
                'floor': 0,
                'area_sqm': 400,
                'amenities': ['Free WiFi', 'Air Conditioning', 'Restaurant', 'Parking'],
                'add_ons': ['Breakfast Package', 'Lunch Package'],
            },
        ]

        for r in rooms_data:
            if Room.objects.filter(name=r['name']).exists():
                self.stdout.write(f'  – Room "{r["name"]}" already exists, skipping.')
                continue
            room = Room.objects.create(
                name=r['name'],
                room_type=r['room_type'],
                description=r['description'],
                capacity=r['capacity'],
                price_per_night=r['price_per_night'],
                location=r['location'],
                city=r['city'],
                floor=r['floor'],
                area_sqm=r['area_sqm'],
                is_active=True,
            )
            for am_name in r.get('amenities', []):
                if am_name in amenities:
                    room.amenities.add(amenities[am_name])
            for ao_name in r.get('add_ons', []):
                if ao_name in add_on_objs:
                    room.add_ons.add(add_on_objs[ao_name])
            self.stdout.write(f'  ✔ Created room: {room.name}')

        self.stdout.write(self.style.SUCCESS('\n✅ Demo data seeded successfully!'))
        self.stdout.write(self.style.NOTICE(
            '\nNext steps:\n'
            '  1. Add photos via Django Admin at /admin/rooms/roomphoto/\n'
            '  2. Create a superuser: python manage.py createsuperuser\n'
            '  3. Run the server: python manage.py runserver\n'
        ))
