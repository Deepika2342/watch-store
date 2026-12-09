from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import transaction
from products.models import Category, Brand, Product, ProductImage


class Command(BaseCommand):
    help = "Seed database with realistic professional Men and Women watches"

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write("Seeding categories and brands...")

        # Categories
        cat_chrono, _ = Category.objects.get_or_create(
            name="Chronograph & Sport",
            defaults={
                "gender_target": "MEN",
                "description": "High-precision timing instruments built for performance, adventure, and motorsport.",
            },
        )
        cat_dress, _ = Category.objects.get_or_create(
            name="Classic Dress",
            defaults={
                "gender_target": "UNISEX",
                "description": "Understated refinement and slim profiles crafted for black-tie galas and boardroom confidence.",
            },
        )
        cat_automatic, _ = Category.objects.get_or_create(
            name="Luxury Automatic",
            defaults={
                "gender_target": "UNISEX",
                "description": "Mechanical marvels powered by kinetic wrist motion, featuring exhibition casebacks.",
            },
        )
        cat_minimal, _ = Category.objects.get_or_create(
            name="Minimalist & Modern",
            defaults={
                "gender_target": "WOMEN",
                "description": "Sleek, uncluttered dials with contemporary architectural lines and elegant proportions.",
            },
        )
        cat_diver, _ = Category.objects.get_or_create(
            name="Dive & Maritime",
            defaults={
                "gender_target": "MEN",
                "description": "Rugged water resistance, unidirectional rotating bezels, and high-luminosity indices.",
            },
        )

        # Brands
        brands_data = [
            ("Rolex", "Switzerland", "Pinnacle of Swiss watchmaking excellence and enduring value.", True),
            ("Omega", "Switzerland", "Master chronometer innovation with storied maritime and space exploration heritage.", True),
            ("Cartier", "France", "Legendary French jeweler and pioneer of shaped wristwatches for modern royalty.", True),
            ("Tissot", "Switzerland", "Innovators by tradition since 1853, delivering authentic Swiss precision.", True),
            ("Seiko", "Japan", "Japanese horological mastery combining artistry, micro-mechanics, and reliability.", True),
            ("TAG Heuer", "Switzerland", "Avant-garde luxury sports chronographs engineered for adrenaline and speed.", True),
            ("Longines", "Switzerland", "Elegance is an attitude; historic winged hourglass Swiss manufacturer.", True),
            ("Fossil", "United States", "Contemporary accessible luxury celebrating classic American vintage design.", False),
        ]

        brand_map = {}
        for name, country, desc, featured in brands_data:
            b, _ = Brand.objects.get_or_create(
                name=name,
                defaults={"country_of_origin": country, "description": desc, "is_featured": featured},
            )
            brand_map[name] = b

        # Watches Data: Men, Women, Unisex
        watches = [
            # 1. Men's Watches
            {
                "title": "Prospex Speedtimer Chronograph",
                "sku": "TC-M-SEIKO-01",
                "brand": brand_map["Seiko"],
                "category": cat_chrono,
                "gender": "MEN",
                "price": Decimal("58000.00"),
                "discount_price": Decimal("52200.00"),
                "stock_quantity": 8,
                "movement_type": "SOLAR",
                "case_material": "316L Stainless Steel",
                "case_diameter_mm": Decimal("39.0"),
                "dial_color": "Panda White & Black",
                "strap_material": "Solid Link Stainless Steel",
                "strap_color": "Brushed Silver",
                "water_resistance_atm": 10,
                "glass_material": "Curved Sapphire with Anti-Reflective Coating",
                "short_description": "Solar-powered chronograph inspired by the historic 1969 Speedtimer with 6-month power reserve.",
                "description": "The Seiko Prospex Speedtimer celebrates precision timekeeping. Powered by light with Caliber V192, featuring a 24-hour subdial, date indicator, and 60-minute chronograph function. The sand-blasted dial delivers crystal-clear legibility under all lighting conditions.",
                "is_featured": True,
                "is_new_arrival": True,
                "image_urls": [
                    "https://images.unsplash.com/photo-1524805444758-089113d48a6d?auto=format&fit=crop&w=1000&q=80",
                    "https://images.unsplash.com/photo-1522335789203-aabd1fc54bc9?auto=format&fit=crop&w=1000&q=80",
                ],
            },
            {
                "title": "PRX Powermatic 80 Steel",
                "sku": "TC-M-TIS-02",
                "brand": brand_map["Tissot"],
                "category": cat_automatic,
                "gender": "MEN",
                "price": Decimal("64500.00"),
                "discount_price": None,
                "stock_quantity": 12,
                "movement_type": "AUTOMATIC",
                "case_material": "316L Stainless Steel",
                "case_diameter_mm": Decimal("40.0"),
                "dial_color": "Sunray Waffle Blue",
                "strap_material": "Integrated Stainless Steel Bracelet",
                "strap_color": "Satin Silver",
                "water_resistance_atm": 10,
                "glass_material": "Scratch-Resistant Sapphire Crystal",
                "short_description": "Retro 1978 design featuring an integrated bracelet and revolutionary 80-hour Nivachron power reserve.",
                "description": "Slim, smooth, and inspired by the 1978 original. The Tissot PRX Powermatic 80 showcases a captivating waffle dial texture, transparent exhibition case back, and anti-magnetic Nivachron balance spring for uncompromising Swiss reliability.",
                "is_featured": True,
                "is_new_arrival": False,
                "image_urls": [
                    "https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=1000&q=80",
                    "https://images.unsplash.com/photo-1547996160-71dfabbce5fa?auto=format&fit=crop&w=1000&q=80",
                ],
            },
            {
                "title": "Seamaster Aqua Terra 150M",
                "sku": "TC-M-OMG-03",
                "brand": brand_map["Omega"],
                "category": cat_diver,
                "gender": "MEN",
                "price": Decimal("485000.00"),
                "discount_price": Decimal("460000.00"),
                "stock_quantity": 3,
                "movement_type": "AUTOMATIC",
                "case_material": "Symmetrical Stainless Steel",
                "case_diameter_mm": Decimal("41.0"),
                "dial_color": "Teak Concept Black",
                "strap_material": "Black Structured Rubber with Grey Stitching",
                "strap_color": "Midnight Black",
                "water_resistance_atm": 15,
                "glass_material": "Domed Scratch-Resistant Sapphire Crystal",
                "short_description": "Superb tribute to Omega's rich maritime heritage with certified Master Chronometer precision.",
                "description": "Certified at the industry's highest standard by METAS, resistant to magnetic fields of up to 15,000 gauss. The dial features a horizontal 'Teak Concept' pattern reminiscent of luxury yacht decks, accented by rhodium-plated hands filled with white Super-LumiNova.",
                "is_featured": True,
                "is_new_arrival": True,
                "image_urls": [
                    "https://images.unsplash.com/photo-1508685096489-7aacd43bd3b1?auto=format&fit=crop&w=1000&q=80",
                    "https://images.unsplash.com/photo-1526045612212-70caf35c14df?auto=format&fit=crop&w=1000&q=80",
                ],
            },
            {
                "title": "Carrera Calibre 5 Automatic",
                "sku": "TC-M-TAG-04",
                "brand": brand_map["TAG Heuer"],
                "category": cat_dress,
                "gender": "MEN",
                "price": Decimal("245000.00"),
                "discount_price": Decimal("225000.00"),
                "stock_quantity": 5,
                "movement_type": "AUTOMATIC",
                "case_material": "Polished & Fine-Brushed Steel",
                "case_diameter_mm": Decimal("39.0"),
                "dial_color": "Anthracite Sunray",
                "strap_material": "Brown Alligator Pattern Calfskin",
                "strap_color": "Cognac Brown",
                "water_resistance_atm": 10,
                "glass_material": "Double Anti-Reflective Sapphire",
                "short_description": "Prestigious motor-racing heritage dressed in pure executive luxury with Calibre 5 movement.",
                "description": "Born on the racetrack, perfected for everyday distinction. Features faceted hands and applied index markers, complemented by a discreet day-date aperture at 3 o'clock and an exhibition case back revealing the oscillating weight.",
                "is_featured": False,
                "is_new_arrival": True,
                "image_urls": [
                    "https://images.unsplash.com/photo-1614164185128-e4ec99c436d7?auto=format&fit=crop&w=1000&q=80",
                ],
            },
            {
                "title": "Master Collection Chrono Moonphase",
                "sku": "TC-M-LNG-05",
                "brand": brand_map["Longines"],
                "category": cat_dress,
                "gender": "MEN",
                "price": Decimal("310000.00"),
                "discount_price": None,
                "stock_quantity": 4,
                "movement_type": "AUTOMATIC",
                "case_material": "316L Stainless Steel",
                "case_diameter_mm": Decimal("40.0"),
                "dial_color": "Silver Barleycorn",
                "strap_material": "Brown Alligator Leather",
                "strap_color": "Dark Brown",
                "water_resistance_atm": 3,
                "glass_material": "Sapphire Crystal",
                "short_description": "Exceptional complications including moonphase display, 24-hour indicator, and blued steel hands.",
                "description": "A crowning achievement in Longines classical horology. Featuring an intricate silver barleycorn guilloché dial, painted Arabic numerals, blued steel leaf hands, and an astronomical moonphase indicator nestled at 6 o'clock.",
                "is_featured": True,
                "is_new_arrival": False,
                "image_urls": [
                    "https://images.unsplash.com/photo-1533139502658-0198f920d8e8?auto=format&fit=crop&w=1000&q=80",
                ],
            },

            # 2. Women's Watches
            {
                "title": "Ballon Bleu De Cartier 33mm",
                "sku": "TC-W-CRT-01",
                "brand": brand_map["Cartier"],
                "category": cat_dress,
                "gender": "WOMEN",
                "price": Decimal("520000.00"),
                "discount_price": Decimal("495000.00"),
                "stock_quantity": 4,
                "movement_type": "AUTOMATIC",
                "case_material": "Polished Stainless Steel & Cabochon",
                "case_diameter_mm": Decimal("33.0"),
                "dial_color": "Silver Guilloché Opaline",
                "strap_material": "Supple Steel Link Bracelet",
                "strap_color": "Mirror Polished Silver",
                "water_resistance_atm": 3,
                "glass_material": "Scratch-Resistant Sapphire",
                "short_description": "Floating like a balloon, blue as the cabochon nestled safely in its winding crown arch.",
                "description": "The Ballon Bleu de Cartier adds a touch of male and female elegance to wrists. The Roman numerals are guided on their path by a deep blue winding crown protected by an arch of precious steel. Features sword-shaped blue steel hands and guilloché silver dial.",
                "is_featured": True,
                "is_new_arrival": True,
                "image_urls": [
                    "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?auto=format&fit=crop&w=1000&q=80",
                    "https://images.unsplash.com/photo-1509042239860-f550ce710b93?auto=format&fit=crop&w=1000&q=80",
                ],
            },
            {
                "title": "Constellation Co-Axial Master 29mm",
                "sku": "TC-W-OMG-02",
                "brand": brand_map["Omega"],
                "category": cat_automatic,
                "gender": "WOMEN",
                "price": Decimal("680000.00"),
                "discount_price": None,
                "stock_quantity": 2,
                "movement_type": "AUTOMATIC",
                "case_material": "Stainless Steel & 18K Sedna Gold",
                "case_diameter_mm": Decimal("29.0"),
                "dial_color": "Mother of Pearl with Diamond Indices",
                "strap_material": "Mono-Rang Bracelet in Steel & Rose Gold",
                "strap_color": "Two-Tone Rose Gold & Steel",
                "water_resistance_atm": 5,
                "glass_material": "Domed Scratch-Resistant Sapphire Crystal",
                "short_description": "Iconic four griffes claws, diamond hour markers, and Sedna gold Roman bezel accents.",
                "description": "Dramatic and enduring design characterized by its famous half-moons, 'claws' on the case and mono-rang bracelet. Featuring a natural white mother-of-pearl dial with diamond hour markers and a date window at the 6 o'clock position.",
                "is_featured": True,
                "is_new_arrival": True,
                "image_urls": [
                    "https://images.unsplash.com/photo-1509042239860-f550ce710b93?auto=format&fit=crop&w=1000&q=80",
                ],
            },
            {
                "title": "Bellissima Small Lady Quartz",
                "sku": "TC-W-TIS-03",
                "brand": brand_map["Tissot"],
                "category": cat_dress,
                "gender": "WOMEN",
                "price": Decimal("38500.00"),
                "discount_price": Decimal("34900.00"),
                "stock_quantity": 10,
                "movement_type": "QUARTZ",
                "case_material": "Rose Gold PVD Coated Steel",
                "case_diameter_mm": Decimal("29.0"),
                "dial_color": "Silver Guilloché Center",
                "strap_material": "5-Link Polished Rose Gold Bracelet",
                "strap_color": "Warm Rose Gold",
                "water_resistance_atm": 5,
                "glass_material": "Domed Scratch-Resistant Sapphire Crystal",
                "short_description": "Delicate and timeless feminine beauty designed for magical evenings and daily grace.",
                "description": "The Tissot Bellissima has been designed for modern woman looking for high-class charm. Featuring an engraved rosette at the center of the dial, black Roman numerals, and a ceramic cabochon on the crown.",
                "is_featured": True,
                "is_new_arrival": False,
                "image_urls": [
                    "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?auto=format&fit=crop&w=1000&q=80",
                ],
            },
            {
                "title": "Presage Cocktail Time 'Pink Lady'",
                "sku": "TC-W-SEI-04",
                "brand": brand_map["Seiko"],
                "category": cat_automatic,
                "gender": "WOMEN",
                "price": Decimal("44000.00"),
                "discount_price": None,
                "stock_quantity": 7,
                "movement_type": "AUTOMATIC",
                "case_material": "316L Stainless Steel",
                "case_diameter_mm": Decimal("33.8"),
                "dial_color": "Shimmering Cocktail Pink Sunburst",
                "strap_material": "Glossy Calfskin Leather with Deployment Clasp",
                "strap_color": "Burgundy Rose",
                "water_resistance_atm": 5,
                "glass_material": "Box-Shaped Hardlex Crystal",
                "short_description": "Inspired by Tokyo glamour bars with radiant multi-layered textured sunburst dial.",
                "description": "The dial of this timepiece captures the shimmering pink hues of the classic Pink Lady cocktail. Seven layers of gloss finish and intricate sunburst textures give unprecedented depth, powered by Seiko's trusted 4R35 automatic caliber.",
                "is_featured": False,
                "is_new_arrival": True,
                "image_urls": [
                    "https://images.unsplash.com/photo-1522335789203-aabd1fc54bc9?auto=format&fit=crop&w=1000&q=80",
                ],
            },
            {
                "title": "Jacqueline Minimalist Slim Rose",
                "sku": "TC-W-FOS-05",
                "brand": brand_map["Fossil"],
                "category": cat_minimal,
                "gender": "WOMEN",
                "price": Decimal("11995.00"),
                "discount_price": Decimal("9995.00"),
                "stock_quantity": 15,
                "movement_type": "QUARTZ",
                "case_material": "Rose Gold-Tone Stainless Steel",
                "case_diameter_mm": Decimal("36.0"),
                "dial_color": "Sunray Satin Blush",
                "strap_material": "Milanese Stainless Steel Mesh",
                "strap_color": "Rose Gold",
                "water_resistance_atm": 3,
                "glass_material": "Hardened Mineral Crystal",
                "short_description": "Ultra-slim silhouette paired with fluid Milanese mesh for effortless casual luxury.",
                "description": "Artful construction and feminine glamour. The Jacqueline watch features a refined 36mm casing with an ultra-slim 7mm profile, gliding comfortably under cuffs and sparkling softly with delicate roman numeral accents.",
                "is_featured": False,
                "is_new_arrival": False,
                "image_urls": [
                    "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?auto=format&fit=crop&w=1000&q=80",
                ],
            },

            # 3. Unisex / Horology Icons
            {
                "title": "Seiko 5 Sports Field Automatic",
                "sku": "TC-U-SEI-06",
                "brand": brand_map["Seiko"],
                "category": cat_automatic,
                "gender": "UNISEX",
                "price": Decimal("26500.00"),
                "discount_price": Decimal("23850.00"),
                "stock_quantity": 14,
                "movement_type": "AUTOMATIC",
                "case_material": "Matte Bead-Blasted Steel",
                "case_diameter_mm": Decimal("36.4"),
                "dial_color": "Matte Military Black",
                "strap_material": "Ballistic Nylon NATO Strap",
                "strap_color": "Desert Sand",
                "water_resistance_atm": 10,
                "glass_material": "Curved Hardlex",
                "short_description": "Perfect 36mm mid-size field watch with day-date complication and 100m water resistance.",
                "description": "An adventurous mechanical watch for anyone who values endurance and unpretentious style. Features 24 jewels, manual winding capability, LumiBrite on hands and indexes, and a comfortable NATO strap.",
                "is_featured": True,
                "is_new_arrival": False,
                "image_urls": [
                    "https://images.unsplash.com/photo-1524805444758-089113d48a6d?auto=format&fit=crop&w=1000&q=80",
                ],
            },
        ]

        count = 0
        for data in watches:
            image_urls = data.pop("image_urls", [])
            product, created = Product.objects.get_or_create(
                sku=data["sku"],
                defaults=data,
            )
            if created or not product.images.exists():
                for idx, url in enumerate(image_urls):
                    ProductImage.objects.create(
                        product=product,
                        image_url=url,
                        is_primary=(idx == 0),
                        display_order=idx,
                    )
            count += 1

        self.stdout.write(self.style.SUCCESS(f"Successfully seeded {count} watches across Men, Women, and Unisex!"))

