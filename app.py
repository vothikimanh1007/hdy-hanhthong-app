import hmac
import html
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

st.markdown(
    """
    <style>
    .stApp {
        background-color: #FAF7F0;
        color: #2C241B;
    }
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1B4332 0%, #244F3C 100%);
        color: #FAF7F0;
    }
    section[data-testid="stSidebar"] * {
        color: #FAF7F0 !important;
    }
    section[data-testid="stSidebar"] input {
        color: #1F2937 !important;
        background-color: #FFFFFF !important;
    }
    section[data-testid="stSidebar"] button {
        background-color: #C59B27 !important;
        color: #1B2E1E !important;
        font-weight: 700 !important;
        border: none !important;
    }
    .hero-banner {
        background: linear-gradient(135deg, #1B4332 0%, #2D6A4F 55%, #8C2D19 100%);
        border: 2px solid #D4AF37;
        border-radius: 16px;
        padding: 24px 28px;
        color: #FFFDF7;
        box-shadow: 0 8px 24px rgba(27, 67, 50, 0.16);
        margin-bottom: 18px;
    }
    .hero-subtitle {
        font-size: 13px;
        letter-spacing: 1.1px;
        text-transform: uppercase;
        color: #F6E08C;
        font-weight: 700;
        margin-bottom: 6px;
    }
    .hero-title {
        font-size: 28px;
        font-weight: 800;
        margin: 0 0 8px 0;
        line-height: 1.25;
        color: #FFFFFF;
    }
    .hero-desc {
        font-size: 15px;
        margin: 0 0 14px 0;
        color: #F3EFE6;
        line-height: 1.5;
    }
    .hero-badge {
        display: inline-block;
        background-color: rgba(212, 175, 55, 0.22);
        border: 1px solid #F6E08C;
        color: #FFF8DC;
        padding: 5px 12px;
        border-radius: 999px;
        font-size: 13px;
        font-weight: 600;
        margin-right: 8px;
        margin-top: 4px;
    }
    .stat-card {
        background: #FFFFFF;
        border: 1px solid #E2D6BE;
        border-top: 4px solid #2E6F40;
        border-radius: 12px;
        padding: 14px 16px;
        box-shadow: 0 2px 8px rgba(44, 36, 27, 0.05);
        margin-bottom: 12px;
    }
    .stat-label {
        font-size: 12px;
        text-transform: uppercase;
        color: #6B5E4C;
        font-weight: 700;
    }
    .stat-value {
        font-size: 22px;
        font-weight: 800;
        color: #1B4332;
        margin-top: 2px;
    }
    .tcm-card {
        background: #FFFFFF;
        border: 1px solid #E5DAC3;
        border-left: 5px solid #2E6F40;
        border-radius: 12px;
        padding: 16px 20px;
        margin-bottom: 12px;
        box-shadow: 0 2px 10px rgba(44, 36, 27, 0.05);
    }
    .tcm-card-event {
        background: #FFFDF8;
        border: 1px solid #E6C77A;
        border-left: 6px solid #A62626;
        border-radius: 12px;
        padding: 18px 22px;
        margin-bottom: 14px;
        box-shadow: 0 4px 14px rgba(166, 38, 38, 0.08);
    }
    .tcm-pill {
        display: inline-block;
        background-color: #E9F3EC;
        color: #1B4332;
        border: 1px solid #B7D7C2;
        font-size: 12px;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 999px;
        margin-bottom: 8px;
    }
    .tcm-pill-gold {
        display: inline-block;
        background-color: #FDF3D7;
        color: #7A5200;
        border: 1px solid #E6C77A;
        font-size: 12px;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 999px;
        margin-bottom: 8px;
    }
    .song-box {
        background: linear-gradient(180deg, #FFFDF7 0%, #F7F1E1 100%);
        border: 1.5px solid #D4AF37;
        border-radius: 14px;
        padding: 20px 24px;
        margin-bottom: 18px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(ttl=60)
def load_csv(path: Path) -> pd.DataFrame:
    if path.exists():
        return pd.read_csv(path, dtype=str).fillna("")
    return pd.DataFrame()


@st.cache_data(ttl=60)
def load_json(path: Path) -> dict:
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def check_credentials(username: str, password: str) -> str | None:
    users_cfg = st.secrets.get("users", {}) if hasattr(st, "secrets") else {}
    if users_cfg and username in users_cfg:
        expected_pw = str(users_cfg[username].get("password", ""))
        role = str(users_cfg[username].get("role", "member")).lower()
        if hmac.compare_digest(password, expected_pw):
            return role
        return None
    demo_accounts = {
        "admin": ("admin123", "admin"),
        "hoivien": ("hoivien123", "member"),
    }
    if username in demo_accounts:
        pw, role = demo_accounts[username]
        if hmac.compare_digest(password, pw):
            return role
    return None


def esc(val: object) -> str:
    return html.escape(str(val or ""))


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
    st.markdown("### 🌿 HỘI ĐÔNG Y
**PHƯỜNG HẠNH THÔNG**")
    st.caption("UBND Phường Hạnh Thông • Hội Đông Y TP.HCM")
    st.divider()

    zone = st.radio(
        "🧭 PHÂN VÙNG CHỨC NĂNG",
        [
            "1. Thông tin & Hoạt động Hội",
            "2. Dược phẩm, Sản phẩm & Dịch vụ",
            "3. Học tập, Nghiên cứu & Trao đổi",
            "4. Tài khoản, Quản trị & Lộ trình",
        ],
    )

    st.divider()
    st.markdown("**🔐 TÀI KHOẢN TRUY CẬP**")
    if st.session_state.auth_user:
        st.success(f"Đang đăng nhập: **{st.session_state.auth_user}** (`{st.session_state.auth_role}`)")
        if st.button("Đăng xuất", use_container_width=True):
            st.session_state.auth_user = None
            st.session_state.auth_role = "guest"
            st.rerun()
    else:
        st.caption("Khách xem các mục Đã duyệt. Đăng nhập Admin để xem toàn bộ.")
        with st.form("login_form"):
            u_in = st.text_input("Tên đăng nhập", placeholder="admin / hoivien")
            p_in = st.text_input("Mật khẩu", type="password", placeholder="••••••••")
            if st.form_submit_button("Đăng nhập", use_container_width=True):
                role = check_credentials(u_in.strip(), p_in)
                if role:
                    st.session_state.auth_user = u_in.strip()
                    st.session_state.auth_role = role
                    st.rerun()
                else:
                    st.error("Sai tên đăng nhập hoặc mật khẩu.")

    st.divider()
    if st.button("🔄 Làm mới dữ liệu GitHub", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

st.markdown(
    """
    <div class="hero-banner">
        <div class="hero-subtitle">UBND PHƯỜNG HẠNH THÔNG • HỘI ĐÔNG Y TP. HỒ CHÍ MINH</div>
        <div class="hero-title">🌿 CỔNG THÔNG TIN HỘI ĐÔNG Y PHƯỜNG HẠNH THÔNG</div>
        <div class="hero-desc">
            Chào mừng Kỷ niệm tròn 1 năm Ngày thành lập Hội &amp; Hội nghị Tổng kết hoạt động năm 2026 –
            Triển khai phương hướng, nhiệm vụ năm 2027 (Ngày 25/12/2026).
        </div>
        <span class="hero-badge">📅 Sự kiện trọng tâm: 25/12/2026</span>
        <span class="hero-badge">📍 14 &amp; 14Đ Phan Văn Trị, P. Hạnh Thông</span>
        <span class="hero-badge">🎶 Văn nghệ kỷ niệm 1 năm</span>
    </div>
    """,
    unsafe_allow_html=True,
)

visible_posts = posts_df.copy()
if not visible_posts.empty and st.session_state.auth_role != "admin" and "trang_thai" in visible_posts.columns:
    visible_posts = visible_posts[visible_posts["trang_thai"] == "Đã duyệt"]

m1, m2, m3, m4 = st.columns(4)
with m1:
    st.markdown(
        f'<div class="stat-card"><div class="stat-label">Thông báo Hội nghị 25/12</div><div class="stat-value">{len(events_df)} Nhóm mời</div></div>',
        unsafe_allow_html=True,
    )
with m2:
    st.markdown(
        f'<div class="stat-card"><div class="stat-label">Chuyên mục &amp; Bài viết</div><div class="stat-value">{len(visible_posts)} Mục</div></div>',
        unsafe_allow_html=True,
    )
with m3:
    st.markdown(
        f'<div class="stat-card"><div class="stat-label">Danh mục Dược &amp; TPBVSK</div><div class="stat-value">{len(products_df)} Nhóm</div></div>',
        unsafe_allow_html=True,
    )
with m4:
    role_label = {"guest": "Khách tham quan", "member": "Hội viên", "admin": "Quản trị (Admin)"}.get(
        st.session_state.auth_role, "Khách"
    )
    st.markdown(
        f'<div class="stat-card"><div class="stat-label">Chế độ hiển thị</div><div class="stat-value">{role_label}</div></div>',
        unsafe_allow_html=True,
    )

if zone == "1. Thông tin & Hoạt động Hội":
    st.subheader("📌 Phân vùng 1: Thông tin & Hoạt động Hội")
    st.markdown("#### 📅 Thông báo Hội nghị Tổng kết năm 2026 – Phương hướng 2027 & Hội tết YHCT (25/12/2026)")

    ev_cols = st.columns(2)
    for idx, (_, ev) in enumerate(events_df.iterrows()):
        with ev_cols[idx % 2]:
            st.markdown(
                f"""
                <div class="tcm-card-event">
                    <span class="tcm-pill-gold">⏰ Hạn đăng ký: {esc(ev.get('han_dang_ky', ''))}</span>
                    <h4 style="margin: 4px 0 8px 0; color: #7C1D1D;">{esc(ev.get('tieu_de', ''))}</h4>
                    <p style="margin: 4px 0; font-size: 13.5px;"><strong>👥 Đối tượng:</strong> {esc(ev.get('doi_tuong', ''))}</p>
                    <p style="margin: 4px 0; font-size: 13.5px;"><strong>🕒 Thời gian:</strong> {esc(ev.get('thoi_gian', ''))}</p>
                    <p style="margin: 4px 0; font-size: 13.5px;"><strong>📍 Địa điểm:</strong> {esc(ev.get('dia_diem', ''))}</p>
                    <p style="margin: 4px 0; font-size: 13.5px;"><strong>💰 Kinh phí / Hỗ trợ:</strong> {esc(ev.get('muc_phi_ho_tro', ''))}</p>
                    <p style="margin: 4px 0; font-size: 13.5px;"><strong>📞 Đầu mối liên hệ:</strong> {esc(ev.get('dau_moi_lien_he', ''))}</p>
                    <p style="margin: 4px 0; font-size: 13.5px;"><strong>🏦 Chuyển khoản:</strong> {esc(ev.get('thong_tin_ck', ''))}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with st.expander("📝 Ghi nhận nhanh thông tin đăng ký tham dự ngày 25/12/2026 (xuất CSV cập nhật GitHub)"):
        with st.form("reg_event_form"):
            fc1, fc2 = st.columns(2)
            with fc1:
                nhom_dt = st.selectbox("Nhóm đối tượng:", ["Hội viên (TB 03/TB-HĐY)", "Khách mời / Người ngoài Hội"])
                ho_ten = st.text_input("Họ tên / Chức danh (Lương y, Bác sĩ, Y sĩ, KTV...)")
            with fc2:
                sdt = st.text_input("Số điện thoại / Zalo")
                lua_chon = st.selectbox(
                    "Nội dung tham gia:",
                    [
                        "Dự Lễ Tổng kết / nhận giấy khen (Không thu phí)",
                        "Dự Tiệc giao lưu (Hỗ trợ 500.000đ/người)",
                        "Dự Lễ + Tiệc giao lưu + Hỗ trợ/tài trợ tùy tâm",
                    ],
                )
            ghi_chu = st.text_input("Ghi chú chuyển khoản / danh sách KCB ngày 14/11")
            if st.form_submit_button("Ghi nhận vào danh sách"):
                if ho_ten.strip():
                    st.session_state.temp_registrations.append({
                        "thoi_gian_ghi": datetime.now().strftime("%Y-%m-%d %H:%M"),
                        "nhom_doi_tuong": nhom_dt,
                        "ho_ten": ho_ten.strip(),
                        "so_dien_thoai": sdt.strip(),
                        "lua_chon_tham_gia": lua_chon,
                        "ghi_chu": ghi_chu.strip(),
                    })
                    st.success("Đã ghi nhận vào danh sách phiên hiện tại.")
                else:
                    st.warning("Vui lòng nhập họ tên.")

        combined_reg = pd.concat(
            [reg_log_df, pd.DataFrame(st.session_state.temp_registrations)],
            ignore_index=True,
        )
        if not combined_reg.empty:
            st.dataframe(combined_reg, use_container_width=True, hide_index=True)
            st.download_button(
                "⬇️ Tải file registrations_log.csv",
                data=combined_reg.to_csv(index=False, encoding="utf-8-sig"),
                file_name="registrations_log.csv",
                mime="text/csv",
            )

    st.markdown("#### 📰 Tin tức & Hoạt động chuyên môn")
    df_view = visible_posts[visible_posts["phan_vung"] == zone].copy() if not visible_posts.empty else pd.DataFrame()

    c1, c2 = st.columns([1, 2])
    with c1:
        cats = ["Tất cả"] + sorted([x for x in df_view.get("chuyen_muc", pd.Series()).unique() if str(x).strip()])
        sel_cat = st.selectbox("Lọc theo chuyên mục:", cats)
    with c2:
        kw = st.text_input("Tìm kiếm bài viết:", placeholder="Nhập từ khóa (ví dụ: khen thưởng, bảo tồn, 14/11)...")

    if sel_cat != "Tất cả" and "chuyen_muc" in df_view.columns:
        df_view = df_view[df_view["chuyen_muc"] == sel_cat]
    if kw.strip():
        k = kw.strip().lower()
        mask = pd.Series(False, index=df_view.index)
        for col in ["tieu_de", "tom_tat", "noi_dung"]:
            if col in df_view.columns:
                mask = mask | df_view[col].astype(str).str.lower().str.contains(k, na=False)
        df_view = df_view[mask]

    for _, row in df_view.iterrows():
        st.markdown(
            f"""
            <div class="tcm-card">
                <span class="tcm-pill">{esc(row.get('chuyen_muc', ''))}</span>
                <span style="font-size: 12px; color: #6B5E4C; margin-left: 8px;">
                    📅 {esc(row.get('ngay_dang', ''))} • ✍️ {esc(row.get('tac_gia', ''))} • Trạng thái: {esc(row.get('trang_thai', ''))}
                </span>
                <h4 style="margin: 4px 0 6px 0; color: #1B4332;">{esc(row.get('tieu_de', ''))}</h4>
                <p style="margin: 0; font-size: 14px; line-height: 1.55;">{esc(row.get('tom_tat', ''))}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if row.get("noi_dung"):
            with st.expander("📖 Đọc toàn văn nội dung"):
                st.write(row["noi_dung"])

elif zone == "2. Dược phẩm, Sản phẩm & Dịch vụ":
    st.subheader("🌿 Phân vùng 2: Dược phẩm, Sản phẩm & Dịch vụ YHCT")
    st.info(
        "Danh mục chuẩn hóa gồm: Thực phẩm bảo vệ sức khỏe; Thuốc y học cổ truyền (Thuốc phiến, Thuốc thành phẩm) "
        "và tư vấn chuyên môn. Tính năng giỏ hàng sẽ mở rộng sau khi hoàn tất thủ tục tại online.gov.vn."
    )

    groups = ["Tất cả"] + sorted([x for x in products_df.get("phan_nhom", pd.Series()).unique() if str(x).strip()])
    sel_group = st.selectbox("Lọc theo phân nhóm dược / sản phẩm:", groups)
    p_view = products_df.copy()
    if sel_group != "Tất cả" and "phan_nhom" in p_view.columns:
        p_view = p_view[p_view["phan_nhom"] == sel_group]

    p_cols = st.columns(3)
    for idx, (_, prod) in enumerate(p_view.iterrows()):
        with p_cols[idx % 3]:
            st.markdown(
                f"""
                <div class="tcm-card" style="min-height: 210px;">
                    <span class="tcm-pill">{esc(prod.get('phan_nhom', ''))}</span>
                    <div style="font-size: 12px; color: #6B5E4C;">Mã danh mục: <strong>{esc(prod.get('ma_sp', ''))}</strong></div>
                    <h4 style="margin: 6px 0 8px 0; color: #1B4332;">{esc(prod.get('ten_san_pham', ''))}</h4>
                    <p style="font-size: 13.5px; margin: 0 0 8px 0;">{esc(prod.get('thanh_phan_cong_dung', ''))}</p>
                    <div style="font-size: 12.5px; color: #7A5200; font-weight: 600;">
                        📌 {esc(prod.get('hinh_thuc_cung_cap', ''))}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

elif zone == "3. Học tập, Nghiên cứu & Trao đổi":
    st.subheader("📚 Phân vùng 3: Học tập, Nghiên cứu & Trao đổi")

    if van_nghe_data:
        tg = van_nghe_data.get("tac_gia", {})
        nl = van_nghe_data.get("thong_tin_nhac_ly", {})
        tn = van_nghe_data.get("tai_nguyen", {})
        st.markdown(
            f"""
            <div class="song-box">
                <span class="tcm-pill-gold">🎶 Tiết mục văn nghệ Kỷ niệm 1 năm thành lập Hội</span>
                <h3 style="margin: 4px 0 6px 0; color: #1B4332;">{esc(van_nghe_data.get('tieu_de', ''))}</h3>
                <p style="margin: 0 0 8px 0; font-size: 14px; color: #5C4B32;">
                    <strong>Nhạc:</strong> {esc(tg.get('nhac', ''))} &nbsp;|&nbsp;
                    <strong>Lời:</strong> {esc(tg.get('loi', ''))} &nbsp;|&nbsp;
                    <strong>Nhịp:</strong> {esc(nl.get('nhip', ''))} &nbsp;|&nbsp;
                    <strong>Giọng:</strong> {esc(nl.get('giong', ''))}
                </p>
                <p style="margin: 0; font-style: italic; color: #2D5A27;">
                    “{esc(van_nghe_data.get('mo_ta_su_kien', ''))}”
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        s_col1, s_col2 = st.columns([1.1, 1])
        with s_col1:
            beat_rel = tn.get("file_beat_khong_loi", "")
            beat_full = BASE_DIR / beat_rel if beat_rel else None
            st.markdown("**🎧 Nhạc nền không lời (Beat tập hát):**")
            if beat_full and beat_full.exists():
                st.audio(str(beat_full))
            else:
                st.info(
                    f"Đặt file beat vào `{beat_rel}` (và bản phổ PDF vào `{tn.get('file_ban_nhac_pdf', '')}`) "
                    "trên GitHub để trình phát nhạc tự động hiển thị tại đây."
                )
        with s_col2:
            loi_list = van_nghe_data.get("loi_bai_hat", [])
            if loi_list:
                with st.expander("📜 Lời bài hát tập thể", expanded=True):
                    st.markdown(
                        "<div style='text-align:center; line-height:1.75; font-size:14.5px;'>"
                        + "<br>".join(esc(cau) for cau in loi_list)
                        + "</div>",
                        unsafe_allow_html=True,
                    )

    st.markdown("#### 📖 Chuyên mục Đào tạo, Nghiên cứu & Sinh hoạt tinh thần")
    df_view = visible_posts[visible_posts["phan_vung"] == zone].copy() if not visible_posts.empty else pd.DataFrame()
    cats = ["Tất cả"] + sorted([x for x in df_view.get("chuyen_muc", pd.Series()).unique() if str(x).strip()])
    sel_cat = st.selectbox("Lọc chuyên mục:", cats)
    if sel_cat != "Tất cả" and "chuyen_muc" in df_view.columns:
        df_view = df_view[df_view["chuyen_muc"] == sel_cat]

    for _, row in df_view.iterrows():
        st.markdown(
            f"""
            <div class="tcm-card">
                <span class="tcm-pill">{esc(row.get('chuyen_muc', ''))}</span>
                <span style="font-size: 12px; color: #6B5E4C; margin-left: 8px;">
                    📅 {esc(row.get('ngay_dang', ''))} • ✍️ {esc(row.get('tac_gia', ''))}
                </span>
                <h4 style="margin: 4px 0 6px 0; color: #1B4332;">{esc(row.get('tieu_de', ''))}</h4>
                <p style="margin: 0; font-size: 14px; line-height: 1.55;">{esc(row.get('tom_tat', ''))}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if row.get("noi_dung"):
            with st.expander("Xem chi tiết"):
                st.write(row["noi_dung"])

else:
    st.subheader("⚙️ Phân vùng 4: Tài khoản, Quản trị & Lộ trình bàn giao")
    if st.session_state.auth_role == "admin":
        st.success("Chế độ Admin – Toàn bộ dữ liệu từ GitHub (bao gồm các mục Chờ duyệt)")
        tab1, tab2, tab3 = st.tabs(["📰 Bài viết (posts.csv)", "📅 Sự kiện (events_kcb.csv)", "🌿 Dược phẩm (products.csv)"])
        with tab1:
            st.dataframe(posts_df, use_container_width=True, hide_index=True)
        with tab2:
            st.dataframe(events_df, use_container_width=True, hide_index=True)
        with tab3:
            st.dataframe(products_df, use_container_width=True, hide_index=True)
    else:
        st.info("Đăng nhập bằng tài khoản **Admin** ở thanh bên trái để kiểm tra dữ liệu quản trị và các mục chờ duyệt.")
        st.markdown(
            """
            <div class="tcm-card">
                <span class="tcm-pill-gold">Lộ trình vận hành &amp; Bàn giao</span>
                <h4 style="margin: 4px 0 8px 0; color: #1B4332;">Kiến trúc tách dữ liệu GitHub + Streamlit</h4>
                <p style="margin: 0; font-size: 14px; line-height: 1.6;">
                    • Toàn bộ nội dung nằm trong thư mục <code>data/</code> (CSV &amp; JSON), dễ cập nhật mà không cần sửa mã nguồn.<br>
                    • Phân quyền rõ ràng giữa Khách tham quan, Hội viên và Ban Quản trị (Admin).<br>
                    • Sẵn sàng chuyển giao trọn gói repository cho nhóm sinh viên hoặc Ban Truyền thông tiếp tục mở rộng.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
