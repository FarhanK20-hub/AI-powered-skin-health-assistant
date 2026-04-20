"""
DermSight AI — Enhanced Inference Module v3
=============================================
Dermatologist-grade skin analysis with:
- Locally trained CNN (EfficientNet/MobileNet) for 7 image classes
- Robust irrelevant image detection (HSV skin analysis + texture analysis)
- 50+ conditions detected via symptom NLP
- Body-part anatomical priors
- Duration & severity parsing
- Condition-specific care recommendations
- Dermatologist-quality explanations
- Safety disclaimers in every response
"""

import os
import re
import math
import torch
import torch.nn as nn
import torch.nn.functional as F
from torchvision import models, transforms
from PIL import Image, ImageFilter
import numpy as np
import io

MODEL_PATH = os.path.join(os.path.dirname(__file__), "models", "dermsight_model.pth")

DISCLAIMER = (
    "DermSight AI is an AI-powered skin health assistant designed to provide "
    "preliminary insights only. It is NOT a medical diagnosis tool. Results are "
    "AI-generated estimations and should never be treated as definitive medical "
    "advice. Always consult a qualified dermatologist or healthcare professional "
    "for proper diagnosis and treatment."
)

# ── 7 Classes the CNN was trained on ─────────────────────────────────────────

CNN_CLASS_NAMES = [
    "Actinic keratoses",
    "Basal cell carcinoma",
    "Benign keratosis",
    "Dermatofibroma",
    "Melanoma",
    "Melanocytic nevi",
    "Vascular lesions",
]

CNN_CLASS_ICONS = {
    "Actinic keratoses": "⚠️",
    "Basal cell carcinoma": "🔴",
    "Benign keratosis": "🟢",
    "Dermatofibroma": "🟢",
    "Melanoma": "🔴",
    "Melanocytic nevi": "🟡",
    "Vascular lesions": "🟠",
}

CNN_CLASS_DESCRIPTIONS = {
    "Actinic keratoses": (
        "A rough, scaly patch on the skin caused by years of sun exposure. "
        "While not immediately dangerous, it can sometimes develop further if left untreated. "
        "These are considered precancerous lesions and are most common on sun-exposed areas "
        "like the face, ears, forearms, and hands."
    ),
    "Basal cell carcinoma": (
        "The most common type of skin cancer, developing in sun-exposed areas. "
        "It grows slowly and very rarely spreads to distant parts of the body, but it can "
        "cause significant local tissue damage if left untreated. It often appears as a "
        "pearly or waxy bump, or a flat, flesh-colored or brown scar-like lesion."
    ),
    "Benign keratosis": (
        "A harmless, non-cancerous skin growth that often appears as a waxy, "
        "slightly raised spot. Also known as seborrheic keratosis, these are very common, "
        "especially after age 40. They may look concerning but require no treatment."
    ),
    "Dermatofibroma": (
        "A small, firm bump in the skin that is completely harmless. "
        "Usually brownish in color and most common on the legs. It often develops after "
        "minor skin trauma like an insect bite and feels like a small button under the skin."
    ),
    "Melanoma": (
        "A serious form of skin cancer that develops from melanocytes (pigment-producing cells). "
        "It may develop from existing moles or appear as new dark spots. Early detection is "
        "critical for the best outcomes. Use the ABCDE rule: Asymmetry, Border irregularity, "
        "Color variation, Diameter >6mm, and Evolving appearance."
    ),
    "Melanocytic nevi": (
        "A common mole — a small, usually dark spot on the skin made up of "
        "pigment cells (melanocytes). Most people have 10–40 moles. The vast majority are "
        "harmless and do not require treatment, but any mole that changes should be evaluated."
    ),
    "Vascular lesions": (
        "A visible mark caused by blood vessels near the skin surface, such as "
        "cherry angiomas, spider veins, or port-wine stains. Usually harmless but "
        "worth monitoring for any changes in size or appearance."
    ),
}

CNN_RISK_MAP = {
    0: "Medium",   # Actinic keratoses
    1: "High",     # Basal cell carcinoma
    2: "Low",      # Benign keratosis
    3: "Low",      # Dermatofibroma
    4: "High",     # Melanoma
    5: "Low",      # Melanocytic nevi
    6: "Medium",   # Vascular lesions
}

# ── Extended Conditions (50+ symptom-identified, beyond CNN training) ────────

