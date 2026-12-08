from typing import Dict, Tuple
import httpx

from app.config import get_settings


LANGUAGE_NAMES = {
    "en": "English",
    "hi": "Hindi (simple everyday Hindustani in Devanagari script)",
    "te": "Telugu (simple everyday Telugu script)",
}


OFFLINE_FAQ: Dict[str, Dict[str, str]] = {
    "yellow": {
        "en": (
            "Yellowing tomato leaves usually happen due to one of 4 causes:\n"
            "1. **Waterlogging or irregular watering**: Check if soil stays soggy; drain excess water.\n"
            "2. **Nitrogen or Magnesium deficiency**: If older bottom leaves turn uniformly yellow, apply well-rotted compost or balanced nitrogen top-dressing.\n"
            "3. **Early Blight / Fungal spots**: If yellow rings surround dark brown spots, remove affected lower leaves and consult your KVK for copper/mancozeb spray.\n"
            "4. **Whitefly / Leaf Curl Virus**: Check leaf undersides for tiny white insects.\n\n"
            "Tip: Upload a photo in **Crop Disease Detection** for leaf analysis."
        ),
        "hi": (
            "टमाटर की पत्तियाँ पीली पड़ने के 4 मुख्य कारण हो सकते हैं:\n"
            "1. **जलभराव या अनियमित सिंचाई**: खेत में पानी न रुकने दें, नाली साफ रखें।\n"
            "2. **नाइट्रोजन या मैग्नीशियम की कमी**: यदि नीचे की पुरानी पत्तियाँ पूरी पीली हो रही हैं, तो सड़ी गोबर की खाद या संतुलित नाइट्रोजन दें।\n"
            "3. **अगेती झुलसा (Early Blight)**: यदि भूरे धब्बों के चारों ओर पीला घेरा है, तो संक्रमित पत्तियाँ हटाएँ और नजदीकी कृषि विज्ञान केंद्र (KVK) की सलाह से फफूँदनाशी उपयोग करें।\n"
            "4. **सफेद मक्खी**: पत्ती के नीचे छोटे सफेद कीड़े देखें।\n\n"
            "सुझाव: पत्तियों की जांच के लिए **फसल रोग जांच (Crop Disease Detection)** में फोटो अपलोड करें।"
        ),
        "te": (
            "టమాటా ఆకులు పసుపు రంగులోకి మారడానికి 4 ప్రధాన కారణాలు ఉండవచ్చు:\n"
            "1. **నీరు నిలవడం లేదా అసమాన తడి**: పొలంలో అదనపు నీరు నిలవకుండా కాలువలు శుభ్రంగా ఉంచండి.\n"
            "2. **నత్రజని లేదా మెగ్నీషియం లోపం**: కింది పాత ఆకులు పసుపుగా మారితే పశువుల ఎరువు లేదా సమతుల్య నత్రజని వేయండి.\n"
            "3. **ఆకు మచ్చ తెగులు (Early Blight)**: గోధుమ రంగు మచ్చల చుట్టూ పసుపు వలయం ఉంటే ఆ ఆకులను తొలగించి KVK సలహా తీసుకోండి.\n"
            "4. **తెల్లదోమ**: ఆకు అడుగున చిన్న తెల్ల కీటకాలను గమనించండి.\n\n"
            "సూచన: ఖచ్చితమైన పరిశీలన కోసం **పంట వ్యాధి గుర్తింపు** లో ఫోటో అప్‌లోడ్ చేయండి."
        ),
    },
    "water": {
        "en": (
            "Practical ways to save irrigation water in Uttar Pradesh:\n"
            "1. **Irrigate early morning or evening** to cut evaporation loss.\n"
            "2. **Mulching**: Spread wheat/paddy straw or dry leaves between crop rows (saves 25–35% moisture).\n"
            "3. **Alternate furrow or Drip irrigation** for vegetables (Tomato, Chilli, Potato).\n"
            "4. **Check 7-day forecast first**: Skip irrigation if rain is forecast in the next 48 hours."
        ),
        "hi": (
            "सिंचाई का पानी बचाने के आसान तरीके:\n"
            "1. **सुबह या शाम को सिंचाई करें** ताकि धूप से पानी भाप बनकर न उड़े।\n"
            "2. **मल्चिंग (पलवार)**: पौधों की कतारों के बीच पुआल या सूखे पत्ते बिछाएँ, इससे 25–35% नमी बचती है।\n"
            "3. **मेड़-नाली या ड्रिप सिंचाई**: टमाटर, मिर्च और आलू में ड्रिप या एक-मेड़ छोड़कर सिंचाई करें।\n"
            "4. **मौसम देखें**: अगले 2 दिन में बारिश का अनुमान हो तो सिंचाई टाल दें।"
        ),
        "te": (
            "సాగునీటిని ఆదా చేయడానికి సులభమైన మార్గాలు:\n"
            "1. **ఉదయం లేదా సాయంత్రం తడి పెట్టండి**: ఎండ వేడికి నీరు ఆవిరవడం తగ్గుతుంది.\n"
            "2. **మల్చింగ్ (గడ్డి కప్పడం)**: మొక్కల వరుసల మధ్య ఎండుగడ్డి పరచడం వల్ల 25–35% తేమ నిలుస్తుంది.\n"
            "3. **డ్రిప్ లేదా బోదె పద్ధతి**: టమాటా, మిరప, బంగాళదుంపలో డ్రిప్ వాడండి.\n"
            "4. **వాతావరణం చూడండి**: రాబోయే 48 గంటల్లో వర్షం ఉంటే తడి పెట్టకండి."
        ),
    },
    "rain": {
        "en": (
            "Precautions during heavy rainfall:\n"
            "1. Open bunds and field drainage channels immediately so water does not stagnate.\n"
            "2. Do NOT spray fertilizers or pesticides before or during rain (they wash away).\n"
            "3. Stake Tomato and Chilli plants so wind + wet soil do not lodge them.\n"
            "4. After rain stops, inspect crops for fungal blight, wilt, and root rot."
        ),
        "hi": (
            "तेज बारिश के समय जरूरी सावधानियाँ:\n"
            "1. खेत के मेड़ और जल निकासी की नालियाँ तुरंत खोलें ताकि पानी जमा न हो।\n"
            "2. बारिश के पहले या दौरान खाद या कीटनाशक का छिड़काव न करें।\n"
            "3. टमाटर व मिर्च के पौधों को बांस/डंडे से सहारा दें ताकि वे गिरें नहीं।\n"
            "4. बारिश रुकने के बाद झुलसा और जड़ गलन रोग की जांच करें।"
        ),
        "te": (
            "భారీ వర్షాల సమయంలో తీసుకోవాల్సిన జాగ్రత్తలు:\n"
            "1. పొలంలో నీరు నిలవకుండా గట్లు మరియు నీటి పారుదల కాలువలు వెంటనే తెరవండి.\n"
            "2. వర్షం ముందు లేదా సమయంలో ఎరువులు, పురుగుమందులు పిచికారీ చేయవద్దు.\n"
            "3. టమాటా, మిరప మొక్కలు పడిపోకుండా కర్రలతో ఆసరా ఇవ్వండి.\n"
            "4. వర్షం తగ్గిన తర్వాత తెగులు మరియు వేరు కుళ్ళు లక్షణాలను గమనించండి."
        ),
    },
    "soil": {
        "en": (
            "How to improve soil fertility naturally and affordably:\n"
            "1. Get a **Soil Health Card** test at your district KVK before buying fertilizers.\n"
            "2. Apply **4–5 tonnes/acre well-rotted FYM or compost** before sowing.\n"
            "3. Rotate cereals (Rice/Wheat) with **pulses (Moong, Urad, Chana)** or green manure (Dhaincha).\n"
            "4. Never burn crop residue — decompose it in the field to retain organic carbon and earthworms."
        ),
        "hi": (
            "मिट्टी की उर्वरा शक्ति बढ़ाने के कारगर उपाय:\n"
            "1. खाद खरीदने से पहले अपने नजदीकी KVK या लैब से **मृदा स्वास्थ्य कार्ड (Soil Health Card)** बनवाएँ।\n"
            "2. बुवाई से पहले प्रति एकड़ **4–5 टन सड़ी गोबर की खाद या कम्पोस्ट** मिलाएँ।\n"
            "3. धान-गेहूँ के साथ **दलहन फसलें (मूंग, उड़द, चना)** या ढैंचा हरी खाद का फसल चक्र अपनाएँ।\n"
            "4. पराली कभी न जलाएँ — उसे खेत में सड़ाने से केंचुए और जीवांश कार्बन बढ़ते हैं।"
        ),
        "te": (
            "నేల సారాన్ని పెంచే సులభమైన పద్ధతులు:\n"
            "1. ఎరువులు వేసే ముందు మీ జిల్లా KVK వద్ద **భూసార పరీక్ష (Soil Health Card)** చేయించండి.\n"
            "2. విత్తే ముందు ఎకరాకు **4–5 టన్నుల బాగా మాగిన పశువుల ఎరువు లేదా వర్మీ కంపోస్ట్** వేయండి.\n"
            "3. వరి/గోధుమ తర్వాత **పెసర, మినుము, శనగ** వంటి పప్పుధాన్యాలతో పంట మార్పిడి చేయండి.\n"
            "4. పంట వ్యర్థాలను కాల్చకుండా భూమిలో కలిపితే సేంద్రీయ కర్బనం పెరుగుతుంది."
        ),
    },
    "mandi": {
        "en": (
            "How to compare mandi prices before selling:\n"
            "1. Open the **Mandi Prices** page in KisanMitra AI.\n"
            "2. Filter by your crop (e.g., Tomato, Potato, Rice) and compare **Modal Price** across nearby districts.\n"
            "3. Subtract transport cost per quintal before choosing a farther mandi.\n"
            "4. Check the 7-day trend chart and check whether live Agmarknet or reference prices are shown."
        ),
        "hi": (
            "मंडी भाव की तुलना करने का सही तरीका:\n"
            "1. KisanMitra AI में **मंडी भाव (Mandi Prices)** पेज खोलें।\n"
            "2. अपनी फसल चुनें और आसपास के जिलों का **मॉडल भाव (Modal Price)** तुलना करें।\n"
            "3. दूसरी मंडी जाने से पहले प्रति क्विंटल किराया/ढुलाई खर्च जरूर घटाकर देखें।\n"
            "4. 7-दिन के भाव ग्राफ को देखकर बेचने का सही समय तय करें।"
        ),
        "te": (
            "మండి ధరలను పోల్చి చూసే విధానం:\n"
            "1. KisanMitra AI లో **మండి ధరలు (Mandi Prices)** పేజీని తెరవండి.\n"
            "2. మీ పంటను ఎంచుకుని సమీప జిల్లాల **మోడల్ ధర (Modal Price)** ను పోల్చండి.\n"
            "3. దూరపు మండికి వెళ్లే ముందు క్వింటాల్‌కు రవాణా ఖర్చును లెక్కించండి.\n"
            "4. 7 రోజుల ధర ట్రెండ్ చార్ట్ చూసి సరైన సమయంలో అమ్మండి."
        ),
    },
}


