# KisanMitra AI — REST API Reference

Base URL (local development): `http://127.0.0.1:8000`
Interactive OpenAPI Docs: `http://127.0.0.1:8000/docs`

All protected routes require:
```
Authorization: Bearer <access_token>
```

## Health & System
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/health` | Public | Liveness check |
| `GET` | `/api/system/status` | Public | Reports DB backend, ML weights status (trained vs demo mode), Weather API, Mandi API, and Gemini AI status |
| `GET` | `/api/districts` | Public | Lists Uttar Pradesh districts with agro-climatic zones, KVK centers, and major mandis |

## Authentication & Profile
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/api/auth/register` | Public | Register a new farmer account |
| `POST` | `/api/auth/login` | Public | Authenticate via phone/email & password |
| `GET` | `/api/auth/me` | Bearer | Get current farmer profile |
| `PUT` | `/api/auth/me` | Bearer | Update name, email, UP district, village, farm size, language, units, voice auto-read |

## Dashboard
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/api/dashboard/summary` | Bearer | Returns farmer summary, crops, health counts, recent scans, live weather, alerts, and mandi highlights |

## AI Crop Disease Detection
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/api/disease/analyze` | Bearer | Multipart form (`crop_type`, `image`). Preprocesses with OpenCV and classifies with MobileNetV2 (or transparent Demo Mode). Persists scan. |
| `GET` | `/api/disease/history` | Bearer | List scans (`?crop=...&search=...`) |
| `PATCH` | `/api/disease/history/{scan_id}` | Bearer | Save farmer follow-up observation |
| `DELETE` | `/api/disease/history/{scan_id}` | Bearer | Delete scan record |
| `POST` | `/api/disease/consult` | Bearer | Submit KVK / Agricultural Expert verification request |
| `GET` | `/api/disease/consult` | Bearer | List submitted expert consultation requests |

## Weather & Crop Risk
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/api/weather?district=Lucknow` | Bearer | Live meteorological data & 7-day forecast from Open-Meteo + UP crop risk alerts |

## Smart Mandi Prices
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/api/mandi?crop=Tomato&district=All&search=` | Bearer | Live Agmarknet (`DATA_GOV_API_KEY`) or clearly flagged Sample/Reference UP mandi rates |

## Soil & Crop Health Advisor
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/api/soil/advise` | Bearer | Evaluates soil type, pH, N/P/K levels & generates deficiency, fertilizer, rotation, and lab-test guidance |
| `GET` | `/api/soil/history` | Bearer | Returns farmer's saved soil assessments |

## AI Farming Assistant
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/api/assistant/chat` | Bearer | Multilingual chat (`en`, `hi`, `te`) backed by Gemini API or Guided Offline Advisory |
| `GET` | `/api/assistant/history` | Bearer | Returns persisted chat history |
| `DELETE` | `/api/assistant/history` | Bearer | Clears farmer chat history |

## My Crops
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/api/crops` | Bearer | List registered crops |
| `POST` | `/api/crops` | Bearer | Register a new crop & sowing date |
| `PUT` | `/api/crops/{crop_id}` | Bearer | Update crop health status or details |
| `DELETE` | `/api/crops/{crop_id}` | Bearer | Delete crop record |