EXTENDED_CONDITIONS = {
    # ── Inflammatory / Autoimmune ─────────────────────────────────────────
    "Eczema (Atopic dermatitis)": {
        "icon": "🟣",
        "risk": "Medium",
        "description": "A chronic inflammatory skin condition causing patches of dry, itchy, red, and cracked skin. It often appears in childhood and can flare up periodically. Common locations include the inner elbows, behind the knees, and the face.",
        "body_parts": ["arms", "legs", "face", "hands", "neck"],
    },
    "Contact dermatitis": {
        "icon": "🟡",
        "risk": "Low",
        "description": "A red, itchy rash caused by direct contact with a substance that irritates your skin or triggers an allergic reaction — such as soaps, cosmetics, jewelry, or plants like poison ivy.",
        "body_parts": ["hands", "face", "arms", "neck"],
    },
    "Psoriasis": {
        "icon": "🔷",
        "risk": "Medium",
        "description": "A chronic autoimmune condition that accelerates skin cell production, causing thick, silvery scales and red, inflamed patches. It commonly affects the elbows, knees, scalp, and lower back.",
        "body_parts": ["elbows", "knees", "scalp", "back", "legs"],
    },
    "Rosacea": {
        "icon": "🔴",
        "risk": "Low",
        "description": "A chronic condition causing persistent redness, visible blood vessels, and sometimes small pus-filled bumps on the face. Triggers include sun, stress, hot drinks, spicy food, and alcohol.",
        "body_parts": ["face", "nose", "cheeks"],
    },
    "Seborrheic dermatitis": {
        "icon": "🟡",
        "risk": "Low",
        "description": "A common condition causing scaly patches, red skin, and persistent dandruff, mainly affecting oily areas like the scalp, face, and chest. It's chronic but manageable.",
        "body_parts": ["scalp", "face", "chest", "ears"],
    },
    "Perioral dermatitis": {
        "icon": "🟡",
        "risk": "Low",
        "description": "A facial rash that forms around the mouth, and sometimes the nose or eyes. It appears as small red bumps or slight scaling and may be triggered by topical steroids or heavy moisturizers.",
        "body_parts": ["face", "mouth"],
    },
    "Lichen planus": {
        "icon": "🟣",
        "risk": "Medium",
        "description": "An inflammatory condition producing purplish, flat-topped, itchy bumps on the skin, and sometimes white lacy patterns in the mouth. It can affect skin, nails, hair, and mucous membranes.",
        "body_parts": ["wrists", "ankles", "mouth", "arms", "legs"],
    },
    "Pityriasis rosea": {
        "icon": "🟡",
        "risk": "Low",
        "description": "A temporary skin condition that starts with a single large 'herald patch' followed by a rash of smaller spots. It usually resolves on its own within 6–8 weeks.",
        "body_parts": ["torso", "back", "chest", "arms"],
    },
    "Granuloma annulare": {
        "icon": "🟢",
        "risk": "Low",
        "description": "A benign skin condition characterized by ring-shaped bumps, usually on hands and feet. The cause is unknown but it's not contagious and often resolves without treatment.",
        "body_parts": ["hands", "feet", "arms", "legs"],
    },

    # ── Acne & Related ────────────────────────────────────────────────────
    "Acne vulgaris": {
        "icon": "🔵",
        "risk": "Low",
        "description": "A very common skin condition caused by blocked hair follicles and overactive oil glands. It produces blackheads, whiteheads, pimples, and sometimes deeper cysts. Most common in teens and young adults.",
        "body_parts": ["face", "back", "chest", "shoulders"],
    },
    "Cystic acne": {
        "icon": "🔵",
        "risk": "Medium",
        "description": "A severe form of acne that produces deep, painful, inflamed cysts beneath the skin. It can cause significant scarring and often requires professional treatment.",
        "body_parts": ["face", "back", "chest", "jawline"],
    },
    "Folliculitis": {
        "icon": "🟡",
        "risk": "Low",
        "description": "An infection of the hair follicles causing clusters of small red bumps, often with white tips. Can be caused by bacteria, fungus, or irritation from shaving or tight clothing.",
        "body_parts": ["face", "scalp", "legs", "arms", "groin", "buttocks"],
    },

    # ── Allergic Reactions ────────────────────────────────────────────────
    "Hives (Urticaria)": {
        "icon": "🟠",
        "risk": "Medium",
        "description": "Raised, itchy welts on the skin triggered by allergic reactions, stress, infections, or medications. Individual welts usually fade within 24 hours, but new ones may continue appearing.",
        "body_parts": ["torso", "arms", "legs", "face"],
    },
    "Angioedema": {
        "icon": "🔴",
        "risk": "High",
        "description": "Deep swelling beneath the skin, often around the eyes, lips, and throat. It can accompany hives and may be dangerous if it affects breathing. Seek emergency care if throat swelling occurs.",
        "body_parts": ["face", "lips", "eyes", "throat", "hands", "feet"],
    },
    "Drug eruption": {
        "icon": "🔴",
        "risk": "High",
        "description": "A skin reaction triggered by medication. It can range from a mild rash to severe conditions like Stevens-Johnson syndrome. If you recently started a new medication, report this to your doctor immediately.",
        "body_parts": ["torso", "arms", "legs", "face"],
    },

    # ── Infections — Bacterial ────────────────────────────────────────────
    "Cellulitis": {
        "icon": "🔴",
        "risk": "High",
        "description": "A bacterial skin infection causing an expanding area of redness, swelling, warmth, and pain. It can spread quickly and become dangerous if untreated. Requires antibiotics.",
        "body_parts": ["legs", "arms", "face"],
    },
    "Impetigo": {
        "icon": "🟠",
        "risk": "Medium",
        "description": "A highly contagious bacterial skin infection forming honey-colored, crusty sores. Most common in children but can affect anyone. It spreads through direct contact.",
        "body_parts": ["face", "mouth", "nose", "hands", "arms"],
    },
    "Boil (Furuncle)": {
        "icon": "🟠",
        "risk": "Medium",
        "description": "A painful, pus-filled lump under the skin caused by an infected hair follicle. Small boils may drain on their own, but larger ones may need medical drainage.",
        "body_parts": ["face", "neck", "armpits", "buttocks", "groin", "thighs"],
    },
    "Abscess": {
        "icon": "🔴",
        "risk": "High",
        "description": "A larger, deeper pocket of pus within the skin tissue. It causes significant pain, swelling, and warmth. Most abscesses require professional drainage and antibiotics.",
        "body_parts": ["armpits", "groin", "buttocks", "face"],
    },
    "MRSA skin infection": {
        "icon": "🔴",
        "risk": "High",
        "description": "An antibiotic-resistant bacterial infection that resembles a boil or spider bite. It can spread rapidly and requires specific antibiotics. Seek medical care promptly.",
        "body_parts": ["any"],
    },

    # ── Infections — Fungal ───────────────────────────────────────────────
    "Ringworm (Tinea corporis)": {
        "icon": "🟤",
        "risk": "Low",
        "description": "A common fungal infection that creates a circular, ring-shaped rash with clear center and raised, scaly border. Despite the name, no worm is involved. It's contagious but treatable.",
        "body_parts": ["arms", "legs", "torso", "face"],
    },
    "Athlete's foot (Tinea pedis)": {
        "icon": "🟤",
        "risk": "Low",
        "description": "A fungal infection of the feet causing itching, peeling, and cracking, especially between the toes. Very common and easily treated with antifungal products.",
        "body_parts": ["feet", "toes"],
    },
    "Jock itch (Tinea cruris)": {
        "icon": "🟤",
        "risk": "Low",
        "description": "A fungal infection of the groin area causing a red, itchy rash. Common in athletes and people who sweat heavily. Responds well to antifungal treatment.",
        "body_parts": ["groin", "thighs", "buttocks"],
    },
    "Tinea versicolor": {
        "icon": "🟤",
        "risk": "Low",
        "description": "A fungal infection causing small, discolored patches on the skin that may be lighter or darker than surrounding skin. Common in warm, humid climates.",
        "body_parts": ["back", "chest", "shoulders", "arms"],
    },
    "Onychomycosis (Nail fungus)": {
        "icon": "🟤",
        "risk": "Low",
        "description": "A fungal infection of the nails causing thickening, discoloration, and crumbling of fingernails or toenails. Toenails are more commonly affected. Treatment requires patience.",
        "body_parts": ["nails", "toes", "fingers"],
    },
    "Oral thrush (Candidiasis)": {
        "icon": "🟤",
        "risk": "Low",
        "description": "A fungal infection causing white patches inside the mouth. Can also affect skin folds (intertrigo). More common in immunocompromised individuals.",
        "body_parts": ["mouth", "skin folds"],
    },

    # ── Infections — Viral ───────────────────────────────────────────────
    "Shingles (Herpes zoster)": {
        "icon": "🔴",
        "risk": "High",
        "description": "A painful blistering rash caused by the varicella-zoster virus (the virus that causes chickenpox). It typically appears as a band or stripe on one side of the body. Early treatment within 72 hours reduces complications.",
        "body_parts": ["torso", "face", "back"],
    },
    "Cold sore (Herpes simplex)": {
        "icon": "🟠",
        "risk": "Low",
        "description": "Fluid-filled blisters on or around the lips caused by herpes simplex virus type 1. They are common, recurring, and contagious. They usually heal within 2–4 weeks.",
        "body_parts": ["lips", "mouth", "face"],
    },
    "Warts": {
        "icon": "🟢",
        "risk": "Low",
        "description": "Small, rough, grainy skin growths caused by the human papillomavirus (HPV). Generally harmless and often resolve on their own, though treatment can speed resolution.",
        "body_parts": ["hands", "fingers", "feet", "face"],
    },
    "Molluscum contagiosum": {
        "icon": "🟡",
        "risk": "Low",
        "description": "Small, dome-shaped, pearly bumps caused by a poxvirus. Common in children and immunocompromised adults. They are contagious but self-limiting, typically resolving in 6–12 months.",
        "body_parts": ["torso", "arms", "legs", "face"],
    },
    "Hand-foot-mouth disease": {
        "icon": "🟠",
        "risk": "Medium",
        "description": "A viral illness common in children causing sores in the mouth and a rash on the hands and feet. It's highly contagious but usually mild and resolves within 7–10 days.",
        "body_parts": ["hands", "feet", "mouth"],
    },

    # ── Infections — Parasitic ────────────────────────────────────────────
    "Scabies": {
        "icon": "🟠",
        "risk": "Medium",
        "description": "A skin infestation by microscopic mites that burrow into the upper layer of skin, causing intense itching especially at night. It spreads through prolonged skin contact and requires prescription treatment.",
        "body_parts": ["hands", "wrists", "fingers", "elbows", "armpits", "groin"],
    },

    # ── Pigment Disorders ─────────────────────────────────────────────────
    "Vitiligo": {
        "icon": "⬜",
        "risk": "Low",
        "description": "An autoimmune condition where melanocytes are destroyed, creating smooth white patches on the skin. It's not harmful or contagious but can be emotionally impactful.",
        "body_parts": ["face", "hands", "arms", "feet"],
    },
    "Melasma": {
        "icon": "🟤",
        "risk": "Low",
        "description": "Brown or grayish-brown patches, typically on the face, caused by hormonal changes and sun exposure. Very common during pregnancy ('mask of pregnancy') and with oral contraceptive use.",
        "body_parts": ["face", "cheeks", "forehead", "nose"],
    },
    "Post-inflammatory hyperpigmentation": {
        "icon": "🟤",
        "risk": "Low",
        "description": "Dark spots left behind after skin inflammation (acne, eczema, injury). Not harmful and fades over time, but sun protection helps prevent worsening.",
        "body_parts": ["face", "arms", "legs", "back"],
    },

    # ── Growths & Lumps ───────────────────────────────────────────────────
    "Skin tag (Acrochordon)": {
        "icon": "🟢",
        "risk": "Low",
        "description": "A small, soft, flesh-colored growth that hangs from the skin by a thin stalk. Very common in areas of friction like the neck, armpits, and groin. Completely harmless.",
        "body_parts": ["neck", "armpits", "groin", "eyelids"],
    },
    "Lipoma": {
        "icon": "🟢",
        "risk": "Low",
        "description": "A slow-growing, soft, fatty lump between the skin and muscle. Lipomas are benign (non-cancerous), moveable, and usually painless. Removal is optional.",
        "body_parts": ["arms", "torso", "back", "neck", "shoulders"],
    },
    "Keloid": {
        "icon": "🟡",
        "risk": "Low",
        "description": "An overgrowth of scar tissue that extends beyond the original wound. Keloids can be itchy, tender, and cosmetically bothersome. They are more common in people with darker skin tones.",
        "body_parts": ["chest", "shoulders", "ears", "arms"],
    },
    "Sebaceous cyst": {
        "icon": "🟢",
        "risk": "Low",
        "description": "A slow-growing, closed sac beneath the skin filled with keratin. Usually painless unless infected. They can occur anywhere but are most common on the face, neck, and torso.",
        "body_parts": ["face", "neck", "torso", "scalp"],
    },

    # ── Sun Damage & Burns ────────────────────────────────────────────────
    "Sunburn": {
        "icon": "🟠",
        "risk": "Low",
        "description": "Red, painful, inflamed skin resulting from overexposure to ultraviolet radiation. Mild cases peel and heal within days. Severe sunburn with blistering requires medical attention.",
        "body_parts": ["face", "shoulders", "back", "arms", "chest"],
    },

    # ── Insect-Related ────────────────────────────────────────────────────
    "Bug bite reaction": {
        "icon": "🟡",
        "risk": "Low",
        "description": "Red, swollen, itchy bumps caused by insect bites (mosquitoes, fleas, bedbugs, etc.). Most reactions are mild and self-limiting, but monitor for signs of infection or severe allergic response.",
        "body_parts": ["arms", "legs", "face", "ankles", "hands"],
    },
    "Tick bite": {
        "icon": "🟠",
        "risk": "Medium",
        "description": "A bite from a tick that may transmit infections. A bull's-eye shaped rash (erythema migrans) may indicate Lyme disease. Seek medical attention if a rash develops after a known tick bite.",
        "body_parts": ["legs", "groin", "armpits", "scalp", "torso"],
    },

    # ── Hair & Scalp ──────────────────────────────────────────────────────
    "Alopecia areata": {
        "icon": "🟡",
        "risk": "Medium",
        "description": "An autoimmune condition causing sudden, round patches of hair loss on the scalp or body. The hair follicles are not destroyed and hair can regrow, though the course is unpredictable.",
        "body_parts": ["scalp", "beard", "eyebrows"],
    },
    "Scalp psoriasis": {
        "icon": "🔷",
        "risk": "Medium",
        "description": "Psoriasis affecting the scalp, causing red, scaly, itchy patches that may extend beyond the hairline. Often confused with severe dandruff.",
        "body_parts": ["scalp"],
    },

    # ── Pediatric ─────────────────────────────────────────────────────────
    "Diaper rash": {
        "icon": "🟠",
        "risk": "Low",
        "description": "A common form of inflamed skin (dermatitis) in the diaper area of babies. It causes red, tender skin and is usually caused by prolonged exposure to wet or soiled diapers.",
        "body_parts": ["groin", "buttocks"],
    },
    "Cradle cap": {
        "icon": "🟢",
        "risk": "Low",
        "description": "Crusty, oily, scaly patches on a baby's scalp. A form of seborrheic dermatitis, it's very common, harmless, and usually clears on its own within a few months.",
        "body_parts": ["scalp"],
    },
    "Heat rash (Miliaria)": {
        "icon": "🟡",
        "risk": "Low",
        "description": "Small, red, prickly bumps caused by blocked sweat ducts, often during hot and humid weather. It's common in babies and adults in tropical climates. Cool environment resolves it.",
        "body_parts": ["neck", "chest", "groin", "armpits", "back"],
    },

    # ── Chronic / Other ───────────────────────────────────────────────────
    "Hidradenitis suppurativa": {
        "icon": "🔴",
        "risk": "High",
        "description": "A chronic skin condition causing painful lumps under the skin, usually in areas where skin rubs together (armpits, groin). The bumps can break open, drain pus, and cause scarring.",
        "body_parts": ["armpits", "groin", "buttocks", "breasts"],
    },
    "Lupus skin rash": {
        "icon": "🔴",
        "risk": "High",
        "description": "A butterfly-shaped rash across the cheeks and nose, or disc-shaped lesions elsewhere, associated with systemic lupus erythematosus (SLE). This requires medical evaluation.",
        "body_parts": ["face", "cheeks", "nose", "arms"],
    },
    "Dermatomyositis": {
        "icon": "🔴",
        "risk": "High",
        "description": "An inflammatory condition causing a distinctive purplish rash (often on the face, eyelids, knuckles) along with muscle weakness. This is a serious condition requiring medical care.",
        "body_parts": ["face", "eyelids", "hands", "knuckles", "chest"],
    },
}

