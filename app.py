import json
import os
import re
import calendar
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import requests
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types
from streamlit_js_eval import get_geolocation

from dataclasses import dataclass, asdict
import uuid

DATA_FILE = Path(__file__).resolve().parent / "schedules.json"

@dataclass
class Schedule:
    id: str
    title: str
    location: str
    departure_location: str
    date: str
    start_time: str
    departure_time: str
    travel_minutes: int
    buffer_minutes: int
    preparation_minutes: int
    mobility_mode: str
    memo: str = ""

    @classmethod
    def create(cls, **kwargs):
        return cls(id=str(uuid.uuid4())[:8], **kwargs)

def load_schedules():
    if not DATA_FILE.exists():
        return []
    raw = json.loads(DATA_FILE.read_text(encoding="utf-8") or "[]")
    return [Schedule(**item) for item in raw]

def _save_all(items):
    DATA_FILE.write_text(
        json.dumps([asdict(x) for x in items], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

def add_schedule(schedule):
    items = load_schedules()
    items.append(schedule)
    _save_all(items)

def update_schedule(schedule_id, **fields):
    items = load_schedules()
    for i, item in enumerate(items):
        if item.id == schedule_id:
            data = asdict(item)
            data.update(fields)
            items[i] = Schedule(**data)
            break
    _save_all(items)

def delete_schedule(schedule_id):
    items = [x for x in load_schedules() if x.id != schedule_id]
    _save_all(items)from models.schedule import Schedule
from services.schedule_service import load_schedules, add_schedule, update_schedule, delete_schedule

st.set_page_config(page_title="OnTime", page_icon="⏰", layout="wide", initial_sidebar_state="expanded")
load_dotenv(dotenv_path=Path(__file__).resolve().parent / ".env", override=False)

# OnTime 웜 베이지 색상 체계
BG = "#FBF9F5"
PRIMARY = "#B69A82"
DARK = "#806B5C"
TEXT = "#5B514A"
BORDER = "#EAE2D9"
LIGHT = "#F6F0E9"
GREEN = "#A9BEA2"
MOBILITY = {"walk": "도보", "bicycle": "자전거", "scooter": "킥보드", "car": "자동차"}
LABEL_TO_MOBILITY = {v: k for k, v in MOBILITY.items()}
BUFFER_OPTIONS = [5, 10, 15, 20, 30, 45, 60]
WEEKDAYS = ["월", "화", "수", "목", "금", "토", "일"]
MAX_TEXT_LEN = 100
KST = ZoneInfo("Asia/Seoul")

UNREALISTIC_PATTERN = re.compile(
    r"(수성|금성|화성|목성|토성|천왕성|해왕성|명왕성|달나라|우주|은하계|안드로메다|블랙홀|외계|"
    r"이세계|천국|지옥|용궁|무릉도원|아틀란티스|호그와트|타임머신|과거여행|미래여행|차원|텔레포트|"
    r"비트코인|주식|로또|도박|[ㄱ-ㅎㅏ-ㅣ]{2,})"
)


def now_kst():
    return datetime.now(KST)


def check_unrealistic_input(title="", location="", departure=""):
    combined = f"{title} {location} {departure}".strip()
    if not combined:
        return False, ""

    match = UNREALISTIC_PATTERN.search(combined)
    if match:
        return True, f"비현실적이거나 이동 불가능한 키워드('{match.group(0)}')가 감지되었습니다. 실제 지구상의 일정과 장소를 입력해 주세요."

    client = get_gemini_client()
    if client is not None:
        try:
            judge_prompt = (
                "너는 일정 관리 서비스의 입력 현실성 검증기다. "
                "주어진 일정 이름, 출발지, 목적지가 현대 지구상에서 사람이 실제로 이동하여 수행할 수 있는 현실적인 일정인지 판별하라. "
                "우주/타 행성(목성, 화성 등), 판타지/가상 공간(호그와트, 용궁 등), 시간여행, 장난성 불가능 일정이면 realistic을 false로 반환하라. "
                "학교, 역, 카페, 회사, 병원, 일반 지명 등 현실적인 장소라면 true로 반환하라. "
                '반드시 JSON만 반환: {"realistic": true 또는 false, "reason": "차단 시 짧은 한국어 사유"}'
            )
            query = f"일정: {title or '미입력'} / 출발지: {departure or '미입력'} / 목적지: {location or '미입력'}"
            res = client.models.generate_content(
                model=(os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"),
                contents=query,
                config=types.GenerateContentConfig(
                    system_instruction=judge_prompt,
                    response_mime_type="application/json",
                    temperature=0.0,
                ),
            )
            verdict = json.loads(res.text or "{}")
            if isinstance(verdict, dict) and verdict.get("realistic") is False:
                reason = verdict.get("reason") or "현실적으로 이동 가능한 일정이나 장소가 아닙니다."
                return True, f"AI 현실성 검증 차단: {reason}"
        except Exception:
            pass

    return False, ""


st.markdown(f"""
<style>
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {{
    background:{BG} !important; color:{TEXT} !important;
    font-family:"Pretendard","Malgun Gothic",sans-serif;
}}
[data-testid="stHeader"] {{ background:rgba(251,249,245,.96) !important; }}
h1,h2,h3,h4,h5,h6 {{ color:{DARK} !important; font-weight:700 !important; }}
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stMarkdownContainer"] span,
[data-testid="stCaptionContainer"], label, legend {{ color:{TEXT} !important; }}
[data-testid="stCaptionContainer"] {{ color:#81766D !important; font-size:.94rem !important; }}

[data-testid="stSidebar"], [data-testid="stSidebar"] > div {{ background:#F3EEE8 !important; }}
[data-testid="stSidebar"] * {{ color:{TEXT} !important; }}

.stTextInput input, .stTextArea textarea, .stNumberInput input,
[data-baseweb="input"] input, [data-baseweb="textarea"] textarea,
[data-testid="stDateInput"] input, [data-testid="stTimeInput"] input {{
    background:#FFFEFC !important; color:#5B514A !important;
    -webkit-text-fill-color:#5B514A !important;
    border:1px solid #D9CEC3 !important; border-radius:9px !important; font-size:1rem !important;
}}
.stTextInput input::placeholder, .stTextArea textarea::placeholder,
[data-baseweb="input"] input::placeholder, [data-baseweb="textarea"] textarea::placeholder {{
    color:#958A80 !important; -webkit-text-fill-color:#958A80 !important; opacity:1 !important;
}}
[data-baseweb="select"] > div {{ background:#FFFEFC !important; color:#5B514A !important; border-color:#D9CEC3 !important; }}
[data-baseweb="popover"], [data-baseweb="menu"], [role="listbox"] {{ background:#FFFEFC !important; color:#5B514A !important; }}
[role="option"] {{ background:#FFFEFC !important; color:#5B514A !important; }}
[role="option"]:hover, [role="option"][aria-selected="true"] {{ background:#F3EDE6 !important; color:#5B514A !important; }}

input[type="radio"], input[type="checkbox"] {{ accent-color:#B69A82 !important; }}
[data-testid="stRadio"] [role="radio"][aria-checked="true"] {{ background:#F0E8DF !important; border-color:#BDA894 !important; }}
[data-testid="stCheckbox"] [data-baseweb="checkbox"] > div {{ background:#F7F2EC !important; border-color:#CDBEAF !important; }}
[data-testid="stSlider"] [data-baseweb="slider"] div {{ background-color:#C7B29D !important; }}

.stButton>button, .stDownloadButton>button, .stFormSubmitButton>button {{
    border-radius:11px !important; border:1px solid #D9CEC3 !important;
    background:#F7F2EC !important; color:#756458 !important;
    font-weight:650 !important; min-height:2.65rem;
}}
.stButton>button:hover, .stDownloadButton>button:hover {{
    background:#EFE6DC !important; border-color:#C9B6A3 !important; color:#6D594A !important;
}}
.stButton>button[kind="primary"], .stFormSubmitButton>button[kind="primary"] {{
    background:#78869A !important;
    border:1px solid #78869A !important;
    color:#FFFFFF !important;
    -webkit-text-fill-color:#FFFFFF !important;
}}
.stButton>button[kind="primary"]:hover, .stFormSubmitButton>button[kind="primary"]:hover {{
    background:#68788E !important;
    border-color:#68788E !important;
    color:#FFFFFF !important;
    -webkit-text-fill-color:#FFFFFF !important;
}}
div[data-testid="stMetric"] {{ background:#FFFEFC !important; border:1px solid {BORDER} !important; padding:14px; border-radius:15px; }}
div[data-testid="stMetric"] label, div[data-testid="stMetric"] [data-testid="stMetricValue"],
div[data-testid="stMetric"] [data-testid="stMetricDelta"] {{ color:{TEXT} !important; }}
div[data-testid="stExpander"] {{ background:#FFFEFC !important; border:1px solid #E5DCD2 !important; border-radius:13px; }}
div[data-testid="stExpander"] summary, div[data-testid="stExpander"] summary span {{ color:{DARK} !important; font-weight:650 !important; }}
.ontime-card {{ background:#FFFEFC !important; color:{TEXT} !important; border:1px solid {BORDER} !important; border-radius:16px; padding:16px 18px; margin:7px 0; font-size:1rem; line-height:1.7; }}
.ontime-card b {{ color:{DARK} !important; font-size:1.08rem; }}
.ontime-muted {{ color:#81766D !important; font-size:.92rem; }}
.ontime-pill {{ display:inline-block; background:#F3EAE0 !important; color:#806B5C !important; border-radius:20px; padding:3px 10px; font-size:.84rem; font-weight:650; }}
[data-testid="stAlert"] {{ background:#F6F1EA !important; border:1px solid #E7DDD2 !important; }}
[data-testid="stAlert"], [data-testid="stAlert"] p, [data-testid="stAlert"] span {{ color:{TEXT} !important; }}
.stCode, pre, code {{ color:#5B514A !important; background:#F7F3EE !important; }}
hr {{ border-color:#EAE2D9 !important; }}
</style>
""", unsafe_allow_html=True)


def get_gemini_client():
    key = os.getenv("GEMINI_API_KEY", "").strip() or os.getenv("GOOGLE_API_KEY", "").strip()
    if not key:
        try:
            key = str(st.secrets.get("GEMINI_API_KEY", "") or st.secrets.get("GOOGLE_API_KEY", "")).strip()
        except Exception:
            key = ""
    return genai.Client(api_key=key) if key else None


def test_gemini_connection():
    client = get_gemini_client()
    if client is None:
        raise RuntimeError("Gemini API 키를 찾지 못했습니다. .env 또는 Streamlit Secrets에 GEMINI_API_KEY를 설정해 주세요.")
    model_name = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"
    response = client.models.generate_content(
        model=model_name,
        contents="연결 확인입니다. '연결 성공'이라고 짧게 답하세요.",
        config=types.GenerateContentConfig(temperature=0, max_output_tokens=20),
    )
    if not (response.text or "").strip():
        raise RuntimeError("API 응답이 비어 있습니다. 모델 설정을 확인해 주세요.")
    return model_name


def reverse_geocode_coords(lat, lon):
    url = "https://nominatim.openstreetmap.org/reverse"
    params = {
        "lat": lat,
        "lon": lon,
        "format": "json",
        "accept-language": "ko",
    }
    headers = {"User-Agent": "OnTime-WebApp/1.0"}
    resp = requests.get(url, params=params, headers=headers, timeout=6)
    resp.raise_for_status()
    data = resp.json()
    addr = data.get("address", {})
    parts = [
        addr.get("city") or addr.get("county") or "",
        addr.get("suburb") or addr.get("borough") or addr.get("town") or addr.get("village") or "",
        addr.get("road") or addr.get("amenity") or addr.get("building") or "",
    ]
    short_addr = " ".join(p for p in parts if p).strip()
    return (short_addr or data.get("display_name", f"{round(lat, 4)}, {round(lon, 4)}"))[:MAX_TEXT_LEN]


def geocode_place(place_name):
    url = "https://nominatim.openstreetmap.org/search"
    params = {
        "q": place_name,
        "format": "json",
        "limit": 1,
        "countrycodes": "kr",
    }
    headers = {"User-Agent": "OnTime-WebApp/1.0"}
    resp = requests.get(url, params=params, headers=headers, timeout=6)
    resp.raise_for_status()
    results = resp.json()
    if not results:
        raise ValueError(f"'{place_name}'의 위치 좌표를 찾을 수 없습니다. (예: 강릉역, 가톨릭관동대학교)")
    return round(float(results[0]["lat"]), 5), round(float(results[0]["lon"]), 5)


def estimate_route_minutes(departure_name, destination_name, mobility_code, dep_coords_override=None):
    if dep_coords_override:
        dep_lat, dep_lon = round(dep_coords_override[0], 5), round(dep_coords_override[1], 5)
    else:
        dep_lat, dep_lon = geocode_place(departure_name)
    dst_lat, dst_lon = geocode_place(destination_name)

    osrm_url = f"http://router.project-osrm.org/route/v1/driving/{dep_lon},{dep_lat};{dst_lon},{dst_lat}"
    resp = requests.get(osrm_url, params={"overview": "false"}, timeout=6)
    resp.raise_for_status()
    data = resp.json()

    if data.get("code") != "Ok" or not data.get("routes"):
        raise ValueError("두 좌표 간의 이동 경로를 계산할 수 없습니다.")

    route = data["routes"][0]
    distance_km = round(route["distance"] / 1000.0, 2)
    car_minutes = max(1, round(route["duration"] / 60.0))

    if mobility_code == "car":
        est_minutes = car_minutes
    elif mobility_code == "walk":
        est_minutes = max(1, round((distance_km / 4.0) * 60))
    elif mobility_code == "bicycle":
        est_minutes = max(1, round((distance_km / 15.0) * 60))
    elif mobility_code == "scooter":
        est_minutes = max(1, round((distance_km / 18.0) * 60))
    else:
        est_minutes = car_minutes
