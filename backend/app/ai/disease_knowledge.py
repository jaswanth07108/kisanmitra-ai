from typing import Dict, List, TypedDict


class DiseaseEntry(TypedDict):
    disease_name: str
    crop: str
    severity: str
    symptoms: List[str]
    prevention: List[str]
    treatment: List[str]


# Canonical classes aligned with PlantVillage & Indian UP crop pathology
DISEASE_KNOWLEDGE: Dict[str, DiseaseEntry] = {
    "Tomato___Early_blight": {
        "disease_name": "Tomato Early Blight (Alternaria solani)",
        "crop": "Tomato",
        "severity": "Moderate",
        "symptoms": [
            "Dark brown concentric 'target-board' rings on older lower leaves.",
            "Yellowing halo surrounding necrotic leaf spots.",
            "Premature leaf drop exposing fruits to sunscald.",
        ],
        "prevention": [
            "Follow 2–3 year crop rotation away from Tomato and Potato.",
            "Remove infected lower leaves early and avoid overhead sprinkler irrigation.",
            "Apply straw mulch to stop soil splash onto lower foliage.",
        ],
        "treatment": [
            "Remove and destroy badly spotted lower leaves away from the field.",
            "Consult local KVK for approved protective sprays (e.g., Mancozeb or Copper Oxychloride at recommended label dose).",
            "Maintain balanced Potassium nutrition to improve plant resilience.",
        ],
    },
    "Tomato___Late_blight": {
        "disease_name": "Tomato Late Blight (Phytophthora infestans)",
        "crop": "Tomato",
        "severity": "High",
        "symptoms": [
            "Water-soaked, dark greenish-black irregular lesions on leaves and stems.",
            "White cottony fungal growth visible on leaf undersides in humid weather.",
            "Rapid leaf collapse during cool, cloudy, or wet periods.",
        ],
        "prevention": [
            "Avoid waterlogging; ensure raised beds and proper spacing for airflow.",
            "Monitor fields closely when humidity exceeds 80% or after unseasonal rain.",
            "Use disease-free seedlings and resistant varieties recommended by UP KVK.",
        ],
        "treatment": [
            "Immediately isolate or prune severely blighted foliage before spores spread.",
            "Contact your district KVK / agriculture officer promptly for targeted anti-oomycete fungicide guidance.",
            "Stop overhead watering and irrigate only at the root zone in morning hours.",
        ],
    },
    "Tomato___Leaf_Curl_or_Yellowing": {
        "disease_name": "Tomato Yellowing / Leaf Curl Stress",
        "crop": "Tomato",
        "severity": "Moderate",
        "symptoms": [
            "Widespread yellowing (chlorosis) across leaf blades or margins.",
            "Upward cupping or curling of younger leaves.",
            "Possible whitefly vector presence or nutrient/moisture imbalance.",
        ],
        "prevention": [
            "Install yellow sticky traps (8–10 per acre) to monitor and trap whiteflies early.",
            "Raise nursery seedlings under fine insect-proof nylon net.",
            "Remove weed hosts around field bunds.",
        ],
        "treatment": [
            "Inspect leaf undersides for whiteflies; use Neem oil (Azadirachtin 1500 ppm) spray as first-line eco-friendly control.",
            "If yellowing is uniform on older leaves without insects, check soil nitrogen/drainage.",
            "Rogue out severely stunted virus-affected plants early to protect healthy rows.",
        ],
    },
    "Tomato___Healthy": {
        "disease_name": "Healthy Tomato Leaf",
        "crop": "Tomato",
        "severity": "Low",
        "symptoms": [
            "Uniform rich green leaf lamina with minimal spotting or chlorosis.",
            "No visible fungal rings or severe necrosis.",
        ],
        "prevention": [
            "Continue morning root-zone irrigation and balanced compost/NPK schedule.",
            "Scout lower leaves weekly after rain or high humidity.",
        ],
        "treatment": [
            "No chemical spray required. Maintain preventive mulching and field hygiene.",
        ],
    },
    "Potato___Early_blight": {
        "disease_name": "Potato Early Blight (Alternaria solani)",
        "crop": "Potato",
        "severity": "Moderate",
        "symptoms": [
            "Small dark brown spots with concentric rings on older potato leaves.",
            "Yellowing around lesions leading to premature drying.",
        ],
        "prevention": [
            "Use certified disease-free seed tubers (e.g., Kufri Bahar / Kufri Chipsona).",
            "Maintain adequate Nitrogen and Potassium nutrition; stressed plants succumb faster.",
            "Rotate Potato with Maize, Pulses, or Paddy.",
        ],
        "treatment": [
            "Remove heavily infected lower leaves where practical.",
            "Consult local KVK for protective fungicide spray schedule and follow pre-harvest waiting periods.",
        ],
    },
    "Potato___Late_blight": {
        "disease_name": "Potato Late Blight (Phytophthora infestans)",
        "crop": "Potato",
        "severity": "High",
        "symptoms": [
            "Dark brown to purplish-black water-soaked blotches starting at leaf tips or margins.",
            "Pale green border around lesions and whitish mold underneath in cool foggy weather.",
        ],
        "prevention": [
            "Earthing up ridges properly to protect tubers from rain-washed spores.",
            "Watch UP winter fog and humidity alerts; avoid excess evening irrigation.",
            "Destroy cull tuber piles near fields before planting.",
        ],
        "treatment": [
            "Act immediately—Potato Late Blight spreads rapidly across western and central UP during Dec–Jan fog.",
            "Seek KVK specialist advice on systemic/contact oomycete management.",
            "Dehaulm (cut vines) 10–14 days before harvest if blight hits late, so tubers stay protected.",
        ],
    },
    "Potato___Healthy": {
        "disease_name": "Healthy Potato Leaf",
        "crop": "Potato",
        "severity": "Low",
        "symptoms": [
            "Vibrant green foliage without water-soaked or necrotic lesions.",
        ],
        "prevention": [
            "Maintain proper ridge height and monitor during foggy mornings.",
        ],
        "treatment": [
            "No treatment needed. Continue balanced irrigation.",
        ],
    },
    "Rice___Leaf_Blast": {
        "disease_name": "Rice Leaf Blast (Magnaporthe oryzae)",
        "crop": "Rice",
        "severity": "High",
        "symptoms": [
            "Diamond/spindle-shaped lesions with pointed ends, grey-white centers, and brown margins.",
            "Spots may coalesce and dry out entire leaves under high humidity.",
        ],
        "prevention": [
            "Avoid excessive Urea (Nitrogen) top-dressing; apply Nitrogen in 3 split doses.",
            "Maintain proper plant spacing and avoid continuous deep water stagnation if not needed.",
            "Use resistant paddy varieties and treat seeds before nursery sowing.",
        ],
        "treatment": [
            "Hold excess Urea application immediately.",
            "Consult UP KVK for recommended Tricyclazole or biological Pseudomonas fluorescens management.",
        ],
    },
    "Rice___Brown_Spot": {
        "disease_name": "Rice Brown Spot / Nutrient Stress",
        "crop": "Rice",
        "severity": "Moderate",
        "symptoms": [
            "Oval dark-brown spots scattered across the leaf blade with yellow halos.",
            "Often associated with Potassium, Zinc, or Silicon deficiency in alluvial soils.",
        ],
        "prevention": [
            "Get a Soil Health Card test and correct Potassium/Zinc deficiency.",
            "Use clean certified seed and incorporate organic manure.",
        ],
        "treatment": [
            "Apply balanced Potash / Zinc sulphate only as indicated by soil test.",
            "Consult KVK if spots spread rapidly to panicles.",
        ],
    },
    "Rice___Healthy": {
        "disease_name": "Healthy Rice (Paddy) Leaf",
        "crop": "Rice",
        "severity": "Low",
        "symptoms": [
            "Clean green elongated rice blades without blast diamonds or brown spots.",
        ],
        "prevention": [
            "Continue split Nitrogen management and alternate wetting-and-drying irrigation.",
        ],
        "treatment": [
            "No disease treatment required.",
        ],
    },
    "Cotton___Bacterial_Blight": {
        "disease_name": "Cotton Bacterial Blight / Angular Leaf Spot",
        "crop": "Cotton",
        "severity": "Moderate",
        "symptoms": [
            "Angular, water-soaked spots bounded by leaf veins that turn dark brown/black.",
            "Yellowing along veins and premature shedding of affected leaves.",
        ],
        "prevention": [
            "Use acid-delinted, certified disease-free cotton seed.",
            "Avoid working in fields when foliage is wet from rain or dew.",
            "Destroy infected crop debris after harvest.",
        ],
        "treatment": [
            "Consult KVK before spraying copper-based bactericide/antibiotic mixtures; avoid indiscriminate mixing.",
            "Improve field drainage to reduce humidity inside the canopy.",
        ],
    },
    "Cotton___Healthy": {
        "disease_name": "Healthy Cotton Leaf",
        "crop": "Cotton",
        "severity": "Low",
        "symptoms": [
            "Healthy green palmate leaves free from angular black spots or curling.",
        ],
        "prevention": [
            "Monitor undersides for whitefly and bollworm eggs weekly.",
        ],
        "treatment": [
            "No treatment needed.",
        ],
    },
    "Chilli___Leaf_Spot_or_Anthracnose": {
        "disease_name": "Chilli Cercospora Leaf Spot / Anthracnose",
        "crop": "Chilli",
        "severity": "Moderate",
        "symptoms": [
            "Circular brown spots with light grey centers ('frog-eye' appearance) and yellow halos.",
            "Leaf yellowing and early defoliation reducing fruit set.",
        ],
        "prevention": [
            "Use healthy nursery seedlings and avoid dense planting.",
            "Ensure good drainage and avoid overhead irrigation late in the day.",
        ],
        "treatment": [
            "Pick and destroy severely spotted leaves.",
            "Consult local KVK for safe protective spray schedule and check undersides for thrips/mites.",
        ],
    },
    "Chilli___Leaf_Curl": {
        "disease_name": "Chilli Leaf Curl / Yellowing Complex",
        "crop": "Chilli",
        "severity": "High",
        "symptoms": [
            "Upward or downward curling of leaves with yellow mottling.",
            "Commonly linked to thrips, mites, or whitefly-transmitted virus.",
        ],
        "prevention": [
            "Install blue and yellow sticky traps to monitor thrips and whiteflies.",
            "Intercrop border rows with Maize/Sorghum as a barrier crop.",
        ],
        "treatment": [
            "Apply Neem oil spray early on leaf undersides; consult KVK if curling spreads rapidly.",
            "Remove heavily stunted virus-infected plants so vectors do not spread it further.",
        ],
    },
    "Chilli___Healthy": {
        "disease_name": "Healthy Chilli Leaf",
        "crop": "Chilli",
        "severity": "Low",
        "symptoms": [
            "Smooth, glossy green chilli foliage with no curling or frog-eye spots.",
        ],
        "prevention": [
            "Maintain mulch and monitor weekly for thrips and mites.",
        ],
        "treatment": [
            "No treatment required.",
        ],
    },
}


CROP_CLASSES: Dict[str, List[str]] = {
    "Tomato": [
        "Tomato___Early_blight",
        "Tomato___Late_blight",
        "Tomato___Leaf_Curl_or_Yellowing",
        "Tomato___Healthy",
    ],
    "Potato": [
        "Potato___Early_blight",
        "Potato___Late_blight",
        "Potato___Healthy",
    ],
    "Rice": [
        "Rice___Leaf_Blast",
        "Rice___Brown_Spot",
        "Rice___Healthy",
    ],
    "Cotton": [
        "Cotton___Bacterial_Blight",
        "Cotton___Healthy",
    ],
    "Chilli": [
        "Chilli___Leaf_Spot_or_Anthracnose",
        "Chilli___Leaf_Curl",
        "Chilli___Healthy",
    ],
}