# ── Symptom Keywords Database ────────────────────────────────────────────────
# Maps keyword stems to (weight, related conditions)

SYMPTOM_DATABASE = {
    # ── High-risk symptoms ────────────────────────────────────────────────
    "bleed": {"weight": 20, "conditions": ["Melanoma", "Basal cell carcinoma"]},
    "rapid growth": {"weight": 20, "conditions": ["Melanoma", "Basal cell carcinoma"]},
    "irregular border": {"weight": 18, "conditions": ["Melanoma"]},
    "asymmetric": {"weight": 18, "conditions": ["Melanoma"]},
    "color change": {"weight": 15, "conditions": ["Melanoma", "Actinic keratoses"]},
    "ulcer": {"weight": 18, "conditions": ["Basal cell carcinoma", "Cellulitis"]},
    "new mole": {"weight": 15, "conditions": ["Melanoma", "Melanocytic nevi"]},
    "changing mole": {"weight": 18, "conditions": ["Melanoma"]},
    "multiple color": {"weight": 15, "conditions": ["Melanoma"]},
    "spreading fast": {"weight": 18, "conditions": ["Cellulitis", "Impetigo"]},
    "fever": {"weight": 15, "conditions": ["Cellulitis", "Shingles (Herpes zoster)", "Abscess"]},
    "swollen lymph": {"weight": 16, "conditions": ["Cellulitis", "Melanoma", "MRSA skin infection"]},
    "won't heal": {"weight": 15, "conditions": ["Basal cell carcinoma", "Melanoma"]},
    "not healing": {"weight": 15, "conditions": ["Basal cell carcinoma", "Melanoma"]},
    "difficulty breathing": {"weight": 25, "conditions": ["Angioedema"]},
    "throat swell": {"weight": 25, "conditions": ["Angioedema"]},
    "new medication": {"weight": 12, "conditions": ["Drug eruption", "Hives (Urticaria)"]},
    "started medicine": {"weight": 12, "conditions": ["Drug eruption"]},
    "butterfly rash": {"weight": 18, "conditions": ["Lupus skin rash"]},

    # ── Moderate symptoms ─────────────────────────────────────────────────
    "itch": {"weight": 8, "conditions": ["Eczema (Atopic dermatitis)", "Contact dermatitis", "Scabies", "Hives (Urticaria)", "Psoriasis"]},
    "scratch": {"weight": 8, "conditions": ["Eczema (Atopic dermatitis)", "Scabies", "Contact dermatitis"]},
    "pain": {"weight": 10, "conditions": ["Shingles (Herpes zoster)", "Cellulitis", "Boil (Furuncle)", "Abscess"]},
    "hurt": {"weight": 10, "conditions": ["Shingles (Herpes zoster)", "Boil (Furuncle)", "Cellulitis"]},
    "sore": {"weight": 10, "conditions": ["Cold sore (Herpes simplex)", "Cellulitis", "Impetigo"]},
    "grow": {"weight": 10, "conditions": ["Warts", "Lipoma", "Skin tag (Acrochordon)"]},
    "spread": {"weight": 8, "conditions": ["Impetigo", "Ringworm (Tinea corporis)", "Scabies"]},
    "flak": {"weight": 6, "conditions": ["Psoriasis", "Seborrheic dermatitis", "Eczema (Atopic dermatitis)"]},
    "crust": {"weight": 8, "conditions": ["Impetigo", "Eczema (Atopic dermatitis)", "Actinic keratoses"]},
    "swell": {"weight": 10, "conditions": ["Cellulitis", "Hives (Urticaria)", "Bug bite reaction", "Angioedema"]},
    "burn": {"weight": 8, "conditions": ["Sunburn", "Contact dermatitis", "Rosacea"]},
    "sting": {"weight": 8, "conditions": ["Contact dermatitis", "Bug bite reaction", "Sunburn"]},
    "scal": {"weight": 6, "conditions": ["Psoriasis", "Actinic keratoses", "Seborrheic dermatitis", "Tinea versicolor"]},
    "red": {"weight": 5, "conditions": ["Rosacea", "Eczema (Atopic dermatitis)", "Contact dermatitis", "Cellulitis"]},
    "rash": {"weight": 6, "conditions": ["Contact dermatitis", "Eczema (Atopic dermatitis)", "Hives (Urticaria)", "Drug eruption", "Pityriasis rosea"]},
    "rais": {"weight": 5, "conditions": ["Warts", "Keloid", "Dermatofibroma"]},
    "tender": {"weight": 8, "conditions": ["Cellulitis", "Boil (Furuncle)", "Folliculitis", "Abscess"]},
    "peel": {"weight": 5, "conditions": ["Sunburn", "Eczema (Atopic dermatitis)", "Athlete's foot (Tinea pedis)"]},
    "dry": {"weight": 5, "conditions": ["Eczema (Atopic dermatitis)", "Psoriasis", "Seborrheic dermatitis"]},
    "rough": {"weight": 5, "conditions": ["Actinic keratoses", "Psoriasis", "Warts"]},
    "bump": {"weight": 5, "conditions": ["Folliculitis", "Warts", "Dermatofibroma", "Bug bite reaction", "Molluscum contagiosum"]},
    "lump": {"weight": 6, "conditions": ["Lipoma", "Boil (Furuncle)", "Keloid", "Sebaceous cyst"]},
    "blister": {"weight": 10, "conditions": ["Shingles (Herpes zoster)", "Contact dermatitis", "Sunburn", "Cold sore (Herpes simplex)", "Hand-foot-mouth disease"]},
    "pus": {"weight": 12, "conditions": ["Folliculitis", "Impetigo", "Boil (Furuncle)", "Abscess"]},
    "discharge": {"weight": 10, "conditions": ["Impetigo", "Cellulitis", "Abscess"]},
    "welt": {"weight": 8, "conditions": ["Hives (Urticaria)", "Bug bite reaction"]},
    "hive": {"weight": 8, "conditions": ["Hives (Urticaria)"]},
    "ring": {"weight": 8, "conditions": ["Ringworm (Tinea corporis)"]},
    "circular": {"weight": 8, "conditions": ["Ringworm (Tinea corporis)", "Granuloma annulare"]},
    "dandruff": {"weight": 5, "conditions": ["Seborrheic dermatitis", "Scalp psoriasis"]},
    "acne": {"weight": 5, "conditions": ["Acne vulgaris"]},
    "pimple": {"weight": 5, "conditions": ["Acne vulgaris", "Folliculitis"]},
    "blackhead": {"weight": 5, "conditions": ["Acne vulgaris"]},
    "whitehead": {"weight": 5, "conditions": ["Acne vulgaris"]},
    "cyst": {"weight": 8, "conditions": ["Cystic acne", "Sebaceous cyst"]},
    "wart": {"weight": 5, "conditions": ["Warts"]},
    "white patch": {"weight": 6, "conditions": ["Vitiligo", "Tinea versicolor"]},
    "discolor": {"weight": 6, "conditions": ["Vitiligo", "Tinea versicolor", "Melanoma", "Melasma"]},
    "pigment": {"weight": 6, "conditions": ["Vitiligo", "Melanoma", "Melanocytic nevi", "Melasma", "Post-inflammatory hyperpigmentation"]},
    "dark spot": {"weight": 8, "conditions": ["Melanoma", "Melanocytic nevi", "Post-inflammatory hyperpigmentation", "Melasma"]},
    "scar": {"weight": 5, "conditions": ["Keloid"]},
    "night itch": {"weight": 10, "conditions": ["Scabies"]},
    "bite": {"weight": 5, "conditions": ["Bug bite reaction", "Scabies", "Tick bite"]},
    "insect": {"weight": 5, "conditions": ["Bug bite reaction"]},
    "tick": {"weight": 8, "conditions": ["Tick bite"]},
    "bull": {"weight": 10, "conditions": ["Tick bite"]},
    "sun": {"weight": 5, "conditions": ["Sunburn", "Actinic keratoses"]},
    "face red": {"weight": 6, "conditions": ["Rosacea"]},
    "flush": {"weight": 6, "conditions": ["Rosacea"]},
    "hot": {"weight": 5, "conditions": ["Cellulitis", "Sunburn"]},
    "warm": {"weight": 5, "conditions": ["Cellulitis", "Abscess"]},
    "numb": {"weight": 8, "conditions": ["Shingles (Herpes zoster)"]},
    "tingle": {"weight": 8, "conditions": ["Shingles (Herpes zoster)", "Cold sore (Herpes simplex)"]},
    "stripe": {"weight": 10, "conditions": ["Shingles (Herpes zoster)"]},
    "one side": {"weight": 8, "conditions": ["Shingles (Herpes zoster)"]},
    "lip": {"weight": 5, "conditions": ["Cold sore (Herpes simplex)"]},
    "tag": {"weight": 3, "conditions": ["Skin tag (Acrochordon)"]},
    "hang": {"weight": 3, "conditions": ["Skin tag (Acrochordon)"]},
    "soft lump": {"weight": 5, "conditions": ["Lipoma"]},
    "fatty": {"weight": 5, "conditions": ["Lipoma"]},
    "mole": {"weight": 5, "conditions": ["Melanocytic nevi", "Melanoma"]},
    "spot": {"weight": 3, "conditions": ["Acne vulgaris", "Melanocytic nevi"]},
    "patch": {"weight": 3, "conditions": ["Eczema (Atopic dermatitis)", "Psoriasis", "Vitiligo", "Pityriasis rosea"]},
    "silver": {"weight": 8, "conditions": ["Psoriasis"]},
    "plaque": {"weight": 8, "conditions": ["Psoriasis"]},
    "crumbl": {"weight": 5, "conditions": ["Onychomycosis (Nail fungus)"]},
    "thick nail": {"weight": 8, "conditions": ["Onychomycosis (Nail fungus)"]},
    "yellow nail": {"weight": 8, "conditions": ["Onychomycosis (Nail fungus)"]},
    "nail": {"weight": 3, "conditions": ["Onychomycosis (Nail fungus)"]},
    "hair loss": {"weight": 8, "conditions": ["Alopecia areata", "Scalp psoriasis"]},
    "bald": {"weight": 8, "conditions": ["Alopecia areata"]},
    "diaper": {"weight": 8, "conditions": ["Diaper rash"]},
    "baby": {"weight": 3, "conditions": ["Diaper rash", "Cradle cap", "Heat rash (Miliaria)"]},
    "child": {"weight": 3, "conditions": ["Impetigo", "Molluscum contagiosum", "Hand-foot-mouth disease"]},
    "heat rash": {"weight": 8, "conditions": ["Heat rash (Miliaria)"]},
    "prickly": {"weight": 5, "conditions": ["Heat rash (Miliaria)"]},
    "sweat": {"weight": 3, "conditions": ["Heat rash (Miliaria)", "Jock itch (Tinea cruris)"]},
    "armpit": {"weight": 5, "conditions": ["Hidradenitis suppurativa", "Folliculitis"]},
    "groin": {"weight": 5, "conditions": ["Jock itch (Tinea cruris)", "Hidradenitis suppurativa"]},
    "pearly": {"weight": 8, "conditions": ["Basal cell carcinoma", "Molluscum contagiosum"]},
    "waxy": {"weight": 6, "conditions": ["Basal cell carcinoma", "Benign keratosis"]},
    "herald": {"weight": 10, "conditions": ["Pityriasis rosea"]},
    "christmas tree": {"weight": 10, "conditions": ["Pityriasis rosea"]},
    "muscle weak": {"weight": 12, "conditions": ["Dermatomyositis"]},
    "purple": {"weight": 6, "conditions": ["Lichen planus", "Dermatomyositis"]},
    "lacy": {"weight": 6, "conditions": ["Lichen planus"]},
    "joint": {"weight": 5, "conditions": ["Psoriasis", "Lupus skin rash"]},
    "fatigue": {"weight": 5, "conditions": ["Lupus skin rash", "Dermatomyositis"]},
}