def _offline_reply(message: str, language: str, district: str) -> str:
    q = message.lower()
    if any(k in q for k in ["yellow", "पीली", "पीला", "पत्त", "పసుపు", "ఆకు", "tomato", "टमाटर", "టమాటా"]):
        return OFFLINE_FAQ["yellow"][language]
    if any(k in q for k in ["water", "irrigat", "पानी", "सिंच", "నీరు", "తడి", "నీటి"]):
        return OFFLINE_FAQ["water"][language]
    if any(k in q for k in ["rain", "flood", "बारिश", "वर्षा", "जलभराव", "వర్ష", "వరద"]):
        return OFFLINE_FAQ["rain"][language]
    if any(k in q for k in ["soil", "fertil", "compost", "मिट्टी", "खाद", "उर्वर", "నేల", "ఎరువు", "భూసార"]):
        return OFFLINE_FAQ["soil"][language]
    if any(k in q for k in ["mandi", "price", "market", "sell", "मंडी", "भाव", "बाजार", "మండి", "ధర"]):
        return OFFLINE_FAQ["mandi"][language]

    defaults = {
        "en": (
            f"Namaste! I am KisanMitra AI (Guided Offline Advisory Mode for {district}, UP). "
            "You can ask me about yellow tomato leaves, saving irrigation water, heavy rainfall precautions, "
            "improving soil fertility, or comparing mandi prices. For full generative AI answers, configure `GEMINI_API_KEY` in `backend/.env`."
        ),
        "hi": (
            f"नमस्ते! मैं किसानमित्र AI हूँ ({district}, उत्तर प्रदेश के लिए ऑफलाइन सलाह मोड)। "
            "आप मुझसे टमाटर की पीली पत्तियों, सिंचाई का पानी बचाने, तेज बारिश से बचाव, मिट्टी की उर्वरता बढ़ाने, "
            "या मंडी भाव की तुलना के बारे में पूछ सकते हैं। लाइव Gemini AI के लिए `backend/.env` में `GEMINI_API_KEY` जोड़ें।"
        ),
        "te": (
            f"నమస్కారం! నేను కిసాన్‌మిత్ర AI ({district}, ఉత్తరప్రదేశ్ ఆఫ్‌లైన్ సలహా మోడ్). "
            "మీరు టమాటా ఆకులు పసుపు రంగులోకి మారడం, నీటి ఆదా, భారీ వర్ష జాగ్రత్తలు, నేల సారం పెంచడం లేదా మండి ధరల గురించి అడగవచ్చు. "
            "లైవ్ Gemini AI కోసం `backend/.env` లో `GEMINI_API_KEY` సెట్ చేయండి."
        ),
    }
    return defaults[language]


