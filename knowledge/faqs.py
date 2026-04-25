# knowledge/faqs.py
#
# Q&A pairs embedded into ChromaDB for semantic retrieval.
# These match vague, intent-driven queries ("best plant for X") better than
# structured Firestore queries can.
#
# Add more FAQs here as you discover common customer questions.

FAQS = [
    {
        "question": "What plant is good for someone who always forgets to water?",
        "answer": (
            "Great low-maintenance picks for forgetful owners: "
            "ZZ Plant (stores water in rhizomes, water every 3-4 weeks), "
            "Jade Plant (stores water in leaves, water every 2-3 weeks), "
            "Snake Plant (tolerates drought for weeks — nearly impossible to kill), "
            "Pothos (very forgiving, droops visibly to signal thirst so you know when to water). "
            "All four are available at BotaniCart and perfect for busy lifestyles or beginners."
        ),
        "tags": ["beginner", "low-maintenance", "forgetful", "drought-tolerant"],
    },
    {
        "question": "What plants are safe if I have cats or dogs?",
        "answer": (
            "Pet-safe options include: Spider Plant (fully safe for cats and dogs), "
            "Boston Fern, Calathea, Marigolds (for outdoor use), and Jade Plant. "
            "AVOID these toxic plants: Lilies (extremely toxic to cats — even pollen is lethal), "
            "Pothos (toxic if ingested), Monstera (can cause mouth irritation), "
            "Peace Lily (toxic to both cats and dogs), and Sago Palm (highly toxic). "
            "Always verify toxicity before purchasing if pet safety is your priority. "
            "Use our pet_safe_plant_search tool for a filtered list of non-toxic options."
        ),
        "tags": ["pet-safe", "cats", "dogs", "toxic", "non-toxic"],
    },
    {
        "question": "I have a small flat in Chennai with limited sunlight. What plants work?",
        "answer": (
            "For low-light Indian apartments in Chennai: "
            "Pothos thrives in indirect light and handles the humidity well. "
            "Peace Lily tolerates shade and produces beautiful white flowers indoors. "
            "ZZ Plant and Snake Plant are among the most forgiving of dim conditions and "
            "are very well suited to Chennai's warm, humid climate. "
            "Cast Iron Plant (Aspidistra) is virtually indestructible in shaded interiors. "
            "Avoid succulents — they need more direct sun than most Chennai flats can provide. "
            "The ZZ Plant and Snake Plant are the safest bets for very dark corners."
        ),
        "tags": ["low-light", "india", "chennai", "apartment", "indoor", "humidity"],
    },
    {
        "question": "What is a good gift plant for a complete beginner?",
        "answer": (
            "Top gifting picks for beginners: "
            "Pilea Peperomioides (trendy, hardy, propagates easily — fun to share), "
            "Jade Plant (symbol of prosperity and good luck, very forgiving of neglect), "
            "Air Plant / Tillandsia (no soil needed, mist weekly, minimal care — great conversation starter), "
            "Pothos (nearly impossible to kill, grows fast so the recipient sees quick reward). "
            "Pair any of these with a ceramic or terracotta pot from BotaniCart for a "
            "complete, beautiful, ready-to-display gift."
        ),
        "tags": ["gift", "beginner", "easy", "gifting"],
    },
    {
        "question": "Why are my plant's leaves turning yellow?",
        "answer": (
            "Yellow leaves have five main causes: "
            "1. Overwatering (most common in India) — soggy soil, mushy stem base, fungus gnats. "
            "Fix: let soil dry out completely, check roots for rot, reduce watering frequency. "
            "2. Underwatering — dry, crispy yellow edges. Fix: water thoroughly until drains from holes. "
            "3. Too little light — pale, uniform yellowing often with leggy growth. "
            "Fix: move to a brighter spot with indirect light. "
            "4. Nutrient deficiency — use a balanced liquid fertilizer every 4 weeks during growing season. "
            "5. Natural aging — lower leaves yellowing is completely normal; remove them cleanly. "
            "In India's climate, overwatering is the culprit in 70% of cases — Indian soil retains "
            "more moisture than Western care guides assume, especially during monsoon season."
        ),
        "tags": ["troubleshooting", "yellow-leaves", "overwatering", "care"],
    },
    {
        "question": "What plants are good for an office with no natural light?",
        "answer": (
            "For offices relying entirely on fluorescent or LED lighting: "
            "ZZ Plant (thrives under artificial light, water every 2-3 weeks, nearly indestructible), "
            "Pothos (grows well under office lighting, cascades attractively off shelves), "
            "Snake Plant (tolerates very low light, upright form suits office aesthetics), "
            "Peace Lily (one of the best low-light performers, produces white flowers), "
            "Cast Iron Plant (Aspidistra — virtually indestructible in dim conditions). "
            "Avoid flowering plants and succulents in offices — they need more light than "
            "artificial sources typically provide."
        ),
        "tags": ["office", "low-light", "artificial-light", "no-window", "indoor"],
    },
    {
        "question": "How do I care for a Monstera plant?",
        "answer": (
            "Monstera Deliciosa complete care guide: "
            "Light: bright indirect light is ideal; avoid harsh direct sun which scorches leaves. "
            "Watering: every 1-2 weeks — let the top 2 inches of soil dry between waterings. "
            "Reduce watering significantly in winter and during Chennai's monsoon (October-December). "
            "Humidity: Monstera loves humidity — mist weekly, use a pebble tray with water, or place "
            "near other plants to increase local humidity. "
            "Soil: well-draining mix — potting soil with 20-30% perlite works well. "
            "Fertilizer: balanced liquid fertilizer monthly during spring and summer growing season. "
            "Support: use a moss pole as the plant grows taller — this promotes larger leaves with "
            "more fenestrations (the characteristic splits). "
            "Toxicity: toxic to cats and dogs if ingested. "
            "Chennai climate note: grows vigorously year-round in Chennai's warmth; "
            "watch for overwatering during monsoon as roots can rot in waterlogged soil."
        ),
        "tags": ["monstera", "care", "tropical", "watering", "humidity"],
    },
    {
        "question": "What plants grow well on a balcony in India during summer?",
        "answer": (
            "For Indian balconies during the hot summer months: "
            "Outdoor flowering: Marigolds (heat-tolerant, colorful, naturally repel mosquitoes), "
            "Portulaca (succulent-like, thrives in full blazing sun, self-seeds freely), "
            "Hibiscus (classic Indian balcony plant, large colorful flowers, handles heat well). "
            "Useful plants near balcony: Aloe Vera (medicinal, very heat-tolerant, minimal water), "
            "Snake Plant (tolerates direct morning sun, minimal care). "
            "Watering tip: during Chennai and Bengaluru summers above 35°C, "
            "water daily in the early morning before 8am. "
            "Avoid placing sensitive tropical plants in west-facing direct afternoon sun — "
            "the heat during 2pm-5pm can scorch leaves irreversibly."
        ),
        "tags": ["balcony", "india", "summer", "outdoor", "heat-tolerant"],
    },
    {
        "question": "What is the best pot material for plants — ceramic, terracotta, or plastic?",
        "answer": (
            "Pot material significantly affects how often you need to water: "
            "Terracotta: porous and breathable — moisture evaporates through the walls, so soil dries "
            "faster. Best for succulents, cacti, snake plants, and any plant prone to overwatering. "
            "Recommended for India's humid climate where overwatering is the most common mistake. "
            "Ceramic (glazed): retains moisture longer since the glaze seals the pores. "
            "Good for ferns, peace lilies, and moisture-loving tropical plants. "
            "Plastic: retains moisture the longest — good for plants that like consistently moist soil "
            "or for fast-growing plants that need frequent repotting. "
            "Universal rule in India: always use pots with drainage holes. "
            "Without drainage holes, roots sit in water and rot — no pot material can compensate for this."
        ),
        "tags": ["pots", "terracotta", "ceramic", "plastic", "planters", "drainage"],
    },
    {
        "question": "How do I get rid of fungus gnats in my plant soil?",
        "answer": (
            "Fungus gnats breed in consistently moist topsoil — the larvae feed on organic matter and "
            "roots. A five-step treatment protocol: "
            "1. Dry out the soil — let the top 2 inches dry completely between waterings. "
            "Gnats cannot complete their life cycle in dry soil. "
            "2. Top-dress with coarse sand or fine gravel — creates a dry barrier that prevents "
            "adult gnats from laying eggs in the soil. "
            "3. Yellow sticky traps — place near plants to catch adult gnats. "
            "4. Neem oil drench — dilute neem oil in water (2ml/litre) with a drop of dish soap, "
            "water the soil thoroughly. Repeat weekly for 3-4 weeks. "
            "5. Bottom watering — water plants from the saucer so topsoil stays dry. "
            "Prevention: never let plants sit in water, ensure good drainage, and avoid over-potting "
            "in containers that are too large for the root system."
        ),
        "tags": ["pests", "fungus-gnats", "troubleshooting", "care", "soil"],
    },
]
