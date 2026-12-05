# F1 텔레메트리 추출 스크립트 (FastF1)
# 아래 4줄만 바꿔서 쓰면 돼요.
YEAR = 2026          # 연도
GP = "Qatar"         # 그랑프리 이름 (영어) 예: "Qatar", "Abu Dhabi", "Las Vegas"
SESSION = "Q"        # FP1, FP2, FP3, Q(예선), SQ(스프린트 예선), S(스프린트), R(레이스)
DRIVER = "RUS"       # 선수 약자 예: RUS, ANT, VER, NOR, LEC, HAM

import os
import fastf1

here = os.path.dirname(os.path.abspath(__file__))
cache = os.path.join(here, "f1_cache")
os.makedirs(cache, exist_ok=True)
fastf1.Cache.enable_cache(cache)


def fmt(td):
    try:
        s = td.total_seconds()
    except Exception:
        return "-"
    if s != s:  # NaN
        return "-"
    m = int(s // 60)
    return f"{m}:{s - m * 60:06.3f}" if m else f"{s:.3f}"


print(f"불러오는 중: {YEAR} {GP} {SESSION} / {DRIVER} ...")
session = fastf1.get_session(YEAR, GP, SESSION)
session.load(laps=True, telemetry=True, weather=False, messages=False)

lap = session.laps.pick_drivers(DRIVER).pick_fastest()
tel = lap.get_telemetry()
tel["Time_s"] = tel["Time"].dt.total_seconds()

cols = [c for c in ["Time_s", "Distance", "Speed", "nGear", "Throttle",
                    "Brake", "DRS", "RPM", "X", "Y"] if c in tel.columns]
name = f"{DRIVER}_{YEAR}_{GP.replace(' ', '')}_{SESSION}"
csv_path = os.path.join(here, name + ".csv")
tel[cols].to_csv(csv_path, index=False, encoding="utf-8-sig")

info = [
    f"세션: {session.event['EventName']} {YEAR} {SESSION}",
    f"선수: {DRIVER}",
    f"랩 번호: {int(lap['LapNumber'])}",
    f"랩 타임: {fmt(lap['LapTime'])}",
    f"S1: {fmt(lap['Sector1Time'])}",
    f"S2: {fmt(lap['Sector2Time'])}",
    f"S3: {fmt(lap['Sector3Time'])}",
    f"타이어: {lap['Compound']}",
    f"최고 속도: {tel['Speed'].max():.0f} km/h",
]
try:
    ci = session.get_circuit_info()
    info.append(f"트랙맵 회전값: {ci.rotation}")
    d = ci.marker_lines if hasattr(ci, "marker_lines") else None
except Exception:
    pass

info_path = os.path.join(here, name + "_info.txt")
with open(info_path, "w", encoding="utf-8") as f:
    f.write("\n".join(info))

print("\n".join(info))
print("\n완료! 아래 두 파일을 Claude에 올려주세요:")
print(csv_path)
print(info_path)