async def ask_farming_assistant(
    message: str,
    language: str = "en",
    district: str = "Lucknow",
) -> Tuple[str, str]:
    settings = get_settings()
    lang_code = language if language in LANGUAGE_NAMES else "en"

    if settings.gemini_api_key:
        system_prompt = (
            f"You are KisanMitra AI, a practical, empathetic agricultural advisor helping small and marginal farmers "
            f"in {district}, Uttar Pradesh, India. "
            f"Respond strictly in {LANGUAGE_NAMES[lang_code]}. "
            "Use simple, farmer-friendly wording without complex jargon. Give actionable, safe steps. "
            "For chemical pesticides or fertilizers, advise verifying exact dose with local KVK or Soil Health Card. "
            "Keep answers concise (4-6 bullet points max) so farmers can listen via text-to-speech."
        )
        # Try official google-genai SDK first, fallback to Gemini REST API
        try:
            from google import genai  # type: ignore

            client = genai.Client(api_key=settings.gemini_api_key)
            interaction = client.interactions.create(
                model=settings.gemini_model,
                input=message,
                system_instruction=system_prompt,
            )
            text = getattr(interaction, "output_text", None)
            if text:
                return text.strip(), f"gemini_live ({settings.gemini_model})"
        except Exception:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/interactions"
                headers = {
                    "Content-Type": "application/json",
                    "x-goog-api-key": settings.gemini_api_key,
                }
                body = {
                    "model": settings.gemini_model,
                    "input": message,
                    "system_instruction": system_prompt,
                }
                async with httpx.AsyncClient(timeout=15.0) as client:
                    resp = await client.post(url, headers=headers, json=body)
                    resp.raise_for_status()
                    data = resp.json()
                outputs = data.get("outputs") or []
                texts = [o.get("text", "") for o in outputs if o.get("type") == "text"]
                combined = "\n".join(t for t in texts if t).strip()
                if combined:
                    return combined, f"gemini_live_rest ({settings.gemini_model})"
            except Exception as exc:
                reply = _offline_reply(message, lang_code, district)
                return reply, f"guided_offline_fallback ({type(exc).__name__})"

    return _offline_reply(message, lang_code, district), "guided_offline"
