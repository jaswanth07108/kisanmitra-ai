from typing import Dict, List, TypedDict


class DistrictInfo(TypedDict):
    name: str
    hi_name: str
    lat: float
    lon: float
    agro_zone: str
    kvk: str
    major_mandis: List[str]


UP_DISTRICTS: Dict[str, DistrictInfo] = {
    "Lucknow": {
        "name": "Lucknow",
        "hi_name": "लखनऊ",
        "lat": 26.8467,
        "lon": 80.9462,
        "agro_zone": "Central Plain Zone",
        "kvk": "KVK Lucknow (ICAR-IISR Campus, Telibagh)",
        "major_mandis": ["Alambagh Mandi", "Dubagga Mandi", "Sitapur Road Mandi"],
    },
    "Varanasi": {
        "name": "Varanasi",
        "hi_name": "वाराणसी",
        "lat": 25.3176,
        "lon": 82.9739,
        "agro_zone": "Eastern Plain Zone",
        "kvk": "KVK Varanasi (Kallipur, Mirzamurad)",
        "major_mandis": ["Pahadia Mandi", "Chandpur Mandi"],
    },
    "Prayagraj": {
        "name": "Prayagraj",
        "hi_name": "प्रयागराज",
        "lat": 25.4358,
        "lon": 81.8463,
        "agro_zone": "Central / Vindhyan Transition",
        "kvk": "KVK Prayagraj (SHUATS / Naini)",
        "major_mandis": ["Mundera Mandi", "Jhunsi Mandi"],
    },
    "Agra": {
        "name": "Agra",
        "hi_name": "आगरा",
        "lat": 27.1767,
        "lon": 78.0081,
        "agro_zone": "South Western Semi-Arid Zone",
        "kvk": "KVK Bichpuri, Agra",
        "major_mandis": ["Sikandra Mandi", "Khandoli Mandi"],
    },
    "Kanpur Nagar": {
        "name": "Kanpur Nagar",
        "hi_name": "कानपुर नगर",
        "lat": 26.4499,
        "lon": 80.3319,
        "agro_zone": "Central Plain Zone",
        "kvk": "KVK Daleep Nagar, Kanpur",
        "major_mandis": ["Chakarpur Mandi", "Naubasta Mandi"],
    },
    "Gorakhpur": {
        "name": "Gorakhpur",
        "hi_name": "गोरखपुर",
        "lat": 26.7606,
        "lon": 83.3732,
        "agro_zone": "North Eastern Plain Zone",
        "kvk": "KVK Belipar, Gorakhpur",
        "major_mandis": ["Sahjanwa Mandi", "Mahewa Mandi"],
    },
    "Meerut": {
        "name": "Meerut",
        "hi_name": "मेरठ",
        "lat": 28.9845,
        "lon": 77.7064,
        "agro_zone": "Western Plain Zone",
        "kvk": "KVK Hastinapur, Meerut",
        "major_mandis": ["Naveen Mandi Meerut", "Mawana Mandi"],
    },
    "Bareilly": {
        "name": "Bareilly",
        "hi_name": "बरेली",
        "lat": 28.3670,
        "lon": 79.4304,
        "agro_zone": "Mid Western Plain Zone",
        "kvk": "KVK IVRI Izatnagar, Bareilly",
        "major_mandis": ["Delapeer Mandi", "Aonla Mandi"],
    },
    "Jhansi": {
        "name": "Jhansi",
        "hi_name": "झांसी",
        "lat": 25.4484,
        "lon": 78.5685,
        "agro_zone": "Bundelkhand Zone",
        "kvk": "KVK Bharari, Jhansi",
        "major_mandis": ["Bhojla Mandi", "Mauranipur Mandi"],
    },
    "Ayodhya": {
        "name": "Ayodhya",
        "hi_name": "अयोध्या",
        "lat": 26.7922,
        "lon": 82.1998,
        "agro_zone": "Eastern Plain Zone",
        "kvk": "KVK Masodha, Ayodhya",
        "major_mandis": ["Naveen Mandi Ayodhya", "Rudauli Mandi"],
    },
    "Barabanki": {
        "name": "Barabanki",
        "hi_name": "बाराबंकी",
        "lat": 26.9260,
        "lon": 81.1830,
        "agro_zone": "Central Plain Zone",
        "kvk": "KVK Haidergarh, Barabanki",
        "major_mandis": ["Safedabad Mandi", "Ramnagar Mandi"],
    },
    "Aligarh": {
        "name": "Aligarh",
        "hi_name": "अलीगढ़",
        "lat": 27.8974,
        "lon": 78.0880,
        "agro_zone": "South Western Semi-Arid Zone",
        "kvk": "KVK Chherat, Aligarh",
        "major_mandis": ["Dhani Pur Mandi", "Khair Mandi"],
    },
    "Mathura": {
        "name": "Mathura",
        "hi_name": "मथुरा",
        "lat": 27.4924,
        "lon": 77.6737,
        "agro_zone": "South Western Semi-Arid Zone",
        "kvk": "KVK Veterinary University, Mathura",
        "major_mandis": ["Govardhan Road Mandi", "Kosi Kalan Mandi"],
    },
    "Azamgarh": {
        "name": "Azamgarh",
        "hi_name": "आजमगढ़",
        "lat": 26.0739,
        "lon": 83.1859,
        "agro_zone": "Eastern Plain Zone",
        "kvk": "KVK Kotwa, Azamgarh",
        "major_mandis": ["Mubarakpur Mandi", "Phulpur Mandi"],
    },
    "Sitapur": {
        "name": "Sitapur",
        "hi_name": "सीतापुर",
        "lat": 27.5619,
        "lon": 80.6820,
        "agro_zone": "Central Plain Zone",
        "kvk": "KVK Amberpur, Sitapur",
        "major_mandis": ["Naveen Mandi Sitapur", "Biswan Mandi"],
    },
    "Mirzapur": {
        "name": "Mirzapur",
        "hi_name": "मिर्ज़ापुर",
        "lat": 25.1337,
        "lon": 82.5644,
        "agro_zone": "Vindhyan Zone",
        "kvk": "KVK Barkachha, Mirzapur",
        "major_mandis": ["Pahari Mandi", "Chunar Mandi"],
    },
}