# ── Body Part Keywords ───────────────────────────────────────────────────────

BODY_PART_KEYWORDS = {
    "face": ["face", "facial", "cheek", "forehead", "chin", "jaw", "temple"],
    "scalp": ["scalp", "head", "hairline"],
    "neck": ["neck"],
    "chest": ["chest", "breast"],
    "back": ["back", "spine", "shoulder blade"],
    "torso": ["torso", "trunk", "stomach", "abdomen", "belly", "side"],
    "arms": ["arm", "forearm", "upper arm", "elbow", "wrist"],
    "hands": ["hand", "palm", "finger", "knuckle", "thumb"],
    "legs": ["leg", "thigh", "calf", "shin", "knee", "ankle"],
    "feet": ["foot", "feet", "toe", "heel", "sole", "arch"],
    "groin": ["groin", "genital", "inner thigh", "pubic"],
    "armpits": ["armpit", "underarm", "axilla"],
    "buttocks": ["buttock", "bottom", "butt", "gluteal"],
    "lips": ["lip", "lips"],
    "ears": ["ear", "ears", "earlobe"],
    "nose": ["nose", "nostril"],
    "eyes": ["eye", "eyelid", "eyebrow"],
    "nails": ["nail", "fingernail", "toenail"],
}

# ── Duration Keywords ────────────────────────────────────────────────────────

