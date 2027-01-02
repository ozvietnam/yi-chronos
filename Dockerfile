# syntax=docker/dockerfile:1.7

# ════════════════════════════════════════════════════════════
# Stage 1: Build Vue webapp
# ════════════════════════════════════════════════════════════
FROM node:20-alpine AS webapp-builder

WORKDIR /build

# Cache npm install layer
COPY client/webapp/package.json client/webapp/package-lock.json* ./
RUN npm install --no-audit --no-fund

# Build Vue dist (tự host MediaPipe WASM + face_landmarker.task + hand_landmarker.task — decisions/0065, 0068)
COPY client/webapp/ ./
COPY scripts/fetch-mediapipe-models.mjs /fetch-mediapipe-models.mjs
RUN node /fetch-mediapipe-models.mjs --pkg-dir /build/node_modules/@mediapipe/tasks-vision --out /build/public/models/mediapipe
RUN npm run build

# ════════════════════════════════════════════════════════════
# Stage 2: Python runtime
# ════════════════════════════════════════════════════════════
FROM python:3.14-slim AS runtime

# Use Asia/Ho_Chi_Minh timezone (matches Anh's locale)
ENV TZ=Asia/Ho_Chi_Minh \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

# Install minimal system deps + WeasyPrint libs (Pango/Cairo/HarfBuzz for PDF rendering)
# Build deps (g++ + python3-dev) needed for sxtwl + ephem C++ extensions on Python 3.14
# (sxtwl chưa có wheel cp314 trên PyPI tại thời điểm Python 3.14 release)
RUN apt-get update && apt-get install -y --no-install-recommends \
    tzdata \
    curl \
    sqlite3 \
    g++ \
    patchelf \
    python3-dev \
    libpango-1.0-0 \
    libpangoft2-1.0-0 \
    libpangocairo-1.0-0 \
    libcairo2 \
    libharfbuzz0b \
    libgdk-pixbuf-2.0-0 \
    libffi8 \
    libfontconfig1 \
    shared-mime-info \
    fonts-dejavu-core \
    fonts-noto-cjk \
    && rm -rf /var/lib/apt/lists/* \
    && ln -sf /usr/share/zoneinfo/$TZ /etc/localtime

# WORKDIR matches Mac path to keep absolute path references working
# (Future cleanup task: refactor 20+ hardcoded paths to Path(__file__).resolve()...)
WORKDIR /Users/ozvietnamdesktop/Desktop/yi

# Install Python deps — cài từ requirements.lock (PIN CHÍNH XÁC cây phụ thuộc → build
# tái lập, chống drift + supply-chain). requirements.txt giữ làm intent (review 2026-06-21).
COPY requirements.txt requirements.lock ./
RUN pip install --upgrade pip && pip install -r requirements.lock

# sxtwl sdist build trên cp314 có thể link THIẾU libstdc++ (incident 2026-06-11:
# _sxtwl.so undefined symbol __cxxabiv1::__class_type_info → 500 toàn bộ from-birth).
# patchelf ép thêm DT_NEEDED libstdc++, rồi import-check để build FAIL SỚM nếu vẫn hỏng.
RUN patchelf --add-needed libstdc++.so.6 /usr/local/lib/python3.14/site-packages/_sxtwl*.so 2>/dev/null || true
RUN python3 -c "import sxtwl, ephem; print('sxtwl + ephem import OK')"

# Copy source (data/ excluded via .dockerignore, mounted at runtime)
COPY api/ ./api/
COPY core/ ./core/
COPY engine/ ./engine/
COPY collectors/ ./collectors/

# Copy knowledge citations (knowledge from sách — version-controlled,
# must be in image, not via volume mount which contains user data).
# Volume mount /opt/yi-chronos/data sẽ shadow data/ → cần copy skills/
# vào path KHÁC trong image, hoặc copy vào data/ rồi container đọc
# direct nhưng runtime volume mount sẽ overwrite. Workaround: copy
# vào /app/embedded_data/, engine resolve path qua env var.
RUN mkdir -p ./embedded_data/hermes_yi/skills
COPY data/hermes_yi/skills/kinh-dich/ ./embedded_data/hermes_yi/skills/kinh-dich/

# Restored books markdown (live reading library)
# Path /app/embedded_data/restored_books/ — engine resolve qua env hoặc fallback
RUN mkdir -p ./embedded_data/restored_books
COPY data/restored_books/ ./embedded_data/restored_books/

# Seed JSON paradigm files (cung Phu Thê Trung Châu, Mai Hoa thời tiết, Bát Tự ...)
# Volume mount /opt/yi-chronos/data shadows data/, so seeds must be in embedded_data/
RUN mkdir -p ./embedded_data/seeds
COPY data/seeds/ ./embedded_data/seeds/

# Tử Vi paradigm tables — engine mieu_vuong_ham, chinh_tinh, cach_cuc... load runtime
RUN mkdir -p ./embedded_data/tu_vi
COPY data/tu_vi/ ./embedded_data/tu_vi/

# Lời Kinh Dịch (64 quẻ, 384 hào) và bảng câu sách Mai Hoa (ADR-0044): mã đọc lúc chạy, thiếu là cổng gieo quẻ báo lỗi
COPY data/kinh_dich/ ./embedded_data/kinh_dich/
COPY data/mai_hoa/ ./embedded_data/mai_hoa/

# Tử Vi Q1 master dicts (NGHĨA sao + cách cục) — concept_dict + cach_cuc_dict load runtime;
# thiếu → Chân Dung hiện tên cách cục/sao mà KHÔNG có nghĩa (bug prod 2026-06-24).
RUN mkdir -p ./embedded_data/yi_publishing/q1_tuvi/master
COPY data/yi_publishing/q1_tuvi/master/concepts_index.json data/yi_publishing/q1_tuvi/master/cach_cuc_index.json ./embedded_data/yi_publishing/q1_tuvi/master/

# Thần Số học master dicts — engine than_so load runtime (Chân Dung mục Thần Số)
RUN mkdir -p ./embedded_data/than_so/master
COPY data/than_so/master/ ./embedded_data/than_so/master/

# Gói từ điển 4 cột & quy luật nguyên văn W01..W04 (corpus_waves + strata12_grounding đọc lúc chạy)
RUN mkdir -p ./embedded_data/du-lieu-thi-diem
COPY docs/nghien-cuu/du-lieu-thi-diem/*.json ./embedded_data/du-lieu-thi-diem/

# Ma trận 24 tiết khí Khí Sắc, 4 sơ đồ SVG & 299 ấn phẩm PDF công cộng (tránh ổ gắn ngoài data/ che mất)
# Nhúng tường minh 299 PDF công cộng (0 glob): 1 lệnh COPY đơn + 3 khối COPY đa tệp (4 lệnh COPY tổng) giữ Stage 2 xa trần 127 layer Docker.
# Riêng nhan-tuong-linh-khu-ngu-sac-v1.0.pdf giữ dòng COPY đơn để tương thích tests/test_nhan_tuong_tiet_khi_khi_sac.py.
RUN mkdir -p ./embedded_data/nhan_tuong ./embedded_data/nhan_tuong_svg ./embedded_data/published
COPY data/nhan_tuong/dot7_24_tiet_khi_khi_sac.json ./embedded_data/nhan_tuong/
COPY docs/nghien-cuu-nhan-tuong/hinh/*.svg ./embedded_data/nhan_tuong_svg/
COPY data/published/nhan-tuong-linh-khu-ngu-sac-v1.0.pdf ./embedded_data/published/
# Nhóm PDF tường minh 1/3 (24 tệp, 0 glob)
COPY \
    data/published/balliett-philosophy-of-numbers-v2.0.pdf \
    data/published/bat-tu-thuc-chung-tong-hop-v15.0.pdf \
    data/published/cach-cuc-toan-thu-q1-v1.0.pdf \
    data/published/campbell-1931-inclusion-tham-chieu-viet-v1.0.pdf \
    data/published/chieu-dom-nhap-cot-q4-v1.0.pdf \
    data/published/chu-dich-luoc-le-vuong-bat-v1.0.pdf \
    data/published/chu-dich-tham-dong-khe-v1.0.pdf \
    data/published/dao-tang-tu-vi-dau-so-v1.0.pdf \
    data/published/dong-y-hoang-cuc-thuc-chung-tong-hop-v1.0.pdf \
    data/published/ham-long-kinh-duong-quan-tung-v1.0.pdf \
    data/published/hiep-ky-bien-phuong-ban-nguyen-v1.0.pdf \
    data/published/hiep-ky-than-sat-nghi-ky-v1.0.pdf \
    data/published/hoai-nam-tu-tu-thien-v1.0.pdf \
    data/published/hoang-cuc-kinh-the-quan-vat-v1.0.pdf \
    data/published/hoang-de-81-nan-kinh-v1.0.pdf \
    data/published/hoang-de-am-phu-kinh-giang-nghia-v1.0.pdf \
    data/published/hoang-de-noi-kinh-linh-khu-v1.0.pdf \
    data/published/hoang-de-noi-kinh-ngu-van-luc-khi-v1.0.pdf \
    data/published/hoang-de-trach-kinh-v1.0.pdf \
    data/published/hong-pham-hoang-cuc-noi-thien-v1.0.pdf \
    data/published/hua-chan-quan-ngoc-hap-ky-v1.0.pdf \
    data/published/huyen-vi-con-so-westcott-1911-v1.0.pdf \
    data/published/kinh-dich-kinh-truyen-thich-tu-v1.0.pdf \
    data/published/kinh-dich-thuyet-van-giai-tu-v1.0.pdf \
    ./embedded_data/published/
# Nhóm PDF tường minh 2/3 (227 tệp, 0 glob)
COPY \
    data/published/kinh-thi-dich-truyen-bat-cung-v1.0.pdf \
    data/published/ky-mon-don-giap-dien-nghia-v1.0.pdf \
    data/published/ky-mon-thong-tong-yen-ba-v1.0.pdf \
    data/published/linh-ky-kinh-125-que-v1.0.pdf \
    data/published/luc-hao-mai-hoa-lien-hoa-thuc-chung-tong-hop-v1.0.pdf \
    data/published/luc-nham-chi-nam-dai-toan-v1.0.pdf \
    data/published/luc-nham-dai-toan-quyen-1-2-v1.0.pdf \
    data/published/luc-nham-dai-toan-quyen-3-4-v1.0.pdf \
    data/published/luc-nham-dai-toan-quyen-5-6-v1.0.pdf \
    data/published/nghi-long-kinh-thap-van-v1.0.pdf \
    data/published/ngu-hanh-dai-nghia-v1.0.pdf \
    data/published/nhan-tuong-adam-smith-1853-v1.0.pdf \
    data/published/nhan-tuong-alexander-bain-1859-v1.0.pdf \
    data/published/nhan-tuong-aristotle-1898-v1.0.pdf \
    data/published/nhan-tuong-aristotle-rhetoric-1857-v1.0.pdf \
    data/published/nhan-tuong-bacon-1909-v1.0.pdf \
    data/published/nhan-tuong-bang-giam-co-dien-v1.0.pdf \
    data/published/nhan-tuong-blaise-pascal-1888-v1.0.pdf \
    data/published/nhan-tuong-carpenter-1881-v1.0.pdf \
    data/published/nhan-tuong-charles-lamb-1869-v1.0.pdf \
    data/published/nhan-tuong-chesterton-1909-v1.0.pdf \
    data/published/nhan-tuong-chesterfield-1901-v1.0.pdf \
    data/published/nhan-tuong-charles-bell-giai-phau-1844-v1.0.pdf \
    data/published/nhan-tuong-cheiro-galton-thuc-chung-v1.0.pdf \
    data/published/nhan-tuong-cicero-1892-v1.0.pdf \
    data/published/nhan-tuong-dao-duc-kinh-v1.0.pdf \
    data/published/nhan-tuong-darwin-bieu-cam-1872-v1.0.pdf \
    data/published/nhan-tuong-david-hume-1889-v1.0.pdf \
    data/published/nhan-tuong-duchenne-1862-v1.0.pdf \
    data/published/nhan-tuong-emerson-1908-v1.0.pdf \
    data/published/nhan-tuong-hieu-kinh-v1.0.pdf \
    data/published/nhan-tuong-epictetus-1877-v1.0.pdf \
    data/published/nhan-tuong-francis-warner-1885-v1.0.pdf \
    data/published/nhan-tuong-franklin-tu-truyen-1859-v1.0.pdf \
    data/published/nhan-tuong-gracian-1892-v1.0.pdf \
    data/published/nhan-tuong-hazlitt-1910-v1.0.pdf \
    data/published/nhan-tuong-helmholtz-1895-v1.0.pdf \
    data/published/nhan-tuong-hippocrates-1849-v1.0.pdf \
    data/published/nhan-tuong-hoai-nam-tu-tinh-than-v1.0.pdf \
    data/published/nhan-tuong-john-locke-1889-v1.0.pdf \
    data/published/nhan-tuong-james-sully-1902-v1.0.pdf \
    data/published/nhan-tuong-jastrow-1900-v1.0.pdf \
    data/published/nhan-tuong-john-ruskin-1909-v1.0.pdf \
    data/published/nhan-tuong-john-dewey-1910-v1.0.pdf \
    data/published/nhan-tuong-holmes-1889-v1.0.pdf \
    data/published/nhan-tuong-xenophon-1899-v1.0.pdf \
    data/published/nhan-tuong-kempis-1884-v1.0.pdf \
    data/published/nhan-tuong-kropotkin-1902-v1.0.pdf \
    data/published/nhan-tuong-boethius-1897-v1.0.pdf \
    data/published/nhan-tuong-wagner-1901-v1.0.pdf \
    data/published/nhan-tuong-palmer-1897-v1.0.pdf \
    data/published/nhan-tuong-descartes-1903-v1.0.pdf \
    data/published/nhan-tuong-bacon-novum-organum-1901-v1.0.pdf \
    data/published/nhan-tuong-plato-1900-v1.0.pdf \
    data/published/nhan-tuong-lucretius-1880-v1.0.pdf \
    data/published/nhan-tuong-faraday-1908-v1.0.pdf \
    data/published/nhan-tuong-tyndall-1871-v1.0.pdf \
    data/published/nhan-tuong-berkeley-1878-v1.0.pdf \
    data/published/nhan-tuong-huxley-1898-v1.0.pdf \
    data/published/nhan-tuong-aristotle-poetics-1895-v1.0.pdf \
    data/published/nhan-tuong-newman-1873-v1.0.pdf \
    data/published/nhan-tuong-goethe-1883-v1.0.pdf \
    data/published/nhan-tuong-bergson-1911-v1.0.pdf \
    data/published/nhan-tuong-pater-1888-v1.0.pdf \
    data/published/nhan-tuong-arnold-1875-v1.0.pdf \
    data/published/nhan-tuong-mach-1897-v1.0.pdf \
    data/published/nhan-tuong-coleridge-1907-v1.0.pdf \
    data/published/nhan-tuong-kant-1890-v1.0.pdf \
    data/published/nhan-tuong-santayana-1896-v1.0.pdf \
    data/published/nhan-tuong-white-1890-v1.0.pdf \
    data/published/nhan-tuong-reid-1823-v1.0.pdf \
    data/published/nhan-tuong-royce-1908-v1.0.pdf \
    data/published/nhan-tuong-schiller-1884-v1.0.pdf \
    data/published/nhan-tuong-burke-1823-v1.0.pdf \
    data/published/nhan-tuong-lessing-1887-v1.0.pdf \
    data/published/nhan-tuong-spencer-1898-v1.0.pdf \
    data/published/nhan-tuong-walton-1897-v1.0.pdf \
    data/published/nhan-tuong-helps-1888-v1.0.pdf \
    data/published/nhan-tuong-morley-1901-v1.0.pdf \
    data/published/nhan-tuong-maeterlinck-1898-v1.0.pdf \
    data/published/nhan-tuong-hoffding-1904-v1.0.pdf \
    data/published/nhan-tuong-bosanquet-1897-v1.0.pdf \
    data/published/nhan-tuong-clifford-1901-v1.0.pdf \
    data/published/nhan-tuong-green-1883-v1.0.pdf \
    data/published/nhan-tuong-sidgwick-1907-v1.0.pdf \
    data/published/nhan-tuong-stout-1899-v1.0.pdf \
    data/published/nhan-tuong-butler-1910-v1.0.pdf \
    data/published/nhan-tuong-bagehot-1873-v1.0.pdf \
    data/published/nhan-tuong-morgan-1903-v1.0.pdf \
    data/published/nhan-tuong-cooley-1902-v1.0.pdf \
    data/published/nhan-tuong-tarde-1903-v1.0.pdf \
    data/published/nhan-tuong-baldwin-1906-v1.0.pdf \
    data/published/nhan-tuong-mcdougall-1912-v1.0.pdf \
    data/published/nhan-tuong-lotze-1885-v1.0.pdf \
    data/published/nhan-tuong-lewes-1879-v1.0.pdf \
    data/published/nhan-tuong-amiel-1885-v1.0.pdf \
    data/published/nhan-tuong-william-james-talks-1899-v1.0.pdf \
    data/published/nhan-tuong-carlyle-1906-v1.0.pdf \
    data/published/nhan-tuong-herbart-1908-v1.0.pdf \
    data/published/nhan-tuong-comenius-1907-v1.0.pdf \
    data/published/nhan-tuong-pestalozzi-1894-v1.0.pdf \
    data/published/nhan-tuong-poincare-1905-v1.0.pdf \
    data/published/nhan-tuong-ellen-key-1909-v1.0.pdf \
    data/published/nhan-tuong-john-muir-1909-v1.0.pdf \
    data/published/nhan-tuong-rousseau-1892-v1.0.pdf \
    data/published/nhan-tuong-montessori-1912-v1.0.pdf \
    data/published/nhan-tuong-froebel-1887-v1.0.pdf \
    data/published/nhan-tuong-washington-1904-v1.0.pdf \
    data/published/nhan-tuong-dewey-1909-v1.0.pdf \
    data/published/nhan-tuong-john-stuart-mill-1867-v1.0.pdf \
    data/published/nhan-tuong-la-bruyere-1885-v1.0.pdf \
    data/published/nhan-tuong-la-rochefoucauld-1896-v1.0.pdf \
    data/published/nhan-tuong-lavater-pocket-1817-v1.0.pdf \
    data/published/nhan-tuong-le-ky-nhac-ky-v1.0.pdf \
    data/published/nhan-tuong-le-ky-bieu-ky-v1.0.pdf \
    data/published/nhan-tuong-le-ky-dai-hoc-v1.0.pdf \
    data/published/nhan-tuong-le-ky-hoc-ky-v1.0.pdf \
    data/published/nhan-tuong-le-ky-khuc-le-v1.0.pdf \
    data/published/nhan-tuong-le-ky-nho-hanh-v1.0.pdf \
    data/published/nhan-tuong-le-ky-ngoc-tao-v1.0.pdf \
    data/published/nhan-tuong-le-ky-trung-dung-v1.0.pdf \
    data/published/nhan-tuong-le-ky-tri-y-v1.0.pdf \
    data/published/nhan-tuong-le-ky-thieu-nghi-v1.0.pdf \
    data/published/nhan-tuong-lubbock-pleasures-1896-v1.0.pdf \
    data/published/nhan-tuong-luan-ngu-duong-hoa-v1.0.pdf \
    data/published/nhan-tuong-luan-ngu-hien-van-v1.0.pdf \
    data/published/nhan-tuong-luan-ngu-bat-dat-v1.0.pdf \
    data/published/nhan-tuong-luan-ngu-cong-da-trang-v1.0.pdf \
    data/published/nhan-tuong-luan-ngu-hoc-nhi-v1.0.pdf \
    data/published/nhan-tuong-luan-ngu-huong-dang-v1.0.pdf \
    data/published/nhan-tuong-luan-ngu-ly-nhan-v1.0.pdf \
    data/published/nhan-tuong-luan-ngu-nghieu-viet-v1.0.pdf \
    data/published/nhan-tuong-manh-tu-ly-lau-ha-v1.0.pdf \
    data/published/nhan-tuong-manh-tu-cao-tu-ha-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-tieu-dao-du-v1.0.pdf \
    data/published/nhan-tuong-manh-tu-cong-ton-suu-ha-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-te-vat-luan-v1.0.pdf \
    data/published/nhan-tuong-manh-tu-dang-van-cong-thuong-v1.0.pdf \
    data/published/nhan-tuong-le-ky-le-van-v1.0.pdf \
    data/published/nhan-tuong-tuan-tu-giai-te-v1.0.pdf \
    data/published/nhan-tuong-tuan-tu-chinh-danh-v1.0.pdf \
    data/published/nhan-tuong-tuan-tu-thien-luan-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-dai-tong-su-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-ung-de-vuong-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-khac-y-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-thien-tinh-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-thien-dao-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-thien-dia-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-tri-bac-du-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-thien-van-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-son-moc-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-dien-tu-phuong-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-ngoai-vat-v1.0.pdf \
    data/published/nhan-tuong-liet-tu-trong-ni-v1.0.pdf \
    data/published/nhan-tuong-liet-tu-thang-van-v1.0.pdf \
    data/published/nhan-tuong-liet-tu-thuyet-phu-v1.0.pdf \
    data/published/nhan-tuong-liet-tu-hoang-de-v1.0.pdf \
    data/published/nhan-tuong-liet-tu-thien-thuy-v1.0.pdf \
    data/published/nhan-tuong-liet-tu-chu-muc-vuong-v1.0.pdf \
    data/published/nhan-tuong-liet-tu-luc-menh-v1.0.pdf \
    data/published/nhan-tuong-liet-tu-duong-chu-v1.0.pdf \
    data/published/nhan-tuong-manh-tu-luong-hue-vuong-thuong-v1.0.pdf \
    data/published/nhan-tuong-manh-tu-luong-hue-vuong-ha-v1.0.pdf \
    data/published/nhan-tuong-manh-tu-dang-van-cong-ha-v1.0.pdf \
    data/published/nhan-tuong-manh-tu-van-chuong-ha-v1.0.pdf \
    data/published/nhan-tuong-manh-tu-van-chuong-thuong-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-tu-vo-quy-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-canh-tang-so-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-chi-lac-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-tac-duong-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-ngu-ngon-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-ngu-phu-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-liet-ngu-khau-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-thien-ha-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-tai-huu-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-nhuong-vuong-v1.0.pdf \
    data/published/nhan-tuong-tuan-tu-bat-cau-v1.0.pdf \
    data/published/nhan-tuong-tuan-tu-vinh-nhuc-v1.0.pdf \
    data/published/nhan-tuong-tuan-tu-le-luan-v1.0.pdf \
    data/published/nhan-tuong-tuan-tu-nhac-luan-v1.0.pdf \
    data/published/nhan-tuong-tuan-tu-nho-hieu-v1.0.pdf \
    data/published/nhan-tuong-tuan-tu-vuong-che-v1.0.pdf \
    data/published/nhan-tuong-tuan-tu-dai-luoc-v1.0.pdf \
    data/published/nhan-tuong-tuan-tu-zheng-lun-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-thuyet-kiem-v1.0.pdf \
    data/published/nhan-tuong-tuan-tu-huu-toa-v1.0.pdf \
    data/published/nhan-tuong-tuan-tu-phap-hanh-v1.0.pdf \
    data/published/nhan-tuong-tuan-tu-tu-dao-v1.0.pdf \
    data/published/nhan-tuong-tuan-tu-ai-cong-v1.0.pdf \
    data/published/nhan-tuong-tuan-tu-nghieu-van-v1.0.pdf \
    data/published/nhan-tuong-hoai-nam-tu-tu-vu-v1.0.pdf \
    data/published/nhan-tuong-quan-tu-tam-thuat-thuong-v1.0.pdf \
    data/published/nhan-tuong-quan-tu-tam-thuat-ha-v1.0.pdf \
    data/published/nhan-tuong-hoai-nam-tu-nguyen-dao-v1.0.pdf \
    data/published/nhan-tuong-le-ky-kinh-giai-v1.0.pdf \
    data/published/nhan-tuong-hoai-nam-tu-thuyen-ngon-v1.0.pdf \
    data/published/nhan-tuong-hoai-nam-tu-thai-toc-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-thu-thuy-v1.0.pdf \
    data/published/nhan-tuong-luan-ngu-nhan-uyen-v1.0.pdf \
    data/published/nhan-tuong-luan-ngu-quy-thi-v1.0.pdf \
    data/published/nhan-tuong-luan-ngu-shuer-v1.0.pdf \
    data/published/nhan-tuong-luan-ngu-thai-ba-v1.0.pdf \
    data/published/nhan-tuong-luan-ngu-ve-linh-cong-v1.0.pdf \
    data/published/nhan-tuong-luan-ngu-tu-han-v1.0.pdf \
    data/published/nhan-tuong-luan-ngu-tu-lo-v1.0.pdf \
    data/published/nhan-tuong-luan-ngu-tu-truong-v1.0.pdf \
    data/published/nhan-tuong-luan-ngu-tien-tien-v1.0.pdf \
    data/published/nhan-tuong-luan-ngu-ung-da-v1.0.pdf \
    data/published/nhan-tuong-luan-ngu-vi-chinh-v1.0.pdf \
    data/published/nhan-tuong-luan-ngu-vi-tu-v1.0.pdf \
    data/published/nhan-tuong-ma-y-thai-thanh-v1.0.pdf \
    data/published/nhan-tuong-manh-tu-tan-tam-ha-v1.0.pdf \
    data/published/nhan-tuong-manh-tu-ly-lau-thuong-v1.0.pdf \
    data/published/nhan-tuong-mantegazza-1890-v1.0.pdf \
    data/published/nhan-tuong-marcus-aurelius-1876-v1.0.pdf \
    data/published/nhan-tuong-mengzi-cao-tu-v1.0.pdf \
    data/published/nhan-tuong-mengzi-duong-khi-v1.0.pdf \
    data/published/nhan-tuong-mengzi-tan-tam-v1.0.pdf \
    data/published/nhan-tuong-montaigne-1877-v1.0.pdf \
    data/published/nhan-tuong-mosso-1896-v1.0.pdf \
    data/published/nhan-tuong-ngoc-quan-chieu-than-cuc-v1.0.pdf \
    data/published/nhan-tuong-nguyet-ba-dong-trung-ky-v1.0.pdf \
    data/published/nhan-tuong-osler-aequanimitas-1906-v1.0.pdf \
    data/published/nhan-tuong-ribot-1897-v1.0.pdf \
    data/published/nhan-tuong-samuel-johnson-1903-v1.0.pdf \
    data/published/nhan-tuong-samuel-smiles-1872-v1.0.pdf \
    data/published/nhan-tuong-scripture-1902-v1.0.pdf \
    ./embedded_data/published/
# Nhóm PDF tường minh 3/3 (47 tệp, 0 glob)
COPY \
    data/published/nhan-tuong-nhan-luan-dai-thong-phu-v1.0.pdf \
    data/published/nhan-tuong-nhan-vat-chi-v1.0.pdf \
    data/published/nhan-tuong-plutarch-1874-v1.0.pdf \
    data/published/nhan-tuong-quan-tu-noi-nghiep-v1.0.pdf \
    data/published/nhan-tuong-quintilian-1903-v1.0.pdf \
    data/published/nhan-tuong-seneca-1889-v1.0.pdf \
    data/published/nhan-tuong-sherrington-1906-v1.0.pdf \
    data/published/nhan-tuong-spectator-1894-v1.0.pdf \
    data/published/nhan-tuong-spinoza-ethics-1901-v1.0.pdf \
    data/published/nhan-tuong-stevenson-1881-v1.0.pdf \
    data/published/nhan-tuong-thiet-quan-dao-hua-phu-v1.0.pdf \
    data/published/nhan-tuong-thoreau-walden-1882-v1.0.pdf \
    data/published/nhan-tuong-titchener-1896-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-dat-sinh-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-duc-sung-phu-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-duong-sinh-chu-v1.0.pdf \
    data/published/nhan-tuong-trang-tu-nhan-gian-the-v1.0.pdf \
    data/published/nhan-tuong-tuan-tu-khuyen-hoc-v1.0.pdf \
    data/published/nhan-tuong-tuan-tu-tu-than-v1.0.pdf \
    data/published/nhan-tuong-van-vuong-quan-nhan-v1.0.pdf \
    data/published/nhan-tuong-william-james-1890-v1.0.pdf \
    data/published/nhan-tuong-william-james-1900-v1.0.pdf \
    data/published/nhan-tuong-wundt-1902-v1.0.pdf \
    data/published/phong-thuy-thoi-quan-thien-v1.0.pdf \
    data/published/phong-thuy-thuc-chung-tong-hop-v1.0.pdf \
    data/published/quy-coc-tu-toan-ban-v1.0.pdf \
    data/published/so-tay-phep-an-tu-vi-v1.0.pdf \
    data/published/tam-thuc-thuc-chung-tong-hop-v1.0.pdf \
    data/published/thai-at-kim-kinh-thuc-kinh-v1.0.pdf \
    data/published/thai-huyen-kinh-81-thu-v1.0.pdf \
    data/published/than-so-thuc-chung-tong-hop-v1.0.pdf \
    data/published/thanh-nang-tang-thu-v1.0.pdf \
    data/published/thanh-nang-tu-ao-ngu-to-thu-v1.0.pdf \
    data/published/thien-ngoc-kinh-tu-kho-v1.0.pdf \
    data/published/thiet-ban-ky-mon-thuc-chung-tong-hop-v1.0.pdf \
    data/published/thuong-han-luan-luc-kinh-v1.0.pdf \
    data/published/tiem-hu-phat-vi-luan-v1.0.pdf \
    data/published/tieu-thi-dich-lam-v1.0.pdf \
    data/published/tinh-duyen-lien-mon-thuc-chung-tong-hop-v1.0.pdf \
    data/published/toan-thu-q4-phu-thi-v1.0.pdf \
    data/published/trach-nhat-xong-dat-tet-2027-v1.0.pdf \
    data/published/tu-dien-luc-thu-hu-tu-song-ngu-v1.0.pdf \
    data/published/tu-vi-dau-so-toan-thu-viet-v1.0.pdf \
    data/published/tu-vi-thuc-chung-tong-hop-v2.0.pdf \
    data/published/tu-vi-tinh-hoc-dai-thanh-quyen-1-3-v1.0.pdf \
    data/published/tu-vi-tinh-hoc-dai-thanh-quyen-4-10-v1.0.pdf \
    data/published/tu-vi-truong-qua-tinh-tong-v1.0.pdf \
    ./embedded_data/published/

# Copy Vue dist from stage 1
COPY --from=webapp-builder /build/dist ./client/webapp/dist

# Gunicorn config — CMD chạy `gunicorn -c gunicorn.conf.py`. Thiếu dòng COPY này
# từ 604c654a → container crash-loop "Error: 'gunicorn.conf.py' doesn't exist"
# → live 404 (incident 2026-06-18). Path WORKDIR-relative, KHÔNG bị volume shadow.
COPY gunicorn.conf.py ./

# Create data mount point (actual data via volume)
RUN mkdir -p ./data && chmod 755 ./data

# Expose port
EXPOSE 8000

# Healthcheck
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD curl -f http://127.0.0.1:8000/api/health || exit 1

# P0-4: gunicorn quản N uvicorn worker (đa lõi + HA mỗi instance) thay vì 1 uvicorn.
# Số worker theo WEB_CONCURRENCY (mặc định max(3, 2*cpu+1)). Xem gunicorn.conf.py.
CMD ["gunicorn", "api.main:app", "-c", "gunicorn.conf.py"]
