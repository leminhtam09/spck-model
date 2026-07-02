import os
import sqlite3
import pandas as pd
from datetime import datetime
import streamlit as st

# =====================================================================
# MODULE 1: CƠ SỞ DỮ LIỆU (DATABASE LAYER)
# =====================================================================
class DatabaseManager:
    """
    Lớp quản trị cơ sở dữ liệu SQLite.
    Đảm bảo khởi tạo cấu trúc bảng dữ liệu và thực thi các câu lệnh SQL an toàn.
    """
    def __init__(self, db_name="project_management.db"):
        self.db_name = db_name
        self.init_database()

    def get_connection(self):
        conn = sqlite3.connect(self.db_name)
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def init_database(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Bảng Dự án
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS projects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    description TEXT,
                    start_date TEXT,
                    end_date TEXT,
                    status TEXT,
                    progress INTEGER DEFAULT 0
                )
            """)
            
            # Bảng Thành viên
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS members (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    fullname TEXT NOT NULL,
                    role TEXT,
                    capability_score INTEGER CHECK(capability_score >= 1 AND capability_score <= 100),
                    skills TEXT,
                    notes TEXT
                )
            """)
            
            # Bảng Công việc
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    project_id INTEGER,
                    member_id INTEGER,
                    title TEXT NOT NULL,
                    priority TEXT,
                    end_date TEXT,
                    status TEXT,
                    difficulty TEXT,
                    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
                    FOREIGN KEY (member_id) REFERENCES members(id) ON DELETE SET NULL
                )
            """)
            conn.commit()
            
        # Tự động chèn dữ liệu mẫu nếu hệ thống mới tinh chưa có dữ liệu
        self._seed_sample_data_if_empty()

    def _seed_sample_data_if_empty(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM members")
            if cursor.fetchone()[0] == 0:
                # Thêm thành viên mẫu
                members = [
                    ("Nguyễn Văn Thắng", "Leader / Senior Dev", 90, "Python, SQL, System Design", "Trưởng nhóm kỹ thuật"),
                    ("Lê Minh Tâm", "Backend Developer", 78, "Python, Django, SQLite", "Lập trình viên chính"),
                    ("Trần Thị Tuyển", "Frontend Developer", 70, "HTML, CSS, Tkinter UI", "Phụ trách giao diện"),
                    ("Phạm Minh Toàn", "Tester", 60, "Manual Testing, Automation", "Kiểm thử viên"),
                    ("Hoàng Anh Vinh", "Junior Developer", 45, "Basic Python, Documentation", "Thực tập sinh")
                ]
                cursor.executemany("""
                    INSERT INTO members (fullname, role, capability_score, skills, notes)
                    VALUES (?, ?, ?, ?, ?)
                """, members)
                
                # Thêm dự án mẫu
                cursor.execute("""
                    INSERT INTO projects (name, description, start_date, end_date, status, progress)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, ("Hệ Thống Bán Hàng E-Commerce", "Xây dựng ứng dụng quản lý kho và bán hàng nội bộ.", "2026-06-01", "2026-08-30", "Đang thực hiện", 25))
                
                project_id = cursor.lastrowid
                
                # Thêm task mẫu
                tasks = [
                    (project_id, 1, "Phân tích hệ thống và thiết kế DB", "Cao", "2026-06-15", "Hoàn thành", "Khó"),
                    (project_id, 2, "Xây dựng các API quản lý nghiệp vụ", "Cao", "2026-07-15", "Đang làm", "Khó"),
                    (project_id, 3, "Thiết kế layout giao diện người dùng", "Trung bình", "2026-07-20", "Đang làm", "Trung bình"),
                    (project_id, 4, "Viết kịch bản kiểm thử toàn diện", "Thấp", "2026-08-01", "Chưa thực hiện", "Trung bình"),
                    (project_id, 5, "Lập tài liệu hướng dẫn vận hành", "Thấp", "2026-08-25", "Chưa thực hiện", "Dễ")
                ]
                cursor.executemany("""
                    INSERT INTO tasks (project_id, member_id, title, priority, end_date, status, difficulty)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, tasks)
                conn.commit()

    def execute_query(self, query, params=()):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            return cursor.fetchall()


# =====================================================================
# MODULE 2: THUẬT TOÁN PHÂN CÔNG THÔNG MINH (ENGINE LAYER)
# =====================================================================
class AIPredictionEngine:
    """
    Bộ lõi thuật toán mô phỏng Trí Tuệ Nhân Tạo (AI Engine Emulator).
    Phân tích văn bản dự án, bóc tách giai đoạn, sinh task và phân công tự động
    dựa trên mô hình ma trận trọng số và thuật toán Greedy Matching.
    """
    @staticmethod
    def analyze_and_generate(project_name, description, goals, available_members):
        phases = [
            {"name": "Giai đoạn 1: Khảo sát & Phân tích yêu cầu", "keyword": "Phân tích"},
            {"name": "Giai đoạn 2: Thiết kế kiến trúc & Cơ sở dữ liệu", "keyword": "Thiết kế"},
            {"name": "Giai đoạn 3: Phát triển & Lập trình tính năng", "keyword": "Lập trình"},
            {"name": "Giai đoạn 4: Kiểm thử, Tối ưu & Vá lỗi", "keyword": "Kiểm thử"},
            {"name": "Giai đoạn 5: Triển khai hệ thống & Đóng gói bàn giao", "keyword": "Triển khai"}
        ]
        
        generated_tasks = [
            {"title": f"Nghiên cứu nghiệp vụ và đặc tả bài toán: {project_name}", "difficulty": "Trung bình", "priority": "Cao"},
            {"title": f"Thiết kế sơ đồ thực thể ERD và cấu trúc bảng CSDL SQL", "difficulty": "Khó", "priority": "Cao"},
            {"title": f"Xây dựng module xử lý logic cốt lõi dựa trên mô tả: {description[:30]}...", "difficulty": "Khó", "priority": "Cao"},
            {"title": f"Thiết kế giao diện UI/UX trực quan tối ưu cho mục tiêu: {goals[:30]}...", "difficulty": "Trung bình", "priority": "Trung bình"},
            {"title": f"Viết kịch bản kiểm thử tự động (Automation Test Case)", "difficulty": "Trung bình", "priority": "Thấp"},
            {"title": f"Đóng gói mã nguồn, cài đặt môi trường và chuyển giao", "difficulty": "Dễ", "priority": "Thấp"}
        ]

        sorted_members = sorted(available_members, key=lambda x: x[3], reverse=True)
        assigned_tasks = []
        if not sorted_members:
            for task in generated_tasks:
                task["assigned_member_id"] = None
                task["assigned_member_name"] = "Chưa có thành viên"
                assigned_tasks.append(task)
            return phases, assigned_tasks

        for task in generated_tasks:
            diff = task["difficulty"]
            matched_member = None
            
            if diff == "Khó":
                eligible = [m for m in sorted_members if m[3] >= 75]
                matched_member = eligible[0] if eligible else sorted_members[0]
            elif diff == "Trung bình":
                eligible = [m for m in sorted_members if 50 <= m[3] < 75]
                matched_member = eligible[0] if eligible else sorted_members[len(sorted_members)//2]
            else:
                eligible = [m for m in sorted_members if m[3] < 50]
                matched_member = eligible[0] if eligible else sorted_members[-1]
                
            task["assigned_member_id"] = matched_member[0]
            task["assigned_member_name"] = matched_member[1]
            task["assigned_member_score"] = matched_member[3]
            assigned_tasks.append(task)
            
        return phases, assigned_tasks


# =====================================================================
# MODULE 3: GIAO DIỆN NGƯỜI DÙNG (STREAMLIT PRESENTATION LAYER)
# =====================================================================
st.set_page_config(page_title="Hệ thống Quản trị Dự án", layout="wide", page_icon="📊")

# Khởi tạo Database Manager trong session state để dùng chung xuyên suốt
if "db" not in st.session_state:
    st.session_state.db = DatabaseManager()

db = st.session_state.db

st.title("📊 HỆ THỐNG QUẢN TRỊ DỰ ÁN & PHÂN CÔNG NHÓM TỰ ĐỘNG")
st.caption("Phiên bản nâng cấp giao diện Web v2.6 (Chuyển đổi từ Tkinter)")
st.markdown("---")

# Tạo hệ thống Tabs điều hướng giống Notebook bên Tkinter
tab_dash, tab_proj, tab_mem, tab_task, tab_ai = st.tabs([
    "📊 Dashboard", "📁 Quản Lý Dự Án", "👥 Quản Lý Thành Viên", "📋 Quản Lý Công Việc", "🧠 AI Phân Tích Dự Án"
])

# =====================================================================
# TAB 1: DASHBOARD
# =====================================================================
with tab_dash:
    st.subheader("Chỉ số tổng quan hệ thống")
    
    # Tính toán số liệu KPI
    count_proj = db.execute_query("SELECT COUNT(*) FROM projects")[0][0]
    count_mem = db.execute_query("SELECT COUNT(*) FROM members")[0][0]
    avg_prog = db.execute_query("SELECT AVG(progress) FROM projects")[0][0]
    avg_prog = round(avg_prog, 1) if avg_prog else 0

    col1, col2, col3 = st.columns(3)
    col1.metric("TỔNG SỐ DỰ ÁN", f"{count_proj} Dự án")
    col2.metric("THÀNH VIÊN HỆ THỐNG", f"{count_mem} Nhân sự")
    col3.metric("TIẾN ĐỘ TRUNG BÌNH", f"{avg_prog}%", delta=None)

    st.markdown("### 📂 Các Dự Án Đang Được Triển Khai")
    active_rows = db.execute_query("SELECT id, name, end_date, progress, status FROM projects WHERE status != 'Hoàn thành' ORDER BY id DESC")
    
    if active_rows:
        df_active = pd.DataFrame(active_rows, columns=["Mã DA", "Tên Dự Án", "Hạn Hoàn Thành", "Tiến Độ (%)", "Trạng Thái"])
        st.dataframe(df_active, use_container_width=True, hide_index=True)
    else:
        st.info("Hiện tại không có dự án nào đang thực hiện.")

# =====================================================================
# TAB 2: QUẢN LÝ DỰ ÁN
# =====================================================================
with tab_proj:
    st.subheader("Quản trị danh mục Dự Án")
    col_form, col_list = st.columns([1, 2])

    with col_form:
        st.markdown("**Thông Tin Dự Án**")
        with st.form("project_form", clear_on_submit=True):
            p_name = st.text_input("Tên dự án *:")
            p_desc = st.text_area("Mô tả chi tiết:")
            p_start = st.date_input("Ngày bắt đầu:", datetime.now())
            p_end = st.date_input("Hạn hoàn thành:", datetime.now())
            p_status = st.selectbox("Trạng thái:", ["Chưa bắt đầu", "Đang thực hiện", "Hoàn thành"])
            
            submitted = st.form_submit_button("Thêm Mới Dự Án")
            if submitted:
                if not p_name:
                    st.error("Tên dự án không được bỏ trống!")
                else:
                    db.execute_query("""
                        INSERT INTO projects (name, description, start_date, end_date, status, progress)
                        VALUES (?, ?, ?, ?, ?, 0)
                    """, (p_name, p_desc, str(p_start), str(p_end), p_status))
                    st.success("Đã thêm mới dự án thành công!")
                    st.rerun()

        # Tiện ích Xóa dự án nhanh bằng ID
        st.markdown("**Tính năng nâng cao**")
        with st.expander("❌ Xóa / Cập nhật trạng thái dự án"):
            all_p = db.execute_query("SELECT id, name FROM projects")
            if all_p:
                p_options = {p[1]: p[0] for p in all_p}
                selected_p_del = st.selectbox("Chọn dự án cần xử lý:", list(p_options.keys()))
                
                col_btn1, col_btn2 = st.columns(2)
                if col_btn1.button("Xóa Dự Án", type="primary"):
                    db.execute_query("DELETE FROM projects WHERE id=?", (p_options[selected_p_del],))
                    st.success("Đã xóa sạch dữ liệu dự án thành công!")
                    st.rerun()
                
                new_status = col_btn2.selectbox("Đổi trạng thái:", ["Chưa bắt đầu", "Đang thực hiện", "Hoàn thành"], key="status_change")
                if st.button("Cập Nhật Trạng Thái"):
                    db.execute_query("UPDATE projects SET status=? WHERE id=?", (new_status, p_options[selected_p_del]))
                    st.success("Cập nhật trạng thái thành công!")
                    st.rerun()

    with col_list:
        st.markdown("**Danh Sách Dự Án Hệ Thống**")
        rows_p = db.execute_query("SELECT id, name, start_date, end_date, progress, status FROM projects ORDER BY id DESC")
        if rows_p:
            df_p = pd.DataFrame(rows_p, columns=["Mã DA", "Tên Dự Án", "Ngày Bắt Đầu", "Hạn Hoàn Thành", "Tiến Độ", "Trạng Thái"])
            st.dataframe(df_p, use_container_width=True, hide_index=True)
        else:
            st.info("Chưa có dự án nào trong hệ thống CSDL.")

# =====================================================================
# TAB 3: QUẢN LÝ THÀNH VIÊN
# =====================================================================
with tab_mem:
    st.subheader("Quản trị danh sách Thành Viên")
    col_m_form, col_m_list = st.columns([1, 2])

    with col_m_form:
        st.markdown("**Thông Tin Thành Viên**")
        with st.form("member_form", clear_on_submit=True):
            m_name = st.text_input("Họ tên *:")
            m_role = st.text_input("Vai trò / Vị trí:")
            m_score = st.slider("Điểm năng lực (1 - 100):", min_value=1, max_value=100, value=50)
            m_skills = st.text_input("Kỹ năng chính (Phân tách bằng dấu phẩy):")
            m_notes = st.text_area("Ghi chú:")
            
            m_submitted = st.form_submit_button("Thêm Thành Viên")
            if m_submitted:
                if not m_name:
                    st.error("Họ tên không được để trống!")
                else:
                    db.execute_query("""
                        INSERT INTO members (fullname, role, capability_score, skills, notes)
                        VALUES (?, ?, ?, ?, ?)
                    """, (m_name, m_role, m_score, m_skills, m_notes))
                    st.success("Đã lưu thông tin nhân sự thành công!")
                    st.rerun()

        with st.expander("❌ Xóa nhân sự khỏi hệ thống"):
            all_m = db.execute_query("SELECT id, fullname FROM members")
            if all_m:
                m_options = {m[1]: m[0] for m in all_m}
                selected_m_del = st.selectbox("Chọn nhân sự muốn xóa:", list(m_options.keys()))
                if st.button("Xác Nhận Xóa Nhân Sự", type="primary"):
                    db.execute_query("DELETE FROM members WHERE id=?", (m_options[selected_m_del],))
                    st.success("Đã xóa nhân sự khỏi hệ thống.")
                    st.rerun()

    with col_m_list:
        st.markdown("**Danh Sách Nhân Sự Hiện Tại**")
        rows_m = db.execute_query("SELECT id, fullname, role, capability_score, skills, notes FROM members ORDER BY id DESC")
        if rows_m:
            df_m = pd.DataFrame(rows_m, columns=["Mã số", "Họ Tên", "Vị Trí/Vai Trò", "Điểm Năng Lực", "Kỹ Năng", "Ghi Chú"])
            st.dataframe(df_m, use_container_width=True, hide_index=True)
        else:
            st.info("Hệ thống chưa ghi nhận thành viên nào.")

# =====================================================================
# TAB 4: QUẢN LÝ CÔNG VIỆC
# =====================================================================
with tab_task:
    st.subheader("Quản lý danh sách Công Việc")
    
    # Lấy thông tin mapping liên kết các bảng
    projects = db.execute_query("SELECT id, name FROM projects")
    members = db.execute_query("SELECT id, fullname FROM members")
    
    p_map = {p[1]: p[0] for p in projects}
    m_map = {m[1]: m[0] for m in members}

    with st.expander("➕ Gán thêm công việc thủ công"):
        if not projects or not members:
            st.warning("Vui lòng bổ sung đầy đủ Dự án và Thành viên trước khi tạo Task.")
        else:
            with st.form("task_manual_form", clear_on_submit=True):
                t_project = st.selectbox("Thuộc dự án:", list(p_map.keys()))
                t_member = st.selectbox("Giao cho thành viên:", list(m_map.keys()))
                t_title = st.text_input("Tiêu đề công việc *:")
                t_priority = st.selectbox("Độ ưu tiên:", ["Cao", "Trung bình", "Thấp"])
                t_difficulty = st.selectbox("Mức độ khó:", ["Khó", "Trung bình", "Dễ"])
                t_end = st.date_input("Hạn hoàn thành công việc:", datetime.now())
                t_status = st.selectbox("Trạng thái xử lý:", ["Chưa thực hiện", "Đang làm", "Hoàn thành"])

                if st.form_submit_button("Lưu Công Việc"):
                    if not t_title:
                        st.error("Tiêu đề công việc bắt buộc phải nhập!")
                    else:
                        db.execute_query("""
                            INSERT INTO tasks (project_id, member_id, title, priority, end_date, status, difficulty)
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                        """, (p_map[t_project], m_map[t_member], t_title, t_priority, str(t_end), t_status, t_difficulty))
                        st.success("Đã tạo và gán Task thành công!")
                        st.rerun()

    st.markdown("**Bảng phân công chi tiết công việc hiện có**")
    query_tasks = """
        SELECT t.id, p.name, m.fullname, t.title, t.priority, t.difficulty, t.end_date, t.status 
        FROM tasks t
        LEFT JOIN projects p ON t.project_id = p.id
        LEFT JOIN members m ON t.member_id = m.id
        ORDER BY t.id DESC
    """
    rows_t = db.execute_query(query_tasks)
    if rows_t:
        df_t = pd.DataFrame(rows_t, columns=["Mã Task", "Thuộc Dự Án", "Người Thực Hiện", "Nhiệm Vụ", "Độ Ưu Tiên", "Mức Độ Khó", "Hạn Cuối", "Trạng Thái"])
        st.dataframe(df_t, use_container_width=True, hide_index=True)
    else:
        st.info("Chưa có công việc nào được gán.")

# =====================================================================
# TAB 5: AI PHÂN TÍCH DỰ ÁN
# =====================================================================
with tab_ai:
    st.subheader("🧠 Trí Tuệ Nhân Tạo Sinh & Phân Phối Công Việc Tự Động")
    st.write("Nhập thông tin dự thảo thô, hệ thống AI Engine sẽ tự bóc tách các giai đoạn và gán việc dựa trên điểm năng lực tối ưu.")

    ai_p_name = st.text_input("Tên dự án AI cần phân tích:", placeholder="Ví dụ: Hệ thống chấm công nhận diện khuôn mặt")
    ai_p_desc = st.text_area("Mô tả tóm tắt nghiệp vụ:")
    ai_p_goals = st.text_input("Mục tiêu cốt lõi của dự án:")

    if st.button("🚀 Kích Hoạt Bộ Lõi AI Phân Tích", type="primary"):
        if not ai_p_name or not ai_p_desc:
            st.error("Vui lòng điền Tên dự án và Mô tả nghiệp vụ để AI có dữ liệu phân tích!")
        else:
            # Lấy danh sách thành viên hiện có để thuật toán đối sánh năng lực
            available_m = db.execute_query("SELECT id, fullname, role, capability_score FROM members")
            
            with st.spinner("Hệ thống AI Engine đang tính toán ma trận trọng số lực lượng..."):
                phases, assigned_tasks = AIPredictionEngine.analyze_and_generate(ai_p_name, ai_p_desc, ai_p_goals, available_m)
            
            st.success("💥 Phân tích hoàn tất! Dưới đây là kế hoạch đề xuất từ AI:")
            
            # Hiển thị cấu trúc giai đoạn phát hiện được
            st.markdown("#### 📅 Các giai đoạn phát triển đề xuất:")
            for p in phases:
                st.write(f"✔️ **{p['name']}** (Từ khóa nhận diện: `{p['keyword']}`)")
            
            # Hiển thị bảng phân công công việc chi tiết
            st.markdown("#### 📋 Chi tiết các Task tự động gán cho nhân sự:")
            df_ai_res = pd.DataFrame(assigned_tasks)
            # Format lại cột hiển thị cho đẹp mắt
            df_ai_res.columns = ["Tiêu đề công việc", "Độ khó", "Độ ưu tiên", "ID Nhân sự gán", "Nhân sự được chọn", "Điểm năng lực"]
            st.dataframe(df_ai_res, use_container_width=True, hide_index=True)
            
            # Lưu tạm vào session_state để người dùng lưu vào database nếu muốn
            st.session_state.temp_ai_tasks = assigned_tasks
            st.session_state.temp_ai_project_name = ai_p_name
            st.session_state.temp_ai_project_desc = ai_p_desc

    # Nếu đã chạy AI xong thì hiện nút lưu vào DB thực tế
    if "temp_ai_tasks" in st.session_state:
        st.markdown("---")
        if st.button("💾 Chấp nhận và Đồng bộ kế hoạch này vào Cơ sở dữ liệu"):
            # 1. Tạo dự án mới vào bảng projects
            db.execute_query("""
                INSERT INTO projects (name, description, start_date, end_date, status, progress)
                VALUES (?, ?, ?, ?, ?, 0)
            """, (st.session_state.temp_ai_project_name, st.session_state.temp_ai_project_desc, datetime.now().strftime("%Y-%m-%d"), "2026-12-31", "Chưa bắt đầu"))
            
            # Lấy ID của dự án vừa tạo
            new_proj_id = db.execute_query("SELECT last_insert_rowid()")[0][0]
            
            # 2. Đổ toàn bộ task do AI sinh ra vào bảng tasks
            for task in st.session_state.temp_ai_tasks:
                db.execute_query("""
                    INSERT INTO tasks (project_id, member_id, title, priority, end_date, status, difficulty)
                    VALUES (?, ?, ?, ?, ?, 'Chưa thực hiện', ?)
                """, (new_proj_id, task["assigned_member_id"], task["title"], task["priority"], "2026-12-31", task["difficulty"]))
                
            st.success(f"🎉 Đã khởi tạo thành công Dự án mới mang ID #{new_proj_id} cùng toàn bộ danh sách phân công việc vào database!")
            # Xóa bộ nhớ tạm
            del st.session_state.temp_ai_tasks
            st.rerun()