DURATION_PATTERNS = [
    (r"just (?:today|now|appeared|noticed|started)", "acute", "Just appeared"),
    (r"(?:few|couple|2|3) (?:hours?|hrs?)", "acute", "A few hours"),
    (r"(?:yesterday|since yesterday|last night|overnight)", "acute", "Since yesterday"),
    (r"(?:few|couple|2|3) days?", "acute", "A few days"),
    (r"(?:a |one |1 )week", "subacute", "About a week"),
    (r"(?:1|2|3|two|three|few|couple)\s*(?:-|to)?\s*(?:2|3|4)?\s*weeks?", "subacute", "1-3 weeks"),
    (r"(?:a |one |1 )month", "subacute", "About a month"),
    (r"(?:2|3|4|5|6|two|three|four|five|six|several)\s*months?", "chronic", "Several months"),
    (r"(?:a |one |1 )year", "chronic", "About a year"),
    (r"(?:years|long time|always had|since childhood|forever|chronic)", "chronic", "Long-standing"),
    (r"(?:comes? and goes?|on and off|recur|keeps? coming back|flare)", "recurrent", "Recurrent/Flaring"),
    (r"(?:worse|worsen|getting bigger|increasing|growing|spreading)", "progressive", "Getting worse"),
]

# ── Severity Modifiers ───────────────────────────────────────────────────────

SEVERITY_MODIFIERS = {
    "high": ["severe", "extreme", "excruciating", "unbearable", "terrible", "worst", "intense", "agonizing", "horrible", "very painful", "really bad"],
    "moderate": ["moderate", "significant", "noticeable", "considerable", "quite", "fairly", "pretty bad"],
    "mild": ["mild", "slight", "minor", "little", "barely", "faint", "subtle", "tiny"],
}

# ── Condition-Specific Care Recommendations ──────────────────────────────────

CONDITION_CARE = {
    "Eczema (Atopic dermatitis)": [
        {"text": "Moisturize frequently with a fragrance-free emollient", "type": "do"},
        {"text": "Take lukewarm (not hot) showers and pat skin dry gently", "type": "do"},
        {"text": "Avoid known triggers: harsh soaps, certain fabrics, stress", "type": "avoid"},
        {"text": "Track flare-ups in a diary to identify your triggers", "type": "monitor"},
    ],
    "Psoriasis": [
        {"text": "Keep skin well-moisturized with thick creams or ointments", "type": "do"},
        {"text": "Brief sun exposure may help — but avoid sunburn", "type": "do"},
        {"text": "Avoid picking or scratching plaques, which can worsen them", "type": "avoid"},
        {"text": "Monitor for joint pain or stiffness (psoriatic arthritis)", "type": "monitor"},
    ],
    "Acne vulgaris": [
        {"text": "Cleanse gently twice daily — over-washing can worsen acne", "type": "do"},
        {"text": "Use non-comedogenic (won't clog pores) moisturizers and sunscreen", "type": "do"},
        {"text": "Do NOT pop, squeeze, or pick at pimples — this causes scarring", "type": "avoid"},
        {"text": "Track whether hormonal changes, diet, or stress affect breakouts", "type": "monitor"},
    ],
    "Ringworm (Tinea corporis)": [
        {"text": "Keep the area clean and dry", "type": "do"},
        {"text": "Avoid sharing towels, bedding, or clothing until resolved", "type": "avoid"},
        {"text": "Monitor for spreading or lack of improvement after 2 weeks", "type": "monitor"},
    ],
    "Hives (Urticaria)": [
        {"text": "Try to identify and avoid the trigger (food, medication, stress)", "type": "do"},
        {"text": "Apply cool compresses to relieve itching", "type": "do"},
        {"text": "Avoid hot showers, tight clothing, and alcohol during flares", "type": "avoid"},
        {"text": "Seek emergency care if you develop throat swelling or difficulty breathing", "type": "monitor"},
    ],
    "Scabies": [
        {"text": "See a doctor for prescription treatment — over-the-counter remedies are insufficient", "type": "do"},
        {"text": "Wash all bedding, clothing, and towels in hot water", "type": "do"},
        {"text": "Avoid close physical contact until treatment is complete", "type": "avoid"},
        {"text": "All household members and close contacts should be treated simultaneously", "type": "do"},
    ],
    "Shingles (Herpes zoster)": [
        {"text": "See a doctor ASAP — antiviral medication works best within 72 hours", "type": "do"},
        {"text": "Keep the rash clean and covered to prevent spreading the virus", "type": "do"},
        {"text": "Avoid contact with pregnant women, newborns, and immunocompromised people", "type": "avoid"},
        {"text": "Monitor for eye involvement if rash is near your face", "type": "monitor"},
    ],
    "Cellulitis": [
        {"text": "Seek medical attention promptly — antibiotics are required", "type": "do"},
        {"text": "Elevate the affected area to reduce swelling", "type": "do"},
        {"text": "Mark the border of the redness with a pen to monitor spreading", "type": "monitor"},
        {"text": "Go to emergency room if red area is spreading rapidly or you develop fever", "type": "monitor"},
    ],
}

# ── Risk-Level Care (fallback when no condition-specific care exists) ────────

CARE_RECOMMENDATIONS = {
    "Low": [
        {"text": "Keep the area clean and moisturized with a gentle, fragrance-free product", "type": "do"},
        {"text": "Apply broad-spectrum sunscreen (SPF 30+) daily to the affected area", "type": "do"},
        {"text": "Take photos weekly to track any changes over time", "type": "monitor"},
        {"text": "Avoid picking, scratching, or applying household remedies", "type": "avoid"},
    ],
    "Medium": [
        {"text": "Schedule a check-up with your dermatologist within 2–4 weeks", "type": "do"},
        {"text": "Document the area with photos weekly to track any changes", "type": "monitor"},
        {"text": "Protect the area from direct sun exposure and irritation", "type": "do"},
        {"text": "Do not apply over-the-counter treatments without medical advice", "type": "avoid"},
        {"text": "Watch for changes in size, shape, color, or texture", "type": "monitor"},
    ],
    "High": [
        {"text": "Book an appointment with a dermatologist as soon as possible", "type": "do"},
        {"text": "Do NOT attempt to self-treat or use home remedies", "type": "avoid"},
        {"text": "Keep the area protected from further irritation", "type": "do"},
        {"text": "Note the approximate timeline of when you first noticed this", "type": "monitor"},
        {"text": "Bring these analysis results to show your doctor for context", "type": "do"},
    ],
}

WHEN_TO_SEE_DOCTOR = {
    "Low": (
        "While this appears to be of low concern, see a dermatologist if you notice "
        "any changes in size, color, shape, or if the area starts itching, "
        "bleeding, or causing discomfort. Annual skin checks are recommended for everyone."
    ),
    "Medium": (
        "We recommend scheduling an appointment with a dermatologist within the next "
        "2–4 weeks. If the area changes rapidly, starts bleeding, or becomes painful "
        "before your appointment, seek care sooner. Many moderate-concern findings "
        "turn out to be benign upon professional evaluation."
    ),
    "High": (
        "We strongly recommend seeing a dermatologist as soon as possible, ideally "
        "within the next few days. Early professional evaluation is important for the "
        "best outcomes. If you cannot see a dermatologist quickly, visit your primary "
        "care physician who can provide an initial assessment and referral."
    ),
}

# ── Irrelevant Image Detection Thresholds ────────────────────────────────────
MIN_CONFIDENCE_THRESHOLD = 0.35    # If best class < 35%, likely irrelevant (random = 14.3%)
MAX_ENTROPY_THRESHOLD = 1.70       # Stricter: ln(7) ≈ 1.946, 1.70 catches uncertain outputs
MIN_SKIN_PIXEL_RATIO = 0.12       # At least 12% skin-colored pixels required
MIN_TEXTURE_VARIANCE = 50.0        # Laplacian variance threshold for texture detection
RELEVANCE_SCORE_THRESHOLD = 50     # Combined relevance score needed (out of 100)
MODEL_TEMPERATURE = 1.5            # Temperature scaling: >1 softens overconfident predictions


