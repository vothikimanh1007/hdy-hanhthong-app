import hmac
import json
from datetime import datetime
from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Hội Đông Y Phường Hạnh Thông – Cổng Thông Tin & Hoạt Động",
    page_icon="🌿",
    layout="wide",
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
POSTS_CSV = DATA_DIR / "posts.csv"
PRODUCTS_CSV = DATA_DIR / "products.csv"
EVENTS_CSV = DATA_DIR / "events_kcb.csv"
REG_LOG_CSV = DATA_DIR / "registrations_log.csv"
VAN_NGHE_JSON = DATA_DIR / "van_nghe_ky_niem.json"

ZONE_MAP = {
    "Hoạt động Hội": "1. Thông tin & Hoạt động Hội",
    "Thi đua – Khen thưởng": "1. Thông tin & Hoạt động Hội",
    "Khám chữa bệnh & Tuyển dụng": "1. Thông tin & Hoạt động Hội",
    "Bảo tồn – Phát triển Đông y": "1. Thông tin & Hoạt động Hội",
    "Kết hợp Đông – Tây y": "1. Thông tin & Hoạt động Hội",
    "Nghiên cứu khoa học": "3. Học tập, Nghiên cứu & Trao đổi",
    "Đào tạo (4 Mức độ)": "3. Học tập, Nghiên cứu & Trao đổi",
    "Góc Tri thức nhân sinh": "3. Học tập, Nghiên cứu & Trao đổi",
    "Góc Thư giãn": "3. Học tập, Nghiên cứu & Trao đổi",
    "Lộ trình 2027 (Giá trị tinh thần)": "4. Tài khoản, Quản trị & Lộ trình",
}

@st.cache_data(ttl=60)
def load_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str).fillna("") if path.exists() else pd.DataFrame()

@st.cache_data(ttl=60)
def load_json(path: Path) -> dict:
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def check_credentials(username: str, password: str):
    users_cfg = st.secrets.get("users", {}) if hasattr(st, "secrets") else {}
    if users_cfg and username in users_cfg:
        if hmac.compare_digest(password, str(users_cfg[username].get("password", ""))):
            return str(users_cfg[username].get("role", "member")).lower()
        return None
    demo = {"admin": ("admin123", "admin"), "hoivien": ("hoivien123", "member")}
    if username in demo and hmac.compare_digest(password, demo[username][0]):
        return demo[username][1]
    return None

if "auth_user" not in st.session_state:
    st.session_state.auth_user = None
    st.session_state.auth_role = "guest"
if "temp_registrations" not in st.session_state:
    st.session_state.temp_registrations = []

posts_df = load_csv(POSTS_CSV)
products_df = load_csv(PRODUCTS_CSV)
events_df = load_csv(EVENTS_CSV)
reg_log_df = load_csv(REG_LOG_CSV)
van_nghe_data = load_json(VAN_NGHE_JSON)

if not posts_df.empty and "chuyen_muc" in posts_df.columns:
    posts_df["phan_vung"] = posts_df["chuyen_muc"].map(
        lambda c: ZONE_MAP.get(str(c).strip(), "1. Thông tin & Hoạt động Hội")
    )

with st.sidebar:
    st.header("Đăng nhập & Phân vùng")
    if st.session_state.auth_user:
        st.success(f"Tài khoản: **{st.session_state.auth_user}** (`{st.session_state.auth_role}`)")
        if st.button("Đăng xuất"):
            st.session_state.auth_user = None
            st.session_state.auth_role = "guest"
            st.rerun()
    else:
        with st.form("login_form"):
            u_in = st.text_input("Tên đăng nhập")
            p_in = st.text_input("Mật khẩu", type="password")
            if st.form_submit_button("Đăng nhập"):
                role = check_credentials(u_in.strip(), p_in)
                if role:
                    st.session_state.auth_user = u_in.strip()
                    st.session_state.auth_role = role
                    st.rerun()
                else:
                    st.error("Sai tên đăng nhập hoặc mật khẩu.")
    zone = st.radio(
        "Chọn phân vùng chức năng:",
        [
            "1. Thông tin & Hoạt động Hội",
            "2. Dược phẩm, Sản phẩm & Dịch vụ",
            "3. Học tập, Nghiên cứu & Trao đổi",
            "4. Tài khoản, Quản trị & Lộ trình",
        ],
    )
    if st.button("🔄 Làm mới cache"):
        st.cache_data.clear()
        st.rerun()

