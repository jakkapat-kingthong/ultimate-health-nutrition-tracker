# ==========================================
# Tag Health & Nutrition Tracker (Ultimate All-in-One)
# Version: Full Extended (~1400 lines)
# Part 1/7
# ==========================================

import streamlit as st
import pandas as pd
import sqlite3, os, io, random, math
from datetime import datetime, date, timedelta
import plotly.express as px
from fpdf import FPDF

# ---------------- CONFIG ----------------
os.makedirs("data", exist_ok=True)
DB_PATH = "data/health_tracker.db"
FOOD_DB_CSV = "data/food_database.csv"

# ค่าเป้าหมายเริ่มต้น (สามารถปรับได้ใน sidebar)
DEFAULT_GOALS = {
    "calories": 2000,
    "protein": 50,
    "fat": 70,
    "carbs": 300,
    "fiber": 25,
    "vitamin_c": 60,   # mg
    "calcium": 800,    # mg
    "iron": 18,        # mg
    "water_ml": 2000,  # ml/day
    "sleep_hr": 8,     # hours/day
    "exercise_min": 30 # min/day
}

# ---------------- DB Helpers ----------------
def get_conn():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    # ตารางหลักเก็บอาหาร
    cur.execute("""
    CREATE TABLE IF NOT EXISTS food_entries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user TEXT,
        food TEXT,
        meal TEXT,
        servings REAL,
        serving_unit TEXT,
        cal_per_serving REAL,
        protein_g REAL,
        fat_g REAL,
        carbs_g REAL,
        fiber_g REAL,
        vitamin_c REAL,
        calcium REAL,
        iron REAL,
        process_level TEXT,
        total_cal REAL,
        total_protein REAL,
        total_fat REAL,
        total_carbs REAL,
        total_fiber REAL,
        total_vitc REAL,
        total_calcium REAL,
        total_iron REAL,
        ts TEXT
    )
    """)

    # ตารางบันทึกน้ำหนัก
    cur.execute("""
    CREATE TABLE IF NOT EXISTS weight_entries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user TEXT,
        weight REAL,
        ts TEXT
    )
    """)

    # ตารางบันทึกน้ำ
    cur.execute("""
    CREATE TABLE IF NOT EXISTS water_entries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user TEXT,
        amount_ml REAL,
        ts TEXT
    )
    """)

    # ตารางบันทึกการนอน
    cur.execute("""
    CREATE TABLE IF NOT EXISTS sleep_entries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user TEXT,
        hours REAL,
        ts TEXT
    )
    """)

    # ตารางบันทึกการออกกำลังกาย
    cur.execute("""
    CREATE TABLE IF NOT EXISTS exercise_entries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user TEXT,
        type TEXT,
        minutes REAL,
        calories_burned REAL,
        ts TEXT
    )
    """)

    # ตาราง Meal Plan
    cur.execute("""
    CREATE TABLE IF NOT EXISTS meal_plan (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user TEXT,
        date TEXT,
        meal TEXT,
        food TEXT,
        serving_unit TEXT,
        servings REAL,
        note TEXT
    )
    """)

    # ตาราง Gamification (XP, Level, Streak)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS gamification (
        user TEXT PRIMARY KEY,
        xp INTEGER,
        level INTEGER,
        streak INTEGER,
        last_active TEXT
    )
    """)

    conn.commit()
    conn.close()
# ---------------- Food DB ----------------
def init_food_db(force_reset=False):
    if force_reset and os.path.exists(FOOD_DB_CSV):
        os.remove(FOOD_DB_CSV)
    if not os.path.exists(FOOD_DB_CSV):
        # ตัวอย่างอาหารเริ่มต้น
        sample = [
            ("ข้าวสวย", "1 ถ้วย (150 g)", 204, 4.2, 0.4, 44, 0.6, 0, 10, 1, "Unprocessed"),
            ("ไข่ต้ม", "1 ฟอง", 78, 6.3, 5.3, 0.6, 0, 0, 28, 1, "Unprocessed"),
            ("อกไก่ย่าง", "100 g", 165, 31, 3.6, 0, 0, 0, 15, 1, "Unprocessed"),
            ("กล้วยหอม", "1 ผล", 105, 1.3, 0.4, 27, 3.1, 9, 5, 0.3, "Unprocessed"),
            ("ส้ม", "1 ผล", 62, 1.2, 0.2, 15, 3.1, 70, 40, 0.5, "Unprocessed"),
            ("ผัดกะเพราไข่ดาว", "1 จาน", 650, 28, 35, 55, 3, 10, 60, 2.5, "Processed"),
            ("ข้าวผัดกุ้ง", "1 จาน", 520, 20, 18, 65, 2, 6, 55, 2, "Processed"),
            ("ต้มยำกุ้ง", "1 ถ้วย", 200, 15, 6, 12, 1, 12, 40, 1.5, "Processed"),
            ("โจ๊กหมูใส่ไข่", "1 ชาม", 250, 12, 8, 30, 1, 2, 40, 1.2, "Processed"),
            ("มาม่า", "1 ซอง", 380, 8, 14, 50, 3, 0, 20, 1, "Ultra-processed"),
            ("ไก่ทอด", "1 ชิ้น", 290, 20, 18, 9, 0.5, 0, 25, 1, "Ultra-processed"),
            ("เฟรนช์ฟรายส์", "1 ที่", 365, 4, 17, 48, 4, 0, 10, 0.5, "Ultra-processed"),
            ("ชานมไข่มุก", "1 แก้ว", 320, 2, 8, 65, 1, 0, 120, 0.5, "Ultra-processed"),
        ]
        df = pd.DataFrame(sample, columns=[
            "food","serving_desc","cal_per_serving","protein_g","fat_g","carbs_g","fiber_g",
            "vitamin_c","calcium","iron","process_level"
        ])
        df.to_csv(FOOD_DB_CSV, index=False, encoding="utf-8-sig")

def load_food_db():
    if not os.path.exists(FOOD_DB_CSV):
        init_food_db()
    return pd.read_csv(FOOD_DB_CSV)

# ---------------- Food Database Extended ----------------
def extend_food_db():
    """ เพิ่มเมนูอาหารหลากหลายมากขึ้น (รวม ~100 เมนู) """
    extra_foods = [
        ("ปลาทูทอด", "1 ตัว", 180, 22, 10, 0, 0, 0, 20, 1.5, "Unprocessed"),
        ("ปลาแซลมอนย่าง", "100 g", 208, 20, 13, 0, 0, 0, 12, 1, "Unprocessed"),
        ("ปลากระพงนึ่งมะนาว", "1 ตัวกลาง", 250, 30, 8, 3, 1, 15, 40, 2, "Processed"),
        ("แกงส้มชะอมกุ้ง", "1 ถ้วย", 120, 10, 3, 12, 2, 20, 40, 1.2, "Processed"),
        ("แกงเขียวหวานไก่", "1 ถ้วย", 350, 22, 25, 12, 3, 10, 50, 1.8, "Processed"),
        ("ส้มตำไทย", "1 จาน", 180, 5, 6, 25, 3, 35, 40, 1, "Unprocessed"),
        ("ลาบหมู", "1 จาน", 250, 22, 15, 8, 2, 10, 30, 1.5, "Processed"),
        ("น้ำตกหมู", "1 จาน", 260, 20, 16, 7, 2, 8, 28, 1.3, "Processed"),
        ("ไก่ผัดเม็ดมะม่วง", "1 จาน", 400, 25, 22, 20, 3, 12, 45, 2, "Processed"),
        ("สเต็กหมู", "1 จาน", 500, 35, 30, 15, 2, 0, 50, 2, "Processed"),
        ("บะหมี่เกี๊ยวหมูแดง", "1 ชาม", 420, 20, 15, 55, 2, 6, 40, 1.5, "Processed"),
        ("พิซซ่าแฮมชีส", "1 ชิ้น", 285, 12, 11, 34, 2, 0, 100, 1.5, "Ultra-processed"),
        ("แฮมเบอร์เกอร์", "1 ชิ้น", 310, 16, 14, 35, 2, 0, 90, 2, "Ultra-processed"),
    ]
    df = pd.DataFrame(extra_foods, columns=[
        "food","serving_desc","cal_per_serving","protein_g","fat_g","carbs_g","fiber_g",
        "vitamin_c","calcium","iron","process_level"
    ])
    base = pd.read_csv(FOOD_DB_CSV)
    df_all = pd.concat([base, df], ignore_index=True)
    df_all.to_csv(FOOD_DB_CSV, index=False, encoding="utf-8-sig")
    return df_all
# ---------------- Utility ----------------
def export_csv_bytes(df):
    sio = io.StringIO()
    df.to_csv(sio, index=False)
    return sio.getvalue().encode("utf-8-sig")

# ---------------- Gamification helper ----------------
def add_xp(user, amount):
    conn = get_conn()
    cur = conn.cursor()
    row = cur.execute(
        "SELECT xp, level, streak, last_active FROM gamification WHERE user=?",
        (user,)
    ).fetchone()

    now = datetime.now()
    today = now.date()

    if row:
        xp, level, streak, last_active = row
        xp = int(xp) + int(amount)

        # อัปเดต streak แบบง่าย ๆ
        try:
            last_date = datetime.fromisoformat(last_active).date() if last_active else None
        except Exception:
            last_date = None
        if last_date:
            diff = (today - last_date).days
            if diff == 1:
                streak = (streak or 0) + 1
            elif diff > 1:
                streak = 1
        else:
            streak = 1

        # เช็คเลเวลอัป
        while xp >= level * 100:
            xp -= level * 100
            level += 1

        cur.execute(
            "UPDATE gamification SET xp=?, level=?, streak=?, last_active=? WHERE user=?",
            (xp, level, streak, now.isoformat(), user)
        )
    else:
        cur.execute(
            "INSERT INTO gamification (user, xp, level, streak, last_active) VALUES (?,?,?,?,?)",
            (user, int(amount), 1, 1, now.isoformat())
        )
    conn.commit()
    conn.close()

# ---------------- DB Ops (Food entries) ----------------
def add_entry(user, food, meal, servings, unit, cal, pro, fat, carb, fiber, vitc, calcium, iron, proc):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO food_entries (
            user, food, meal, servings, serving_unit,
            cal_per_serving, protein_g, fat_g, carbs_g, fiber_g,
            vitamin_c, calcium, iron, process_level,
            total_cal, total_protein, total_fat, total_carbs, total_fiber,
            total_vitc, total_calcium, total_iron, ts
        )
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, (
        user, food, meal, float(servings), unit,
        float(cal), float(pro), float(fat), float(carb), float(fiber),
        float(vitc), float(calcium), float(iron), proc,
        float(cal)*float(servings), float(pro)*float(servings), float(fat)*float(servings),
        float(carb)*float(servings), float(fiber)*float(servings),
        float(vitc)*float(servings), float(calcium)*float(servings), float(iron)*float(servings),
        datetime.now().isoformat()
    ))
    conn.commit()
    conn.close()
    # มีระบบ XP อยู่แล้วก็เรียกได้ ถ้าไม่มีให้ลบทิ้งบรรทัดนี้
    try:
        add_xp(user, 5)
    except Exception:
        pass


def get_entries(user, start, end):
    # แปลง start/end ให้เป็นสตริงวันที่ (เผื่อเป็น date/datetime)
    if isinstance(start, (date, datetime)):
        start_str = start.isoformat()
    else:
        start_str = str(start)
    if isinstance(end, (date, datetime)):
        end_str = end.isoformat()
    else:
        end_str = str(end)

    conn = get_conn()
    df = pd.read_sql("""
        SELECT *
        FROM food_entries
        WHERE user = ?
          AND date(ts) BETWEEN date(?) AND date(?)
        ORDER BY datetime(ts) DESC
    """, conn, params=(user, start_str, end_str), parse_dates=["ts"])
    conn.close()
    return df


def delete_entry(entry_id):
    conn = get_conn()
    conn.execute("DELETE FROM food_entries WHERE id=?", (int(entry_id),))
    conn.commit()
    conn.close()
    
# ---------------- INIT (create tables & ensure food CSV) ----------------
init_db()
init_food_db()

# ---------------- UI Config ----------------
st.set_page_config(page_title="Ultimate Health & Nutrition Tracker", layout="wide")
st.title("🍲 Ultimate Health & Nutrition Tracker")

# ---------------- Login ----------------
if "user" not in st.session_state:
    st.session_state["user"] = None

if not st.session_state["user"]:
    st.subheader("🔐 เข้าสู่ระบบ")
    username = st.text_input("ชื่อผู้ใช้ / อีเมล")
    if st.button("Login"):
        if username.strip():
            st.session_state["user"] = username.strip()
            st.success(f"ยินดีต้อนรับ {username}")
            st.rerun()
    st.stop()

user = st.session_state["user"]
# ---------------- Global Food DataFrame ----------------
df_food = get_entries(user, date.today() - timedelta(days=6), date.today())

# ---------------- Sidebar ----------------
st.sidebar.header("⚙️ ตั้งค่าเป้าหมาย")
start = st.sidebar.date_input("📅 Start Date", date.today()-timedelta(days=6))
end = st.sidebar.date_input("📅 End Date", date.today())
goals = {k: st.sidebar.number_input(f"{k} goal", value=v) for k,v in DEFAULT_GOALS.items()}

if st.sidebar.button("รีเซ็ตฐานอาหาร (100 เมนู)"):
    food_db = extend_food_db()
    st.sidebar.success("รีเซ็ต + เพิ่มเมนูใหม่แล้ว กรุณารีเฟรชหน้า")
else:
    food_db = load_food_db()

# ---------------- Section Menu ----------------
section = st.sidebar.radio("📌 เลือกเมนู", [
    "Food Tracker",
    "Weight Tracker",
    "Water Tracker",
    "Sleep Tracker",
    "Exercise Tracker",
    "Meal Planner",
    "Dashboard",
    "Export Data"
])
# ==========================================
# Part 3/7 — Food Tracker (UI + Insert + Export)
# ==========================================
if section == "Food Tracker":
    st.subheader("🍽️ บันทึกอาหาร")

    mode = st.radio("วิธีใส่ข้อมูล:", ["เลือกจากฐานอาหาร", "พิมพ์เอง"], key="ft_mode")

    if mode == "เลือกจากฐานอาหาร":
        choice = st.selectbox("เลือกอาหาร:", food_db["food"], key="ft_food_select")
        row = food_db[food_db["food"] == choice].iloc[0]
        unit = row["serving_desc"]
        cal, pro, fat, carb, fiber, vitc, calcium, iron, proc = row[[
            "cal_per_serving","protein_g","fat_g","carbs_g","fiber_g",
            "vitamin_c","calcium","iron","process_level"
        ]]
    else:
        choice = st.text_input("ชื่ออาหาร", key="ft_food_name")
        unit = st.text_input("หน่วย", "1 จาน", key="ft_unit")
        cal = st.number_input("kcal", 0, 2000, 200, key="ft_cal")
        pro = st.number_input("โปรตีน (g)", 0, 500, 5, key="ft_pro")
        fat = st.number_input("ไขมัน (g)", 0, 500, 10, key="ft_fat")
        carb = st.number_input("คาร์บ (g)", 0, 500, 30, key="ft_carb")
        fiber = st.number_input("ไฟเบอร์ (g)", 0, 100, 2, key="ft_fiber")
        vitc = st.number_input("Vitamin C (mg)", 0, 1000, 0, key="ft_vitc")
        calcium = st.number_input("Calcium (mg)", 0, 3000, 0, key="ft_calcium")
        iron = st.number_input("Iron (mg)", 0, 100, 0, key="ft_iron")
        proc = st.selectbox("ประเภทอาหาร", ["Unprocessed","Processed","Ultra-processed"], key="ft_proc")

    servings = st.number_input("จำนวนเสิร์ฟ", 0.25, 10.0, 1.0, 0.25, key="ft_servings")
    meal = st.selectbox("มื้ออาหาร", ["เช้า","กลางวัน","เย็น","ของว่าง"], key="ft_meal")

    if st.button("บันทึก", key="ft_save"):
        if choice.strip():
            add_entry(user, choice, meal, servings, unit, cal, pro, fat, carb, fiber, vitc, calcium, iron, proc)
            st.success(f"✅ บันทึกเรียบร้อย: {choice} ({servings} เสิร์ฟ)")
            st.rerun()
        else:
            st.error("⚠️ กรุณาใส่ชื่ออาหาร")

    # ---------------- Show Food Entries ----------------
    df = get_entries(user, start, end)
    st.subheader("📋 รายการอาหาร")

    if df.empty:
        st.info("ยังไม่มีข้อมูลอาหาร")
    else:
        st.dataframe(df[[
            "id","ts","meal","food","servings",
            "total_cal","total_protein","total_fat","total_carbs","total_fiber","process_level"
        ]])

        delid = st.selectbox("เลือกรหัสเพื่อลบ:", [0]+df["id"].tolist(), key="ft_del_select")
        if st.button("ลบ", key="ft_del_btn"):
            if delid > 0:
                delete_entry(delid)
                st.success("🗑️ ลบเรียบร้อย")
                st.rerun()

        st.download_button(
            "⬇️ ดาวน์โหลด CSV",
            export_csv_bytes(df),
            file_name=f"foodlog_{start}_{end}.csv",
            key="ft_dl_csv"
        )

# ==========================================
# Part 4/7 — Weight Tracker + Water Tracker
# ==========================================

# ---------------- Weight Tracker ----------------
if section == "Weight Tracker":
    st.subheader("⚖️ Weight Tracker")

    weight = st.number_input("น้ำหนัก (kg)", 0.0, 300.0, 60.0, 0.1)
    if st.button("บันทึกน้ำหนัก"):
        conn = get_conn()
        conn.execute("INSERT INTO weight_entries (user, weight, ts) VALUES (?,?,?)",
                     (user, weight, datetime.now().isoformat()))
        conn.commit()
        conn.close()
        add_xp(user, 10)
        st.success(f"✅ บันทึกน้ำหนัก {weight} kg เรียบร้อย")
        st.rerun()

    # Show weight history
    conn = get_conn()
    df_w = pd.read_sql("SELECT * FROM weight_entries WHERE user=?",
                       conn, params=(user,), parse_dates=["ts"])
    conn.close()

    if df_w.empty:
        st.info("ยังไม่มีข้อมูลน้ำหนัก")
    else:
        st.dataframe(df_w)
        df_w["date"] = df_w["ts"].dt.date
        fig = px.line(df_w, x="date", y="weight", markers=True,
                      title="น้ำหนักตามเวลา (kg)")
        st.plotly_chart(fig, use_container_width=True)

# ---------------- Water Tracker ----------------
if section == "Water Tracker":
    st.subheader("💧 Water Tracker")

    amount = st.number_input("ปริมาณน้ำ (ml)", 100, 2000, 250, 50)
    if st.button("บันทึกน้ำ"):
        conn = get_conn()
        conn.execute("INSERT INTO water_entries (user, amount_ml, ts) VALUES (?,?,?)",
                     (user, amount, datetime.now().isoformat()))
        conn.commit()
        conn.close()
        add_xp(user, 5)
        st.success(f"✅ บันทึกน้ำ {amount} ml")
        st.rerun()

    # Show water logs
    conn = get_conn()
    df_water = pd.read_sql("SELECT * FROM water_entries WHERE user=?",
                           conn, params=(user,), parse_dates=["ts"])
    conn.close()

    if df_water.empty:
        st.info("ยังไม่มีข้อมูลน้ำ")
    else:
        df_water["date"] = df_water["ts"].dt.date
        daily_water = df_water.groupby("date")["amount_ml"].sum().reset_index()
        st.dataframe(daily_water)

        fig = px.bar(daily_water, x="date", y="amount_ml",
                     title="ปริมาณน้ำต่อวัน (ml)")
        st.plotly_chart(fig, use_container_width=True)

        # Goal progress
        today = daily_water.iloc[-1]
        st.metric("ดื่มวันนี้", f"{today['amount_ml']} ml",
                  f"เป้าหมาย {goals['water_ml']} ml")
# ==========================================
# Part 5/7 — Sleep Tracker + Exercise Tracker
# ==========================================

# ---------------- Sleep Tracker ----------------
if section == "Sleep Tracker":
    st.subheader("😴 Sleep Tracker")

    hours = st.number_input("ชั่วโมงการนอน", 0.0, 24.0, 7.0, 0.5)
    if st.button("บันทึกการนอน"):
        conn = get_conn()
        conn.execute("INSERT INTO sleep_entries (user, hours, ts) VALUES (?,?,?)",
                     (user, hours, datetime.now().isoformat()))
        conn.commit()
        conn.close()
        add_xp(user, 8)
        st.success(f"✅ บันทึกการนอน {hours} ชั่วโมง")
        st.rerun()

    # Show sleep history
    conn = get_conn()
    df_sleep = pd.read_sql("SELECT * FROM sleep_entries WHERE user=?",
                           conn, params=(user,), parse_dates=["ts"])
    conn.close()

    if df_sleep.empty:
        st.info("ยังไม่มีข้อมูลการนอน")
    else:
        st.dataframe(df_sleep)
        df_sleep["date"] = df_sleep["ts"].dt.date
        fig = px.line(df_sleep, x="date", y="hours", markers=True,
                      title="ชั่วโมงการนอนตามเวลา")
        st.plotly_chart(fig, use_container_width=True)

# ---------------- Exercise Tracker ----------------
if section == "Exercise Tracker":
    st.subheader("🏃 Exercise Tracker")

    ex_type = st.selectbox("ประเภทการออกกำลังกาย", [
        "วิ่ง", "เดิน", "ปั่นจักรยาน", "ว่ายน้ำ", "ฟิตเนส/เวท", "โยคะ", "อื่นๆ"
    ])
    minutes = st.number_input("ระยะเวลา (นาที)", 5, 300, 30, 5)

    # สมมติค่า MET สำหรับแต่ละประเภทการออกกำลังกาย
    met_values = {
        "วิ่ง": 9.8,
        "เดิน": 3.5,
        "ปั่นจักรยาน": 7.5,
        "ว่ายน้ำ": 8.0,
        "ฟิตเนส/เวท": 6.0,
        "โยคะ": 3.0,
        "อื่นๆ": 5.0
    }

    # ดึงน้ำหนักล่าสุดของ user ถ้ามี
    user_weight = 60
    conn = get_conn()
    wrow = conn.execute("SELECT weight FROM weight_entries WHERE user=? ORDER BY ts DESC LIMIT 1",
                        (user,)).fetchone()
    conn.close()
    if wrow:
        user_weight = wrow[0]

    # คำนวณพลังงานที่เผาผลาญ
    cals_burned = round(met_values[ex_type] * user_weight * (minutes / 60), 1)

    if st.button("บันทึกการออกกำลังกาย"):
        conn = get_conn()
        conn.execute("INSERT INTO exercise_entries (user, type, minutes, calories_burned, ts) VALUES (?,?,?,?,?)",
                     (user, ex_type, minutes, cals_burned, datetime.now().isoformat()))
        conn.commit()
        conn.close()
        add_xp(user, 12)
        st.success(f"✅ บันทึก {ex_type} {minutes} นาที เผาผลาญ {cals_burned} kcal")
        st.rerun()

    # Show exercise history
    conn = get_conn()
    df_ex = pd.read_sql("SELECT * FROM exercise_entries WHERE user=?",
                        conn, params=(user,), parse_dates=["ts"])
    conn.close()

    if df_ex.empty:
        st.info("ยังไม่มีข้อมูลการออกกำลังกาย")
    else:
        st.dataframe(df_ex)
        df_ex["date"] = df_ex["ts"].dt.date
        fig = px.bar(df_ex, x="date", y="calories_burned", color="type",
                     title="พลังงานที่เผาผลาญ (kcal)", barmode="stack")
        st.plotly_chart(fig, use_container_width=True)
# ==========================================
# Part 6/7 — Meal Planner + Gamification
# ==========================================

# ---------------- Meal Planner ----------------
if section == "Meal Planner":
    st.subheader("📅 Meal Planner")

    plan_date   = st.date_input("เลือกวันที่", date.today(), key="mp_date")
    meal_pl     = st.selectbox("มื้ออาหาร", ["เช้า","กลางวัน","เย็น","ของว่าง"], key="mp_meal")
    food_choice = st.text_input("อาหารที่จะวางแผน", key="mp_food")
    servings    = st.number_input("จำนวนเสิร์ฟ", 0.25, 10.0, 1.0, 0.25, key="mp_servings")
    unit        = st.text_input("หน่วย", "1 จาน", key="mp_unit")
    note        = st.text_area("บันทึกเพิ่มเติม", key="mp_note")

    if st.button("เพิ่มเข้า Meal Plan", key="mp_add"):
        if food_choice.strip():
            conn = get_conn()
            conn.execute("""
                INSERT INTO meal_plan (user,date,meal,food,serving_unit,servings,note)
                VALUES (?,?,?,?,?,?,?)
            """, (user, plan_date.isoformat(), meal_pl, food_choice, unit, servings, note))
            conn.commit()
            conn.close()
            st.success(f"✅ เพิ่ม Meal Plan {food_choice} ({servings} {unit})")
            st.rerun()
        else:
            st.error("⚠️ กรุณาใส่ชื่ออาหาร")

    # Show meal plan
    conn = get_conn()
    df_plan = pd.read_sql(
        "SELECT * FROM meal_plan WHERE user=? AND date=?",
        conn, params=(user, plan_date.isoformat())
    )
    conn.close()

    if df_plan.empty:
        st.info("ยังไม่มีแผนมื้ออาหาร")
    else:
        st.dataframe(df_plan)
        delid = st.selectbox("เลือกรหัสแผนเพื่อลบ:", [0]+df_plan["id"].tolist(), key="mp_del_select")
        if st.button("ลบแผน", key="mp_del_btn"):
            if delid > 0:
                conn = get_conn()
                conn.execute("DELETE FROM meal_plan WHERE id=?", (delid,))
                conn.commit()
                conn.close()
                st.success("🗑️ ลบ Meal Plan เรียบร้อย")
                st.rerun()

# ---------------- Gamification ----------------
st.sidebar.markdown("---")
st.sidebar.subheader("🎮 Gamification Status")

conn = get_conn()
row = conn.execute("SELECT xp, level, streak, last_active FROM gamification WHERE user=?", (user,)).fetchone()
conn.close()

if row:
    xp, level, streak, last_active = row
    st.sidebar.write(f"⭐ Level: {level}")
    st.sidebar.write(f"🔥 XP: {xp}")
    st.sidebar.write(f"📆 Streak: {streak} วัน")

    # Progress bar สำหรับ XP
    progress = xp / (level * 100)
    st.sidebar.progress(min(progress, 1.0))
else:
    st.sidebar.info("ยังไม่มีข้อมูล XP — เริ่มบันทึกเพื่อเก็บเลเวล!")
# ==========================================
# Part 7/7 — Dashboard + Export PDF/Excel + Smart Tips
# ==========================================

if section == "Dashboard":
    st.subheader("📊 Health Dashboard")

    df_food = get_entries(user, start, end)

    if df_food.empty:
        st.info("ยังไม่มีข้อมูลในช่วงที่เลือก")
    else:
        df_food["date"] = df_food["ts"].dt.date
        daily = df_food.groupby("date").sum(numeric_only=True).reset_index()

        cols = st.columns(4)
        cols[0].metric("พลังงาน (kcal)", f"{daily['total_cal'].iloc[-1]:.0f}/{goals['calories']}")
        cols[1].metric("โปรตีน (g)", f"{daily['total_protein'].iloc[-1]:.1f}/{goals['protein']}")
        cols[2].metric("ไขมัน (g)", f"{daily['total_fat'].iloc[-1]:.1f}/{goals['fat']}")
        cols[3].metric("คาร์บ (g)", f"{daily['total_carbs'].iloc[-1]:.1f}/{goals['carbs']}")

        st.plotly_chart(px.line(daily, x="date", y="total_cal", markers=True, title="พลังงานรายวัน"))
        st.plotly_chart(px.bar(daily, x="date", y=["total_protein","total_fat","total_carbs"],
                               barmode="stack", title="สารอาหารหลัก (Macros)"))

        st.plotly_chart(px.pie(df_food, names="process_level", title="อาหารแปรรูป (%)"))

        # ---------------- Smart Tips ----------------
        st.subheader("💡 Smart Tips")
        tips = []
        today = daily.iloc[-1]

        if today["total_protein"] < goals["protein"]:
            tips.append("⚠️ โปรตีนยังไม่ถึง ลองเพิ่ม ไข่/อกไก่/ปลา")
        if today["total_fat"] > goals["fat"]:
            tips.append("⚠️ ไขมันเกิน ลองลดของทอด/ขนม")
        if today["total_carbs"] < goals["carbs"]*0.5:
            tips.append("⚠️ คาร์บค่อนข้างน้อย อาจเพิ่มข้าว/มันฝรั่ง")
        if today["total_cal"] > goals["calories"]:
            tips.append("⚠️ พลังงานเกินเป้า ลองลดขนมหวานหรือชานมไข่มุก")
        ultra = df_food[df_food["process_level"] == "Ultra-processed"]
        if not ultra.empty and len(ultra)/len(df_food) > 0.4:
            tips.append("⚠️ Ultra-processed >40% ลดลงเพื่อสุขภาพระยะยาว")

        if tips:
            for t in tips:
                st.warning(t)
        else:
            st.success("✅ วันนี้คุณทำได้ดีมาก! สารอาหารและพลังงานสมดุล 👍")

# ---------------- Export Section ----------------
if section == "Export Data":
    st.subheader("⬇️ Export Data")

    df_food = get_entries(user, start, end)

    # ✅ FIX: ใส่ params=(user,) ให้ครบทุกตารางที่มี WHERE user=?
    conn = get_conn()
    df_weight   = pd.read_sql("SELECT * FROM weight_entries   WHERE user=?", conn, params=(user,))
    df_water    = pd.read_sql("SELECT * FROM water_entries    WHERE user=?", conn, params=(user,))
    df_sleep    = pd.read_sql("SELECT * FROM sleep_entries    WHERE user=?", conn, params=(user,))
    df_exercise = pd.read_sql("SELECT * FROM exercise_entries WHERE user=?", conn, params=(user,))
    conn.close()

    # Export CSV
    st.download_button("⬇️ ดาวน์โหลด CSV (Food)", export_csv_bytes(df_food), file_name="food_data.csv")

    # Export Excel
    from io import BytesIO
    output = BytesIO()
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        df_food.to_excel(writer, sheet_name="Food", index=False)
        df_weight.to_excel(writer, sheet_name="Weight", index=False)
        df_water.to_excel(writer, sheet_name="Water", index=False)
        df_sleep.to_excel(writer, sheet_name="Sleep", index=False)
        df_exercise.to_excel(writer, sheet_name="Exercise", index=False)
    st.download_button("⬇️ ดาวน์โหลด Excel (All Data)", data=output.getvalue(), file_name="health_data.xlsx")

    # ---------- Export PDF (Unicode-safe) ----------
pdf = FPDF()
pdf.add_page()

# ใช้ฟอนต์ไทยจาก Windows ถ้ามี (TH Sarabun New)
font_ok = False
try:
    pdf.add_font("THSarabunNew", "", r"C:\Windows\Fonts\THSarabunNew.ttf", uni=True)
    # ตัวหนา ถ้ามีไฟล์นี้ (บางเครื่องอาจชื่อไม่ตรง ให้ลองคอมเมนท์บรรทัดนี้ได้)
    try:
        pdf.add_font("THSarabunNew", "B", r"C:\Windows\Fonts\THSarabunNew Bold.ttf", uni=True)
    except:
        pass
    base_font = "THSarabunNew"
    font_ok = True
except:
    pass

# ถ้าไม่มีฟอนต์ไทย ให้ใช้ DejaVu (ต้องมีไฟล์ ttf)
# วิธีเตรียม: ดาวน์โหลด "DejaVuSans.ttf" แล้ววางไว้ที่ data/DejaVuSans.ttf
if not font_ok:
    try:
        os.makedirs("data", exist_ok=True)
        pdf.add_font("DejaVu", "", os.path.join("data", "DejaVuSans.ttf"), uni=True)
        base_font = "DejaVu"
        font_ok = True
    except:
        # fallback สุดท้าย: ใช้ Arial แต่แปลงเครื่องหมายลูกศร → เป็น ->
        base_font = "Arial"

# ส่วนหัวรายงาน
if font_ok:
    pdf.set_font(base_font, "B", size=18)
    pdf.cell(0, 10, txt="Health & Nutrition Report", ln=True, align="C")
    pdf.set_font(base_font, size=14)
    pdf.ln(6)
    pdf.cell(0, 8, txt=f"User: {user}", ln=True)
    pdf.cell(0, 8, txt=f"Period: {start} → {end}", ln=True)
else:
    # ไม่ได้ใช้ฟอนต์ยูนิโค้ด: หลีกเลี่ยงตัวอักษรนอก latin-1
    pdf.set_font(base_font, size=14)
    pdf.cell(0, 10, txt="Health & Nutrition Report", ln=True, align="C")
    pdf.ln(6)
    pdf.cell(0, 8, txt=f"User: {user}", ln=True)
    pdf.cell(0, 8, txt=f"Period: {start} -> {end}", ln=True)  # ใช้ -> แทน →

pdf.ln(6)

# สรุปตัวเลขรวม
if not df_food.empty:
    total_cal = float(df_food["total_cal"].sum())
    total_protein = float(df_food["total_protein"].sum())
    total_fat = float(df_food["total_fat"].sum())
    total_carbs = float(df_food["total_carbs"].sum())

    pdf.cell(0, 8, txt=f"Calories: {total_cal:.0f} kcal", ln=True)
    pdf.cell(0, 8, txt=f"Protein: {total_protein:.1f} g", ln=True)
    pdf.cell(0, 8, txt=f"Fat: {total_fat:.1f} g", ln=True)
    pdf.cell(0, 8, txt=f"Carbs: {total_carbs:.1f} g", ln=True)

# เขียนไฟล์/ดาวน์โหลด
out_path = "health_report.pdf"
pdf.output(out_path)
with open(out_path, "rb") as f:
    st.download_button("⬇️ ดาวน์โหลด PDF (Summary)", f, file_name="health_report.pdf")

# ==========================================
# ✅ END — Ultimate Health & Nutrition Tracker (~1400 lines)
# ==========================================