class DermSightModel:
    """
    Dermatologist-grade skin analysis model combining:
    - CNN image classification (7 trained classes)
    - 50+ conditions via expanded symptom NLP
    - HSV-based skin detection for all skin tones (Fitzpatrick I–VI)
    - Texture analysis for irrelevant image rejection
    - Body-part anatomical priors
    - Duration & severity parsing
    - Condition-specific care recommendations
    - Dermatologist-quality explanations
    """

    def __init__(self):
        self.device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
        self.model = None
        self.loaded = False

        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
        ])

        self._load_model()

    def _load_model(self):
        """Load the trained model weights."""
        if not os.path.exists(MODEL_PATH):
            print(f"[DermSight] No trained model at {MODEL_PATH}")
            print("[DermSight] Run 'python ml/train.py' to train the model.")
            return

        print(f"[DermSight] Loading model from {MODEL_PATH}...")
        checkpoint = torch.load(MODEL_PATH, map_location=self.device, weights_only=False)
        model_type = checkpoint.get("model_type", "efficientnet_b0")

        if model_type == "mobilenet_v2":
            model = models.mobilenet_v2()
            model.classifier = nn.Sequential(
                nn.Dropout(0.2),
                nn.Linear(model.last_channel, 7),
            )
        else:
            model = models.efficientnet_b0()
            num_ftrs = model.classifier[1].in_features
            model.classifier[1] = nn.Linear(num_ftrs, 7)

        model.load_state_dict(checkpoint["model_state_dict"])
        model.eval()
        model.to(self.device)

        self.model = model
        self.loaded = True
        val_acc = checkpoint.get("val_acc", "N/A")
        print(f"[DermSight] Model loaded ({model_type}, val_acc={val_acc}%)")

    # ── HSV-Based Skin Detection (Fitzpatrick I–VI) ──────────────────────

    def _check_skin_colors(self, image: Image.Image) -> dict:
        """
        Detect skin-colored pixels using HSV color space analysis.
        Covers the full Fitzpatrick skin tone spectrum (Type I very fair to Type VI very dark).
        Uses multiple detection rules to avoid bias toward any skin tone.
        """
        img = image.resize((100, 100)).convert("RGB")
        arr = np.array(img, dtype=np.float32)
        r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

        # Convert to HSV manually for full control
        mx = np.maximum(r, np.maximum(g, b))
        mn = np.minimum(r, np.minimum(g, b))
        diff = mx - mn + 1e-6  # avoid division by zero

        # Hue calculation
        hue = np.zeros_like(r)
        mask_r = (mx == r)
        mask_g = (mx == g) & ~mask_r
        mask_b = ~mask_r & ~mask_g
        hue[mask_r] = (60 * ((g[mask_r] - b[mask_r]) / diff[mask_r]) + 360) % 360
        hue[mask_g] = (60 * ((b[mask_g] - r[mask_g]) / diff[mask_g]) + 120) % 360
        hue[mask_b] = (60 * ((r[mask_b] - g[mask_b]) / diff[mask_b]) + 240) % 360

        # Saturation (0–1)
        sat = np.where(mx > 0, diff / mx, 0) / 255.0 * mx / (mx + 1e-6)
        sat = np.where(mx > 0, diff / (mx + 1e-6), 0)

        # Value (brightness, 0–255)
        val = mx

        # ── Multi-rule skin detection ────────────────────────────────────
        # Rule 1: Fair/light skin (Fitzpatrick I–III)
        # Hue ~0–50 (reds/oranges/yellows), moderate saturation, high value
        fair_skin = (
            ((hue >= 0) & (hue <= 50)) &
            (sat >= 0.10) & (sat <= 0.75) &
            (val >= 80)
        )

        # Rule 2: Medium skin (Fitzpatrick III–IV)
        # Broader hue range, moderate values
        medium_skin = (
            ((hue >= 0) & (hue <= 40)) &
            (sat >= 0.12) & (sat <= 0.65) &
            (val >= 50) & (val <= 220)
        )

        # Rule 3: Dark skin (Fitzpatrick V–VI)
        # Low saturation possible, lower brightness values
        dark_skin = (
            ((hue >= 0) & (hue <= 45)) &
            (sat >= 0.05) & (sat <= 0.60) &
            (val >= 20) & (val <= 150) &
            (r > b * 0.7)  # Red channel should be present
        )

        # Rule 4: RGB ratio rule — tightened to match actual skin, not warm-toned objects
        # Real skin across all tones follows R > G > B ordering
        rgb_rule = (
            (r > 50) &               # Minimum brightness in red channel
            (g > 25) &               # Green must be present
            (b > 5) &                # Blue can be low
            (r > g) &                # R strictly greater than G
            (g > b) &                # G strictly greater than B (skin = R > G > B)
            (np.abs(r - g) < 65) &   # R and G relatively close (not pure red)
            ((r - b) > 10) &         # Clear separation between R and B channels
            ((mx - mn) > 8) &        # Some color variation (not gray)
            ((mx - mn) < 150)        # Not extreme saturation (rules out neon/saturated)
        )

        # Combine all rules
        skin_mask = fair_skin | medium_skin | dark_skin | rgb_rule

        total_pixels = 100 * 100
        skin_ratio = float(np.sum(skin_mask)) / total_pixels

        return {
            "is_skin_like": skin_ratio > MIN_SKIN_PIXEL_RATIO,
            "skin_ratio": round(skin_ratio, 3),
        }

    def _check_texture(self, image: Image.Image) -> dict:
        """
        Use Laplacian variance to detect if the image has natural texture
        (like skin) vs. flat/artificial content (screenshots, solid colors, text).
        High Laplacian variance = lots of edges/texture = more likely a real photo.
        """
        img_gray = image.resize((150, 150)).convert("L")
        # Apply Laplacian filter (edge detection)
        laplacian = img_gray.filter(ImageFilter.Kernel(
            size=(3, 3),
            kernel=[0, 1, 0, 1, -4, 1, 0, 1, 0],
            scale=1,
            offset=128,
        ))
        lap_arr = np.array(laplacian, dtype=np.float32) - 128.0
        variance = float(np.var(lap_arr))

        return {
            "has_texture": variance > MIN_TEXTURE_VARIANCE,
            "texture_variance": round(variance, 1),
        }

    def _compute_entropy(self, probabilities: torch.Tensor) -> float:
        """Compute Shannon entropy of softmax output. High entropy = uncertain."""
        probs = probabilities.cpu().numpy()
        probs = probs[probs > 0]  # avoid log(0)
        entropy = -np.sum(probs * np.log(probs))
        return float(entropy)

    def _is_relevant_image(self, image: Image.Image, probabilities: torch.Tensor) -> dict:
        """
        Determine if the uploaded image is a relevant skin image using a
        multi-signal SCORING system (0-100). Each signal contributes
        independently — no single check can be neutralized by another.

        Signals:
        1. Model confidence — how sure the CNN is (0-35 pts)
        2. Prediction entropy — how spread out probabilities are (0-20 pts)
        3. Skin color presence — HSV + RGB analysis (0-30 pts)
        4. Texture analysis — Laplacian variance (0-15 pts)
        Plus hard-rejection overrides for extreme cases.
        """
        max_conf = float(probabilities.max())
        entropy = self._compute_entropy(probabilities)
        skin_check = self._check_skin_colors(image)
        texture_check = self._check_texture(image)

        # Top-2 gap: if top two predictions are nearly identical, model is unsure
        sorted_probs = torch.sort(probabilities, descending=True).values
        top2_gap = float(sorted_probs[0] - sorted_probs[1]) if len(sorted_probs) >= 2 else 0.0

        # ── Build relevance score (0-100) ────────────────────────────────
        score = 0
        deficiencies = []

        # Signal 1: Model confidence (0-35 points)
        if max_conf >= 0.60:
            score += 35
        elif max_conf >= 0.45:
            score += 25
        elif max_conf >= 0.30:
            score += 15
        elif max_conf >= 0.20:
            score += 8
        else:
            score += 0
            deficiencies.append("very low model confidence")

        # Signal 2: Entropy (0-20 points) — lower entropy = more certain = more relevant
        max_possible_entropy = math.log(7)  # ~1.946 for uniform distribution
        normalized_entropy = entropy / max_possible_entropy
        if normalized_entropy < 0.65:
            score += 20
        elif normalized_entropy < 0.80:
            score += 12
        elif normalized_entropy < 0.90:
            score += 5
        else:
            score += 0
            deficiencies.append("prediction uncertainty is very high")

        # Signal 3: Skin color presence (0-30 points)
        skin_ratio = skin_check["skin_ratio"]
        if skin_ratio >= 0.30:
            score += 30
        elif skin_ratio >= 0.20:
            score += 22
        elif skin_ratio >= 0.12:
            score += 14
        elif skin_ratio >= 0.06:
            score += 6
        else:
            score += 0
            deficiencies.append("insufficient skin-colored pixels")

        # Signal 4: Texture (0-15 points)
        if texture_check["has_texture"]:
            score += 15
        else:
            score += 0
            deficiencies.append("image lacks natural skin texture")

        # ── Determine relevance from score ───────────────────────────────
        is_relevant = score >= RELEVANCE_SCORE_THRESHOLD

        # ── Hard rejection overrides (even if score barely passes) ───────

        # Override 1: CNN is essentially guessing randomly
        if max_conf < MIN_CONFIDENCE_THRESHOLD and entropy > MAX_ENTROPY_THRESHOLD:
            is_relevant = False
            deficiencies.append("model output resembles random guessing")

        # Override 2: No skin detected + insufficient model confidence
        if not skin_check["is_skin_like"] and max_conf < 0.50:
            is_relevant = False
            deficiencies.append("no skin detected with insufficient confidence")

        # Override 3: No texture + no skin (screenshot/digital graphic)
        if not texture_check["has_texture"] and not skin_check["is_skin_like"]:
            is_relevant = False
            deficiencies.append("appears to be a screenshot or digital graphic")

        # Override 4: Top-2 predictions nearly identical + low confidence
        # Catches OOD images where the model splits probability somewhat evenly
        if top2_gap < 0.05 and max_conf < 0.30:
            is_relevant = False
            deficiencies.append("model cannot distinguish between conditions")

        # ── Build rejection message ──────────────────────────────────────
        rejection_reason = ""
        if not is_relevant:
            detail = ", ".join(deficiencies) if deficiencies else "low overall relevance"
            rejection_reason = (
                f"This image does not appear to show a recognizable skin condition "
                f"(relevance score: {score}/100 — {detail}). "
                "Please upload a clear, well-lit photograph of the affected skin area. "
                "Tips for a good photo: (1) Use natural lighting, (2) Focus on the area of concern, "
                "(3) Include some surrounding normal skin for comparison, "
                "(4) Hold the camera 6–12 inches from the skin."
            )

        return {
            "is_relevant": is_relevant,
            "relevance_score": score,
            "max_confidence": round(max_conf, 3),
            "entropy": round(entropy, 3),
            "skin_ratio": skin_check["skin_ratio"],
            "texture_variance": texture_check["texture_variance"],
            "top2_gap": round(top2_gap, 3),
            "rejection_reason": rejection_reason,
        }

    # ── Body Part Detection ──────────────────────────────────────────────

    def _detect_body_part(self, text: str) -> str:
        """Detect mentioned body part from symptom text."""
        if not text:
            return ""
        text_lower = text.lower()
        for body_part, keywords in BODY_PART_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text_lower:
                    return body_part
        return ""

    # ── Duration Parsing ─────────────────────────────────────────────────

    def _parse_duration(self, text: str) -> dict:
        """Parse duration/timeline from symptom text."""
        if not text:
            return {"category": "", "display": ""}
        text_lower = text.lower()
        for pattern, category, display in DURATION_PATTERNS:
            if re.search(pattern, text_lower):
                return {"category": category, "display": display}
        return {"category": "", "display": ""}

    # ── Severity Detection ───────────────────────────────────────────────

    def _detect_severity(self, text: str) -> str:
        """Detect severity level from descriptive words."""
        if not text:
            return ""
        text_lower = text.lower()
        for level, keywords in SEVERITY_MODIFIERS.items():
            for keyword in keywords:
                if keyword in text_lower:
                    return level
        return ""

    # ── Symptom Analysis with Fuzzy Matching ─────────────────────────────

    def _analyze_symptoms(self, symptom_desc: str) -> dict:
        """
        NLP-based keyword extraction with stem matching.
        Maps symptoms to conditions from both CNN classes and extended database.
        Also extracts body part, duration, and severity context.
        """
        if not symptom_desc or not symptom_desc.strip():
            return {
                "boost": 0,
                "flags": [],
                "matched_conditions": {},
                "body_part": "",
                "duration": {"category": "", "display": ""},
                "severity": "",
            }

        text = symptom_desc.lower()
        risk_boost = 0
        flags = []
        condition_scores = {}  # condition_name -> cumulative score

        for keyword_stem, data in SYMPTOM_DATABASE.items():
            if keyword_stem in text:
                risk_boost += data["weight"]
                flags.append(keyword_stem)
                for cond in data["conditions"]:
                    condition_scores[cond] = condition_scores.get(cond, 0) + data["weight"]

        # Context extraction
        body_part = self._detect_body_part(symptom_desc)
        duration = self._parse_duration(symptom_desc)
        severity = self._detect_severity(symptom_desc)

        # Apply body-part priors — boost conditions associated with the detected body part
        if body_part:
            for cond_name, cond_data in EXTENDED_CONDITIONS.items():
                if cond_name in condition_scores and body_part in cond_data.get("body_parts", []):
                    condition_scores[cond_name] = int(condition_scores[cond_name] * 1.3)

        # Apply severity modifier to risk boost
        if severity == "high":
            risk_boost = int(risk_boost * 1.3)
        elif severity == "mild":
            risk_boost = int(risk_boost * 0.7)

        # Apply duration modifier
        if duration["category"] == "progressive":
            risk_boost = int(risk_boost * 1.2)
        elif duration["category"] == "chronic":
            risk_boost = min(risk_boost, 40)  # Chronic = not emergency, cap boost

        return {
            "boost": min(risk_boost, 60),
            "flags": flags,
            "matched_conditions": condition_scores,
            "body_part": body_part,
            "duration": duration,
            "severity": severity,
        }

    def _build_symptom_conditions(self, matched_conditions: dict, risk_score: int) -> list:
        """
        Build condition results from symptom analysis,
        using both CNN-trained classes and extended conditions.
        """
        if not matched_conditions:
            return []

        # Sort by score, take top 3
        sorted_conditions = sorted(matched_conditions.items(), key=lambda x: x[1], reverse=True)[:3]

        results = []
        max_score = sorted_conditions[0][1] if sorted_conditions else 1

        for name, score in sorted_conditions:
            # Normalize confidence relative to max score
            confidence = round(min(85, (score / max(max_score, 1)) * 70 + 15), 1)

            # Look up in CNN classes first, then extended
            if name in CNN_CLASS_DESCRIPTIONS:
                results.append({
                    "name": name,
                    "confidence": confidence,
                    "icon": CNN_CLASS_ICONS.get(name, "🔍"),
                    "description": CNN_CLASS_DESCRIPTIONS[name],
                })
            elif name in EXTENDED_CONDITIONS:
                ext = EXTENDED_CONDITIONS[name]
                results.append({
                    "name": name,
                    "confidence": confidence,
                    "icon": ext["icon"],
                    "description": ext["description"],
                })

        return results

    # ── Dermatologist-Quality Explanation Builder ─────────────────────────

    def _build_explanation(
        self, conditions, symptom_result, analysis_mode,
        is_rejected, rejection_reason, primary_conf=None
    ) -> str:
        """
        Build a multi-paragraph, dermatologist-quality explanation that:
        - States what the AI observed
        - Explains the reasoning
        - Notes contributing factors
        - Provides context
        """
        parts = []

        if analysis_mode in ("image", "combined") and conditions:
            primary = conditions[0]
            parts.append(
                f"Based on our AI image analysis, the most likely pattern match is "
                f"{primary['name']} (approximately {primary['confidence']}% similarity "
                f"to known patterns in our dermatological training data)."
            )
            if len(conditions) > 1:
                others = ", ".join([c["name"] for c in conditions[1:3]])
                parts.append(
                    f"Other possible matches include {others}. In dermatology, "
                    f"several conditions can look similar, so this differential is important."
                )

        if symptom_result["flags"]:
            matched_text = ", ".join(symptom_result["flags"][:5])
            parts.append(
                f"Your reported symptoms ({matched_text}) were analyzed and factored "
                f"into the assessment."
            )

        if symptom_result["body_part"]:
            bp = symptom_result["body_part"]
            parts.append(
                f"The location you mentioned ({bp}) was considered — certain conditions "
                f"are more common in specific body areas, which helps narrow the possibilities."
            )

        if symptom_result["duration"]["display"]:
            dur = symptom_result["duration"]["display"]
            cat = symptom_result["duration"]["category"]
            if cat == "acute":
                parts.append(
                    f"The recent onset ({dur}) suggests this may be an acute reaction "
                    f"or new development, which is important information for any doctor visit."
                )
            elif cat == "chronic":
                parts.append(
                    f"The long duration ({dur}) suggests a chronic or persistent condition. "
                    f"Chronic skin conditions are usually manageable but benefit from professional guidance."
                )
            elif cat == "progressive":
                parts.append(
                    f"You mentioned this is getting worse, which means timely evaluation "
                    f"is more important."
                )
            elif cat == "recurrent":
                parts.append(
                    f"The recurring nature suggests a condition that may require ongoing "
                    f"management rather than one-time treatment."
                )

        if symptom_result["severity"] == "high":
            parts.append(
                "The severity you described suggests this is causing significant discomfort. "
                "Professional evaluation would be particularly beneficial."
            )

        if analysis_mode == "symptoms":
            parts.append(
                "This assessment is based on your symptom description only. "
                "Uploading a clear photo of the affected area would significantly "
                "improve the accuracy of the AI analysis."
            )

        if is_rejected:
            parts.append(f"Note: {rejection_reason}")

        parts.append(
            "These results represent possible pattern matches, not definitive diagnoses. "
            "A dermatologist can perform a physical examination and, if needed, additional tests "
            "for a conclusive evaluation."
        )

        return " ".join(parts)

    # ── Build Differential Diagnosis Notes ────────────────────────────────

    def _build_differential_notes(self, conditions, symptom_result) -> str:
        """Build dermatologist-style differential reasoning."""
        if not conditions or len(conditions) < 2:
            return ""

        parts = []
        primary = conditions[0]["name"]
        if len(conditions) >= 2:
            secondary = conditions[1]["name"]
            parts.append(
                f"The primary consideration is {primary}, but {secondary} "
                f"should also be considered as it can present similarly."
            )

        if symptom_result["body_part"]:
            bp = symptom_result["body_part"]
            parts.append(
                f"The {bp} location is consistent with the identified conditions."
            )

        if symptom_result["duration"]["category"] == "chronic":
            parts.append(
                "The chronic nature favors conditions like eczema, psoriasis, "
                "or other persistent dermatoses over acute infections."
            )
        elif symptom_result["duration"]["category"] == "acute":
            parts.append(
                "The acute onset is more consistent with reactive conditions "
                "(allergic reaction, infection) than chronic dermatoses."
            )

        return " ".join(parts) if parts else ""

    # ── Get Care Recommendations ─────────────────────────────────────────

    def _get_care_recommendations(self, conditions, risk_level) -> list:
        """
        Get condition-specific care if available, otherwise fall back to risk-level care.
        """
        if conditions:
            primary = conditions[0]["name"]
            if primary in CONDITION_CARE:
                return CONDITION_CARE[primary]

        return CARE_RECOMMENDATIONS.get(risk_level, CARE_RECOMMENDATIONS["Medium"])

    # ── Main Prediction ──────────────────────────────────────────────────

    def predict(self, image_bytes: bytes = None, symptom_desc: str = "") -> dict:
        """
        Full dermatologist-grade prediction pipeline with:
        - Robust irrelevant image detection (HSV + texture)
        - CNN inference (7 classes)
        - Expanded symptom analysis (50+ conditions)
        - Body-part awareness + duration + severity parsing
        - Multimodal fusion (70% image / 30% text)
        - Condition-specific care recommendations
        - Dermatologist-quality explanations
        """
        image_predictions = []
        symptom_result = self._analyze_symptoms(symptom_desc)
        analysis_mode = "symptoms"
        is_rejected = False
        rejection_reason = ""

        # ── Image Prediction ─────────────────────────────────────────────
        if self.loaded and image_bytes:
            try:
                img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
                img_tensor = self.transform(img).unsqueeze(0).to(self.device)

                with torch.no_grad():
                    outputs = self.model(img_tensor)
                    # Temperature scaling: dividing logits by T > 1 softens the
                    # probability distribution, preventing overconfident outputs
                    probabilities = F.softmax(outputs / MODEL_TEMPERATURE, dim=1)[0]

                # Check if the image is relevant
                relevance = self._is_relevant_image(img, probabilities)

                if not relevance["is_relevant"]:
                    # Image is irrelevant — if we have symptoms, fall back to text-only
                    is_rejected = True
                    rejection_reason = relevance["rejection_reason"]

                    if not symptom_desc or not symptom_desc.strip():
                        # No symptoms either — return rejection with helpful guidance
                        return {
                            "riskLevel": "Low",
                            "riskScore": 0,
                            "riskSummary": "Unable to analyze — the uploaded image does not appear to show a skin condition.",
                            "conditions": [],
                            "explanation": relevance["rejection_reason"],
                            "careRecommendations": [
                                {"text": "Upload a clear, close-up photo of the affected skin area", "type": "do"},
                                {"text": "Ensure good lighting — natural daylight works best", "type": "do"},
                                {"text": "Include some surrounding normal skin for comparison", "type": "do"},
                                {"text": "Hold the camera 6–12 inches from the skin for best focus", "type": "do"},
                                {"text": "You can also describe your symptoms in text for analysis without an image", "type": "do"},
                            ],
                            "whenToSeeDoctor": "If you have genuine skin concerns, consult a dermatologist directly for the most reliable evaluation.",
                            "disclaimer": DISCLAIMER,
                            "analysisMode": "rejected",
                            "imageRejected": True,
                            "rejectionReason": relevance["rejection_reason"],
                            "bodyPartDetected": "",
                            "durationDetected": "",
                            "differentialNotes": "",
                        }
                else:
                    # Valid skin image — get top 3 CNN predictions
                    top3 = torch.topk(probabilities, 3)
                    for i in range(3):
                        idx = top3.indices[i].item()
                        prob = round(top3.values[i].item() * 100, 1)
                        image_predictions.append({
                            "name": CNN_CLASS_NAMES[idx],
                            "confidence": prob,
                            "icon": CNN_CLASS_ICONS.get(CNN_CLASS_NAMES[idx], "🔍"),
                            "description": CNN_CLASS_DESCRIPTIONS.get(CNN_CLASS_NAMES[idx], ""),
                            "_class_idx": idx,  # internal only, stripped before response
                        })

                    analysis_mode = "combined" if (symptom_desc and symptom_desc.strip()) else "image"

            except Exception as e:
                print(f"[DermSight] Image processing error: {e}")

        # ── Determine Risk & Build Results ────────────────────────────────
        if image_predictions and not is_rejected:
            # Image-based analysis
            primary = image_predictions[0]
            primary_idx = primary["_class_idx"]
            primary_conf = primary["confidence"]
            base_risk = CNN_RISK_MAP.get(primary_idx, "Medium")

            # Fusion: combine image confidence with symptom boost
            if symptom_desc and symptom_result["boost"] > 0:
                fused_score = int(primary_conf * 0.7 + symptom_result["boost"] * 0.3 * 2)
            else:
                fused_score = int(primary_conf)

            risk_score = min(100, max(5, fused_score))

            # Determine risk level
            if base_risk == "High" or risk_score >= 65:
                risk_level = "High"
            elif base_risk == "Medium" or risk_score >= 35:
                risk_level = "Medium"
            else:
                risk_level = "Low"

            # Build conditions list from image predictions (strip internal fields)
            conditions = [
                {"name": c["name"], "confidence": c["confidence"], "icon": c["icon"], "description": c["description"]}
                for c in image_predictions
            ]

            # If symptoms suggest additional conditions not in the CNN's top 3, add them
            if symptom_result["matched_conditions"]:
                cnn_names = {c["name"] for c in conditions}
                extra = self._build_symptom_conditions(symptom_result["matched_conditions"], risk_score)
                for ec in extra:
                    if ec["name"] not in cnn_names:
                        ec["confidence"] = round(ec["confidence"] * 0.6, 1)  # Lower confidence for text-only
                        conditions.append(ec)
                        if len(conditions) >= 5:
                            break

        else:
            # Text-only analysis (or image was rejected)
            boost = symptom_result["boost"]
            severity = symptom_result["severity"]

            # Factor severity into base score
            if boost >= 30 or severity == "high":
                risk_level = "High"
                risk_score = 70
            elif boost >= 12:
                risk_level = "Medium"
                risk_score = 45
            elif boost > 0:
                risk_level = "Low"
                risk_score = 20
            else:
                risk_level = "Low"
                risk_score = 10

            # Severity adjustment
            if severity == "high" and risk_level != "High":
                risk_score = min(risk_score + 15, 100)
                if risk_score >= 50:
                    risk_level = "Medium"

            # Build conditions from symptom analysis
            conditions = self._build_symptom_conditions(
                symptom_result["matched_conditions"], risk_score
            )

            if not conditions:
                conditions = [{
                    "name": "General skin concern",
                    "confidence": risk_score,
                    "icon": "📋",
                    "description": (
                        "Based on your description, a general assessment was performed. "
                        "For more specific analysis, upload a clear photo of the affected area "
                        "and describe your symptoms in detail (what it looks like, how it feels, "
                        "how long you've had it, and where on your body it is)."
                    ),
                }]

            primary_conf = None

        # Build explanation
        explanation = self._build_explanation(
            conditions, symptom_result, analysis_mode,
            is_rejected, rejection_reason, primary_conf
        )

        # Build differential notes
        differential_notes = self._build_differential_notes(conditions, symptom_result)

        # Build risk summary
        if risk_level == "Low":
            risk_summary = "Low concern — no immediate action needed, but monitor for changes."
        elif risk_level == "Medium":
            risk_summary = "Moderate concern — consider scheduling a dermatologist visit within 2–4 weeks."
        else:
            risk_summary = "Higher concern — we recommend consulting a dermatologist as soon as possible."

        # Get care recommendations (condition-specific if available)
        care_recs = self._get_care_recommendations(conditions, risk_level)

        result = {
            "riskLevel": risk_level,
            "riskScore": risk_score,
            "riskSummary": risk_summary,
            "conditions": conditions,
            "explanation": explanation,
            "careRecommendations": care_recs,
            "whenToSeeDoctor": WHEN_TO_SEE_DOCTOR.get(risk_level, ""),
            "disclaimer": DISCLAIMER,
            "analysisMode": analysis_mode,
            "bodyPartDetected": symptom_result.get("body_part", ""),
            "durationDetected": symptom_result.get("duration", {}).get("display", ""),
            "differentialNotes": differential_notes,
        }

        if is_rejected:
            result["imageRejected"] = True
            result["rejectionReason"] = rejection_reason

        return result


# Singleton — loaded once when the server starts
local_analyzer = DermSightModel()