# Reference / Sample UP Mandi rates (Rs. per Quintal) used ONLY when live Agmarknet
# DATA_GOV_API_KEY is not configured or unreachable, and always clearly flagged as sample data.
SAMPLE_MANDI_RECORDS = [
    {"crop": "Tomato", "variety": "Hybrid Local", "mandi": "Alambagh Mandi", "district": "Lucknow", "min_price": 1350, "max_price": 1950, "modal_price": 1680, "trend": [1520, 1590, 1610, 1650, 1710, 1640, 1680]},
    {"crop": "Tomato", "variety": "Desi Red", "mandi": "Pahadia Mandi", "district": "Varanasi", "min_price": 1420, "max_price": 2050, "modal_price": 1760, "trend": [1600, 1620, 1690, 1720, 1740, 1780, 1760]},
    {"crop": "Tomato", "variety": "Hybrid", "mandi": "Mundera Mandi", "district": "Prayagraj", "min_price": 1280, "max_price": 1820, "modal_price": 1580, "trend": [1490, 1510, 1540, 1560, 1600, 1570, 1580]},
    {"crop": "Tomato", "variety": "Hybrid", "mandi": "Chakarpur Mandi", "district": "Kanpur Nagar", "min_price": 1390, "max_price": 1900, "modal_price": 1650, "trend": [1550, 1580, 1620, 1610, 1640, 1660, 1650]},

    {"crop": "Potato", "variety": "Kufri Bahar", "mandi": "Sikandra Mandi", "district": "Agra", "min_price": 1150, "max_price": 1520, "modal_price": 1340, "trend": [1260, 1290, 1300, 1320, 1310, 1330, 1340]},
    {"crop": "Potato", "variety": "Kufri Pukhraj", "mandi": "Alambagh Mandi", "district": "Lucknow", "min_price": 1220, "max_price": 1620, "modal_price": 1440, "trend": [1380, 1390, 1410, 1420, 1430, 1450, 1440]},
    {"crop": "Potato", "variety": "Chipsona", "mandi": "Dhani Pur Mandi", "district": "Aligarh", "min_price": 1280, "max_price": 1680, "modal_price": 1490, "trend": [1410, 1430, 1440, 1460, 1470, 1480, 1490]},
    {"crop": "Potato", "variety": "Local White", "mandi": "Chakarpur Mandi", "district": "Kanpur Nagar", "min_price": 1180, "max_price": 1560, "modal_price": 1380, "trend": [1310, 1330, 1350, 1340, 1370, 1360, 1380]},

    {"crop": "Rice", "variety": "Sarbati / Common", "mandi": "Mahewa Mandi", "district": "Gorakhpur", "min_price": 2180, "max_price": 2480, "modal_price": 2320, "trend": [2240, 2260, 2280, 2290, 2310, 2300, 2320]},
    {"crop": "Rice", "variety": "Basmati 1509", "mandi": "Naveen Mandi Meerut", "district": "Meerut", "min_price": 3150, "max_price": 3780, "modal_price": 3460, "trend": [3320, 3360, 3390, 3410, 3430, 3450, 3460]},
    {"crop": "Rice", "variety": "Sona Masoori", "mandi": "Pahadia Mandi", "district": "Varanasi", "min_price": 2350, "max_price": 2720, "modal_price": 2540, "trend": [2480, 2490, 2510, 2520, 2530, 2550, 2540]},
    {"crop": "Rice", "variety": "Common Paddy", "mandi": "Naveen Mandi Ayodhya", "district": "Ayodhya", "min_price": 2160, "max_price": 2410, "modal_price": 2290, "trend": [2210, 2230, 2250, 2270, 2260, 2280, 2290]},

    {"crop": "Chilli", "variety": "Green Teja", "mandi": "Pahadia Mandi", "district": "Varanasi", "min_price": 3600, "max_price": 4650, "modal_price": 4150, "trend": [3900, 3980, 4020, 4100, 4080, 4120, 4150]},
    {"crop": "Chilli", "variety": "G4 Green", "mandi": "Safedabad Mandi", "district": "Barabanki", "min_price": 3450, "max_price": 4400, "modal_price": 3920, "trend": [3750, 3810, 3860, 3890, 3900, 3910, 3920]},
    {"crop": "Chilli", "variety": "Dry Red", "mandi": "Bhojla Mandi", "district": "Jhansi", "min_price": 11200, "max_price": 13800, "modal_price": 12450, "trend": [12100, 12180, 12250, 12300, 12400, 12420, 12450]},

    {"crop": "Cotton", "variety": "Narma Medium Staple", "mandi": "Govardhan Road Mandi", "district": "Mathura", "min_price": 6650, "max_price": 7350, "modal_price": 7020, "trend": [6890, 6920, 6960, 6980, 7000, 7010, 7020]},
    {"crop": "Cotton", "variety": "Desi Cotton", "mandi": "Dhani Pur Mandi", "district": "Aligarh", "min_price": 6520, "max_price": 7180, "modal_price": 6890, "trend": [6780, 6800, 6830, 6850, 6870, 6880, 6890]},
]