st.title("🌿 HỘI ĐÔNG Y PHƯỜNG HẠNH THÔNG")
st.caption("Đồng bộ từ GitHub – Thông báo Tổng kết 25/12/2026 & Tiết mục văn nghệ kỷ niệm")

if zone == "1. Thông tin & Hoạt động Hội":
    st.subheader(zone)
    for _, ev in events_df.iterrows():
        with st.container(border=True):
            st.markdown(f"**{ev.get('tieu_de', '')}**")
            st.caption(f"Đối tượng: {ev.get('doi_tuong', '')} | Hạn đăng ký: {ev.get('han_dang_ky', '')}")
            st.write(f"- **Thời gian:** {ev.get('thoi_gian', '')}")
            st.write(f"- **Địa điểm:** {ev.get('dia_diem', '')}")
            st.write(f"- **Kinh phí / Hỗ trợ:** {ev.get('muc_phi_ho_tro', '')}")
            st.write(f"- **Liên hệ:** {ev.get('dau_moi_lien_he', '')}")
            st.write(f"- **Chuyển khoản:** {ev.get('thong_tin_ck', '')}")
    df_view = posts_df[posts_df["phan_vung"] == zone].copy() if not posts_df.empty else pd.DataFrame()
    if not df_view.empty and st.session_state.auth_role != "admin" and "trang_thai" in df_view.columns:
        df_view = df_view[df_view["trang_thai"] == "Đã duyệt"]
    for _, row in df_view.iterrows():
        with st.container(border=True):
            st.markdown(f"**{row.get('tieu_de', '')}**")
            st.caption(f"Chuyên mục: {row.get('chuyen_muc', '')} | Ngày: {row.get('ngay_dang', '')}")
            st.write(row.get("tom_tat", ""))
            if row.get("noi_dung"):
                with st.expander("Xem chi tiết"):
                    st.write(row["noi_dung"])

elif zone == "2. Dược phẩm, Sản phẩm & Dịch vụ":
    st.subheader(zone)
    st.dataframe(products_df, use_container_width=True, hide_index=True)

elif zone == "3. Học tập, Nghiên cứu & Trao đổi":
    st.subheader(zone)
    if van_nghe_data:
        with st.container(border=True):
            st.markdown(f"### 🎵 {van_nghe_data.get('tieu_de', '')}")
            tg = van_nghe_data.get("tac_gia", {})
            nl = van_nghe_data.get("thong_tin_nhac_ly", {})
            tn = van_nghe_data.get("tai_nguyen", {})
            st.caption(
                f"Nhạc: {tg.get('nhac', '')} | Lời: {tg.get('loi', '')} | "
                f"Nhịp: {nl.get('nhip', '')} | Giọng: {nl.get('giong', '')}"
            )
            st.info(van_nghe_data.get("mo_ta_su_kien", ""))
            beat_rel = tn.get("file_beat_khong_loi", "")
            beat_full = BASE_DIR / beat_rel if beat_rel else None
            if beat_full and beat_full.exists():
                st.audio(str(beat_full))
            else:
                st.caption(f"File beat: `{beat_rel}` | Bản nhạc PDF: `{tn.get('file_ban_nhac_pdf', '')}`")
            loi_list = van_nghe_data.get("loi_bai_hat", [])
            if loi_list:
                with st.expander("📜 Xem lời bài hát tập thể", expanded=True):
                    for cau in loi_list:
                        st.markdown(f"<p style='text-align:center; margin:4px 0;'>{cau}</p>", unsafe_allow_html=True)
    df_view = posts_df[posts_df["phan_vung"] == zone].copy() if not posts_df.empty else pd.DataFrame()
    if not df_view.empty and st.session_state.auth_role != "admin" and "trang_thai" in df_view.columns:
        df_view = df_view[df_view["trang_thai"] == "Đã duyệt"]
    for _, row in df_view.iterrows():
        with st.container(border=True):
            st.markdown(f"**{row.get('tieu_de', '')}**")
            st.caption(f"Chuyên mục: {row.get('chuyen_muc', '')} | Ngày: {row.get('ngay_dang', '')}")
            st.write(row.get("tom_tat", ""))

else:
    st.subheader(zone)
    if st.session_state.auth_role == "admin":
        st.dataframe(posts_df, use_container_width=True, hide_index=True)
        st.dataframe(events_df, use_container_width=True, hide_index=True)
    else:
        st.info("Đăng nhập bằng tài khoản Admin ở thanh bên trái để xem dữ liệu quản trị.")
