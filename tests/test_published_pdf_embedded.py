# -*- coding: utf-8 -*-
"""Khóa nhúng đủ 299 ấn phẩm PDF công cộng (tên tường minh, không glob) vào Docker."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[1]

_EXPECTED_PDFS = (
    "balliett-philosophy-of-numbers-v2.0.pdf",
    "bat-tu-thuc-chung-tong-hop-v15.0.pdf",
    "cach-cuc-toan-thu-q1-v1.0.pdf",
    "campbell-1931-inclusion-tham-chieu-viet-v1.0.pdf",
    "chieu-dom-nhap-cot-q4-v1.0.pdf",
    "chu-dich-luoc-le-vuong-bat-v1.0.pdf",
    "chu-dich-tham-dong-khe-v1.0.pdf",
    "dao-tang-tu-vi-dau-so-v1.0.pdf",
    "dong-y-hoang-cuc-thuc-chung-tong-hop-v1.0.pdf",
    "ham-long-kinh-duong-quan-tung-v1.0.pdf",
    "hiep-ky-bien-phuong-ban-nguyen-v1.0.pdf",
    "hiep-ky-than-sat-nghi-ky-v1.0.pdf",
    "hoai-nam-tu-tu-thien-v1.0.pdf",
    "hoang-cuc-kinh-the-quan-vat-v1.0.pdf",
    "hoang-de-81-nan-kinh-v1.0.pdf",
    "hoang-de-am-phu-kinh-giang-nghia-v1.0.pdf",
    "hoang-de-noi-kinh-linh-khu-v1.0.pdf",
    "hoang-de-noi-kinh-ngu-van-luc-khi-v1.0.pdf",
    "hoang-de-trach-kinh-v1.0.pdf",
    "hong-pham-hoang-cuc-noi-thien-v1.0.pdf",
    "hua-chan-quan-ngoc-hap-ky-v1.0.pdf",
    "huyen-vi-con-so-westcott-1911-v1.0.pdf",
    "kinh-dich-kinh-truyen-thich-tu-v1.0.pdf",
    "kinh-dich-thuyet-van-giai-tu-v1.0.pdf",
    "kinh-thi-dich-truyen-bat-cung-v1.0.pdf",
    "ky-mon-don-giap-dien-nghia-v1.0.pdf",
    "ky-mon-thong-tong-yen-ba-v1.0.pdf",
    "linh-ky-kinh-125-que-v1.0.pdf",
    "luc-hao-mai-hoa-lien-hoa-thuc-chung-tong-hop-v1.0.pdf",
    "luc-nham-chi-nam-dai-toan-v1.0.pdf",
    "luc-nham-dai-toan-quyen-1-2-v1.0.pdf",
    "luc-nham-dai-toan-quyen-3-4-v1.0.pdf",
    "luc-nham-dai-toan-quyen-5-6-v1.0.pdf",
    "nghi-long-kinh-thap-van-v1.0.pdf",
    "ngu-hanh-dai-nghia-v1.0.pdf",
    "nhan-tuong-adam-smith-1853-v1.0.pdf",
    "nhan-tuong-alexander-bain-1859-v1.0.pdf",
    "nhan-tuong-aristotle-1898-v1.0.pdf",
    "nhan-tuong-aristotle-rhetoric-1857-v1.0.pdf",
    "nhan-tuong-bacon-1909-v1.0.pdf",
    "nhan-tuong-bang-giam-co-dien-v1.0.pdf",
    "nhan-tuong-blaise-pascal-1888-v1.0.pdf",
    "nhan-tuong-carpenter-1881-v1.0.pdf",
    "nhan-tuong-charles-lamb-1869-v1.0.pdf",
    "nhan-tuong-chesterton-1909-v1.0.pdf",
    "nhan-tuong-chesterfield-1901-v1.0.pdf",
    "nhan-tuong-charles-bell-giai-phau-1844-v1.0.pdf",
    "nhan-tuong-cheiro-galton-thuc-chung-v1.0.pdf",
    "nhan-tuong-cicero-1892-v1.0.pdf",
    "nhan-tuong-dao-duc-kinh-v1.0.pdf",
    "nhan-tuong-darwin-bieu-cam-1872-v1.0.pdf",
    "nhan-tuong-david-hume-1889-v1.0.pdf",
    "nhan-tuong-duchenne-1862-v1.0.pdf",
    "nhan-tuong-emerson-1908-v1.0.pdf",
    "nhan-tuong-hieu-kinh-v1.0.pdf",
    "nhan-tuong-epictetus-1877-v1.0.pdf",
    "nhan-tuong-francis-warner-1885-v1.0.pdf",
    "nhan-tuong-franklin-tu-truyen-1859-v1.0.pdf",
    "nhan-tuong-gracian-1892-v1.0.pdf",
    "nhan-tuong-hazlitt-1910-v1.0.pdf",
    "nhan-tuong-helmholtz-1895-v1.0.pdf",
    "nhan-tuong-hippocrates-1849-v1.0.pdf",
    "nhan-tuong-hoai-nam-tu-tinh-than-v1.0.pdf",
    "nhan-tuong-john-locke-1889-v1.0.pdf",
    "nhan-tuong-james-sully-1902-v1.0.pdf",
    "nhan-tuong-jastrow-1900-v1.0.pdf",
    "nhan-tuong-john-ruskin-1909-v1.0.pdf",
    "nhan-tuong-john-dewey-1910-v1.0.pdf",
    "nhan-tuong-holmes-1889-v1.0.pdf",
    "nhan-tuong-xenophon-1899-v1.0.pdf",
    "nhan-tuong-kempis-1884-v1.0.pdf",
    "nhan-tuong-kropotkin-1902-v1.0.pdf",
    "nhan-tuong-boethius-1897-v1.0.pdf",
    "nhan-tuong-wagner-1901-v1.0.pdf",
    "nhan-tuong-palmer-1897-v1.0.pdf",
    "nhan-tuong-descartes-1903-v1.0.pdf",
    "nhan-tuong-bacon-novum-organum-1901-v1.0.pdf",
    "nhan-tuong-plato-1900-v1.0.pdf",
    "nhan-tuong-lucretius-1880-v1.0.pdf",
    "nhan-tuong-faraday-1908-v1.0.pdf",
    "nhan-tuong-tyndall-1871-v1.0.pdf",
    "nhan-tuong-berkeley-1878-v1.0.pdf",
    "nhan-tuong-huxley-1898-v1.0.pdf",
    "nhan-tuong-aristotle-poetics-1895-v1.0.pdf",
    "nhan-tuong-newman-1873-v1.0.pdf",
    "nhan-tuong-goethe-1883-v1.0.pdf",
    "nhan-tuong-bergson-1911-v1.0.pdf",
    "nhan-tuong-pater-1888-v1.0.pdf",
    "nhan-tuong-arnold-1875-v1.0.pdf",
    "nhan-tuong-mach-1897-v1.0.pdf",
    "nhan-tuong-coleridge-1907-v1.0.pdf",
    "nhan-tuong-kant-1890-v1.0.pdf",
    "nhan-tuong-santayana-1896-v1.0.pdf",
    "nhan-tuong-white-1890-v1.0.pdf",
    "nhan-tuong-reid-1823-v1.0.pdf",
    "nhan-tuong-royce-1908-v1.0.pdf",
    "nhan-tuong-schiller-1884-v1.0.pdf",
    "nhan-tuong-burke-1823-v1.0.pdf",
    "nhan-tuong-lessing-1887-v1.0.pdf",
    "nhan-tuong-spencer-1898-v1.0.pdf",
    "nhan-tuong-walton-1897-v1.0.pdf",
    "nhan-tuong-helps-1888-v1.0.pdf",
    "nhan-tuong-morley-1901-v1.0.pdf",
    "nhan-tuong-maeterlinck-1898-v1.0.pdf",
    "nhan-tuong-hoffding-1904-v1.0.pdf",
    "nhan-tuong-bosanquet-1897-v1.0.pdf",
    "nhan-tuong-clifford-1901-v1.0.pdf",
    "nhan-tuong-green-1883-v1.0.pdf",
    "nhan-tuong-sidgwick-1907-v1.0.pdf",
    "nhan-tuong-stout-1899-v1.0.pdf",
    "nhan-tuong-butler-1910-v1.0.pdf",
    "nhan-tuong-bagehot-1873-v1.0.pdf",
    "nhan-tuong-morgan-1903-v1.0.pdf",
    "nhan-tuong-cooley-1902-v1.0.pdf",
    "nhan-tuong-tarde-1903-v1.0.pdf",
    "nhan-tuong-baldwin-1906-v1.0.pdf",
    "nhan-tuong-mcdougall-1912-v1.0.pdf",
    "nhan-tuong-lotze-1885-v1.0.pdf",
    "nhan-tuong-lewes-1879-v1.0.pdf",
    "nhan-tuong-amiel-1885-v1.0.pdf",
    "nhan-tuong-william-james-talks-1899-v1.0.pdf",
    "nhan-tuong-carlyle-1906-v1.0.pdf",
    "nhan-tuong-herbart-1908-v1.0.pdf",
    "nhan-tuong-comenius-1907-v1.0.pdf",
    "nhan-tuong-pestalozzi-1894-v1.0.pdf",
    "nhan-tuong-poincare-1905-v1.0.pdf",
    "nhan-tuong-ellen-key-1909-v1.0.pdf",
    "nhan-tuong-john-muir-1909-v1.0.pdf",
    "nhan-tuong-rousseau-1892-v1.0.pdf",
    "nhan-tuong-montessori-1912-v1.0.pdf",
    "nhan-tuong-froebel-1887-v1.0.pdf",
    "nhan-tuong-washington-1904-v1.0.pdf",
    "nhan-tuong-dewey-1909-v1.0.pdf",
    "nhan-tuong-john-stuart-mill-1867-v1.0.pdf",
    "nhan-tuong-la-bruyere-1885-v1.0.pdf",
    "nhan-tuong-la-rochefoucauld-1896-v1.0.pdf",
    "nhan-tuong-lavater-pocket-1817-v1.0.pdf",
    "nhan-tuong-le-ky-nhac-ky-v1.0.pdf",
    "nhan-tuong-le-ky-bieu-ky-v1.0.pdf",
    "nhan-tuong-le-ky-dai-hoc-v1.0.pdf",
    "nhan-tuong-le-ky-hoc-ky-v1.0.pdf",
    "nhan-tuong-le-ky-khuc-le-v1.0.pdf",
    "nhan-tuong-le-ky-nho-hanh-v1.0.pdf",
    "nhan-tuong-le-ky-ngoc-tao-v1.0.pdf",
    "nhan-tuong-le-ky-trung-dung-v1.0.pdf",
    "nhan-tuong-le-ky-tri-y-v1.0.pdf",
    "nhan-tuong-le-ky-thieu-nghi-v1.0.pdf",
    "nhan-tuong-lubbock-pleasures-1896-v1.0.pdf",
    "nhan-tuong-luan-ngu-duong-hoa-v1.0.pdf",
    "nhan-tuong-luan-ngu-hien-van-v1.0.pdf",
    "nhan-tuong-luan-ngu-bat-dat-v1.0.pdf",
    "nhan-tuong-luan-ngu-cong-da-trang-v1.0.pdf",
    "nhan-tuong-luan-ngu-hoc-nhi-v1.0.pdf",
    "nhan-tuong-luan-ngu-huong-dang-v1.0.pdf",
    "nhan-tuong-luan-ngu-ly-nhan-v1.0.pdf",
    "nhan-tuong-luan-ngu-nghieu-viet-v1.0.pdf",
    "nhan-tuong-manh-tu-ly-lau-ha-v1.0.pdf",
    "nhan-tuong-manh-tu-cao-tu-ha-v1.0.pdf",
    "nhan-tuong-trang-tu-tieu-dao-du-v1.0.pdf",
    "nhan-tuong-manh-tu-cong-ton-suu-ha-v1.0.pdf",
    "nhan-tuong-trang-tu-te-vat-luan-v1.0.pdf",
    "nhan-tuong-manh-tu-dang-van-cong-thuong-v1.0.pdf",
    "nhan-tuong-le-ky-le-van-v1.0.pdf",
    "nhan-tuong-tuan-tu-giai-te-v1.0.pdf",
    "nhan-tuong-tuan-tu-chinh-danh-v1.0.pdf",
    "nhan-tuong-tuan-tu-thien-luan-v1.0.pdf",
    "nhan-tuong-trang-tu-dai-tong-su-v1.0.pdf",
    "nhan-tuong-trang-tu-ung-de-vuong-v1.0.pdf",
    "nhan-tuong-trang-tu-khac-y-v1.0.pdf",
    "nhan-tuong-trang-tu-thien-tinh-v1.0.pdf",
    "nhan-tuong-trang-tu-thien-dao-v1.0.pdf",
    "nhan-tuong-trang-tu-thien-dia-v1.0.pdf",
    "nhan-tuong-trang-tu-tri-bac-du-v1.0.pdf",
    "nhan-tuong-trang-tu-thien-van-v1.0.pdf",
    "nhan-tuong-trang-tu-son-moc-v1.0.pdf",
    "nhan-tuong-trang-tu-dien-tu-phuong-v1.0.pdf",
    "nhan-tuong-trang-tu-ngoai-vat-v1.0.pdf",
    "nhan-tuong-liet-tu-trong-ni-v1.0.pdf",
    "nhan-tuong-liet-tu-thang-van-v1.0.pdf",
    "nhan-tuong-liet-tu-thuyet-phu-v1.0.pdf",
    "nhan-tuong-liet-tu-hoang-de-v1.0.pdf",
    "nhan-tuong-liet-tu-thien-thuy-v1.0.pdf",
    "nhan-tuong-liet-tu-chu-muc-vuong-v1.0.pdf",
    "nhan-tuong-liet-tu-luc-menh-v1.0.pdf",
    "nhan-tuong-liet-tu-duong-chu-v1.0.pdf",
    "nhan-tuong-manh-tu-luong-hue-vuong-thuong-v1.0.pdf",
    "nhan-tuong-manh-tu-luong-hue-vuong-ha-v1.0.pdf",
    "nhan-tuong-manh-tu-dang-van-cong-ha-v1.0.pdf",
    "nhan-tuong-manh-tu-van-chuong-ha-v1.0.pdf",
    "nhan-tuong-manh-tu-van-chuong-thuong-v1.0.pdf",
    "nhan-tuong-trang-tu-tu-vo-quy-v1.0.pdf",
    "nhan-tuong-trang-tu-canh-tang-so-v1.0.pdf",
    "nhan-tuong-trang-tu-chi-lac-v1.0.pdf",
    "nhan-tuong-trang-tu-tac-duong-v1.0.pdf",
    "nhan-tuong-trang-tu-ngu-ngon-v1.0.pdf",
    "nhan-tuong-trang-tu-ngu-phu-v1.0.pdf",
    "nhan-tuong-trang-tu-liet-ngu-khau-v1.0.pdf",
    "nhan-tuong-trang-tu-thien-ha-v1.0.pdf",
    "nhan-tuong-trang-tu-tai-huu-v1.0.pdf",
    "nhan-tuong-trang-tu-nhuong-vuong-v1.0.pdf",
    "nhan-tuong-tuan-tu-bat-cau-v1.0.pdf",
    "nhan-tuong-tuan-tu-vinh-nhuc-v1.0.pdf",
    "nhan-tuong-tuan-tu-le-luan-v1.0.pdf",
    "nhan-tuong-tuan-tu-nhac-luan-v1.0.pdf",
    "nhan-tuong-tuan-tu-nho-hieu-v1.0.pdf",
    "nhan-tuong-tuan-tu-vuong-che-v1.0.pdf",
    "nhan-tuong-tuan-tu-dai-luoc-v1.0.pdf",
    "nhan-tuong-tuan-tu-zheng-lun-v1.0.pdf",
    "nhan-tuong-trang-tu-thuyet-kiem-v1.0.pdf",
    "nhan-tuong-tuan-tu-huu-toa-v1.0.pdf",
    "nhan-tuong-tuan-tu-phap-hanh-v1.0.pdf",
    "nhan-tuong-tuan-tu-tu-dao-v1.0.pdf",
    "nhan-tuong-tuan-tu-ai-cong-v1.0.pdf",
    "nhan-tuong-tuan-tu-nghieu-van-v1.0.pdf",
    "nhan-tuong-hoai-nam-tu-tu-vu-v1.0.pdf",
    "nhan-tuong-quan-tu-tam-thuat-thuong-v1.0.pdf",
    "nhan-tuong-quan-tu-tam-thuat-ha-v1.0.pdf",
    "nhan-tuong-hoai-nam-tu-nguyen-dao-v1.0.pdf",
    "nhan-tuong-le-ky-kinh-giai-v1.0.pdf",
    "nhan-tuong-hoai-nam-tu-thuyen-ngon-v1.0.pdf",
    "nhan-tuong-hoai-nam-tu-thai-toc-v1.0.pdf",
    "nhan-tuong-trang-tu-thu-thuy-v1.0.pdf",
    "nhan-tuong-luan-ngu-nhan-uyen-v1.0.pdf",
    "nhan-tuong-luan-ngu-quy-thi-v1.0.pdf",
    "nhan-tuong-luan-ngu-shuer-v1.0.pdf",
    "nhan-tuong-luan-ngu-thai-ba-v1.0.pdf",
    "nhan-tuong-luan-ngu-ve-linh-cong-v1.0.pdf",
    "nhan-tuong-luan-ngu-tu-han-v1.0.pdf",
    "nhan-tuong-luan-ngu-tu-lo-v1.0.pdf",
    "nhan-tuong-luan-ngu-tu-truong-v1.0.pdf",
    "nhan-tuong-luan-ngu-tien-tien-v1.0.pdf",
    "nhan-tuong-luan-ngu-ung-da-v1.0.pdf",
    "nhan-tuong-luan-ngu-vi-chinh-v1.0.pdf",
    "nhan-tuong-luan-ngu-vi-tu-v1.0.pdf",
    "nhan-tuong-linh-khu-ngu-sac-v1.0.pdf",
    "nhan-tuong-ma-y-thai-thanh-v1.0.pdf",
    "nhan-tuong-manh-tu-tan-tam-ha-v1.0.pdf",
    "nhan-tuong-manh-tu-ly-lau-thuong-v1.0.pdf",
    "nhan-tuong-mantegazza-1890-v1.0.pdf",
    "nhan-tuong-marcus-aurelius-1876-v1.0.pdf",
    "nhan-tuong-mengzi-cao-tu-v1.0.pdf",
    "nhan-tuong-mengzi-duong-khi-v1.0.pdf",
    "nhan-tuong-mengzi-tan-tam-v1.0.pdf",
    "nhan-tuong-montaigne-1877-v1.0.pdf",
    "nhan-tuong-mosso-1896-v1.0.pdf",
    "nhan-tuong-ngoc-quan-chieu-than-cuc-v1.0.pdf",
    "nhan-tuong-nguyet-ba-dong-trung-ky-v1.0.pdf",
    "nhan-tuong-osler-aequanimitas-1906-v1.0.pdf",
    "nhan-tuong-nhan-luan-dai-thong-phu-v1.0.pdf",
    "nhan-tuong-nhan-vat-chi-v1.0.pdf",
    "nhan-tuong-plutarch-1874-v1.0.pdf",
    "nhan-tuong-quan-tu-noi-nghiep-v1.0.pdf",
    "nhan-tuong-quintilian-1903-v1.0.pdf",
    "nhan-tuong-ribot-1897-v1.0.pdf",
    "nhan-tuong-samuel-johnson-1903-v1.0.pdf",
    "nhan-tuong-samuel-smiles-1872-v1.0.pdf",
    "nhan-tuong-scripture-1902-v1.0.pdf",
    "nhan-tuong-seneca-1889-v1.0.pdf",
    "nhan-tuong-sherrington-1906-v1.0.pdf",
    "nhan-tuong-spectator-1894-v1.0.pdf",
    "nhan-tuong-spinoza-ethics-1901-v1.0.pdf",
    "nhan-tuong-stevenson-1881-v1.0.pdf",
    "nhan-tuong-thiet-quan-dao-hua-phu-v1.0.pdf",
    "nhan-tuong-thoreau-walden-1882-v1.0.pdf",
    "nhan-tuong-titchener-1896-v1.0.pdf",
    "nhan-tuong-trang-tu-dat-sinh-v1.0.pdf",
    "nhan-tuong-trang-tu-duc-sung-phu-v1.0.pdf",
    "nhan-tuong-trang-tu-duong-sinh-chu-v1.0.pdf",
    "nhan-tuong-trang-tu-nhan-gian-the-v1.0.pdf",
    "nhan-tuong-tuan-tu-khuyen-hoc-v1.0.pdf",
    "nhan-tuong-tuan-tu-tu-than-v1.0.pdf",
    "nhan-tuong-van-vuong-quan-nhan-v1.0.pdf",
    "nhan-tuong-william-james-1890-v1.0.pdf",
    "nhan-tuong-william-james-1900-v1.0.pdf",
    "nhan-tuong-wundt-1902-v1.0.pdf",
    "phong-thuy-thoi-quan-thien-v1.0.pdf",
    "phong-thuy-thuc-chung-tong-hop-v1.0.pdf",
    "quy-coc-tu-toan-ban-v1.0.pdf",
    "so-tay-phep-an-tu-vi-v1.0.pdf",
    "tam-thuc-thuc-chung-tong-hop-v1.0.pdf",
    "thai-at-kim-kinh-thuc-kinh-v1.0.pdf",
    "thai-huyen-kinh-81-thu-v1.0.pdf",
    "than-so-thuc-chung-tong-hop-v1.0.pdf",
    "thanh-nang-tang-thu-v1.0.pdf",
    "thanh-nang-tu-ao-ngu-to-thu-v1.0.pdf",
    "thien-ngoc-kinh-tu-kho-v1.0.pdf",
    "thiet-ban-ky-mon-thuc-chung-tong-hop-v1.0.pdf",
    "thuong-han-luan-luc-kinh-v1.0.pdf",
    "tiem-hu-phat-vi-luan-v1.0.pdf",
    "tieu-thi-dich-lam-v1.0.pdf",
    "tinh-duyen-lien-mon-thuc-chung-tong-hop-v1.0.pdf",
    "toan-thu-q4-phu-thi-v1.0.pdf",
    "trach-nhat-xong-dat-tet-2027-v1.0.pdf",
    "tu-dien-luc-thu-hu-tu-song-ngu-v1.0.pdf",
    "tu-vi-dau-so-toan-thu-viet-v1.0.pdf",
    "tu-vi-thuc-chung-tong-hop-v2.0.pdf",
    "tu-vi-tinh-hoc-dai-thanh-quyen-1-3-v1.0.pdf",
    "tu-vi-tinh-hoc-dai-thanh-quyen-4-10-v1.0.pdf",
    "tu-vi-truong-qua-tinh-tong-v1.0.pdf",
)


def _normalize_docker_dest(dest: str) -> str:
    """Chuẩn hóa đích COPY trong Dockerfile (bỏ './' đầu và '/' thừa)."""
    cleaned = dest.strip()
    while cleaned.startswith("./"):
        cleaned = cleaned[2:]
    while "//" in cleaned:
        cleaned = cleaned.replace("//", "/")
    return cleaned.rstrip("/")


def _extract_embedded_pdf_copies(dockerfile: str) -> list[str]:
    """Đọc mọi tệp PDF từ lệnh COPY vào embedded_data/published (hỗ trợ đa dòng \\).

    Gia cố theo kiểm toán #901:
    - Bỏ qua dòng comment ``#`` ngay cả khi nằm giữa khối ``COPY \\``.
    - Không phân biệt hoa/thường với từ khoá ``COPY``.
    - Chuẩn hóa đường dẫn đích (bỏ ``./`` đầu và ``/`` thừa).
    - Hỗ trợ cả cú pháp JSON exec ``COPY [...]`` nếu chạm ``data/published/``.
    - Chặn ký tự đại diện (``*``, ``?``, ``[``) trên mọi nguồn ``data/published/``.
    """
    logical_lines: list[str] = []
    buf = ""
    for raw in dockerfile.splitlines():
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.endswith("\\"):
            buf += stripped[:-1] + " "
        else:
            buf += stripped
            logical_lines.append(buf.strip())
            buf = ""
    if buf.strip():
        logical_lines.append(buf.strip())

    found: list[str] = []
    for line in logical_lines:
        parts = line.split(None, 1)
        if len(parts) < 2 or parts[0].upper() != "COPY":
            continue
        rest = parts[1].strip()
        # Bỏ các cờ tùy chọn --chown=..., --from=..., --chmod=... trước cả dạng shell và JSON
        while rest.startswith("--"):
            flag_parts = rest.split(None, 1)
            rest = flag_parts[1].lstrip() if len(flag_parts) > 1 else ""
        tokens: list[str]
        if rest.startswith("["):
            parsed = json.loads(rest)
            assert isinstance(parsed, list) and len(parsed) >= 2, line
            tokens = [str(x) for x in parsed]
        else:
            tokens = rest.split()
        if len(tokens) < 2:
            continue
        sources = tokens[:-1]
        dest_norm = _normalize_docker_dest(tokens[-1])
        for src in sources:
            src_norm = _normalize_docker_dest(src)
            if src_norm == "data/published" or src_norm.startswith("data/published/"):
                assert "*" not in src and "?" not in src and "[" not in src, src
                if dest_norm == "embedded_data/published":
                    found.append(src_norm.removeprefix("data/published/"))
                elif dest_norm.startswith("embedded_data/published/"):
                    src_name = src_norm.removeprefix("data/published/")
                    assert Path(dest_norm).name == Path(src_name).name, line
                    found.append(src_name)
    return found


def _count_stage2_layers(dockerfile: str) -> int:
    stage = 0
    layers = 0
    for raw in dockerfile.splitlines():
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        kw = stripped.split(None, 1)[0].upper()
        if kw == "FROM":
            stage += 1
        elif stage >= 2 and kw in {"COPY", "RUN", "ADD"}:
            layers += 1
    return layers


def test_extract_embedded_pdf_copies_edge_cases() -> None:
    sample = "\n".join(
        [
            "FROM node:20-alpine AS builder",
            "RUN echo build",
            "FROM python:3.14-slim AS runtime",
            "copy \\",
            "  # comment xen giữa dòng",
            "  data/published/a.pdf \\",
            "  ./data/published/b.pdf \\",
            "  embedded_data/published//",
            'COPY --chown=app:app\t["data/published/c.pdf", "./embedded_data/published"]',
            "COPY data/published/e.pdf ./embedded_data/published/e.pdf",
            "COPY data/published-backup/*.pdf ./embedded_data/other/",
            "COPY data/published/d.pdf ./embedded_data/other/",
        ]
    )
    assert _extract_embedded_pdf_copies(sample) == ["a.pdf", "b.pdf", "c.pdf", "e.pdf"]
    assert _count_stage2_layers(sample) == 5
    with pytest.raises(AssertionError):
        _extract_embedded_pdf_copies("COPY data/published/*.pdf ./embedded_data/published/")
    with pytest.raises(AssertionError):
        _extract_embedded_pdf_copies("COPY data/published/*.pdf ./embedded_data/other/")


def test_all_explicit_pd_pdfs_listed_in_dockerignore_and_dockerfile() -> None:
    dockerignore = (_ROOT / ".dockerignore").read_text(encoding="utf-8")
    dockerfile = (_ROOT / "Dockerfile").read_text(encoding="utf-8")
    deploy_yml = (_ROOT / ".github/workflows/deploy.yml").read_text(encoding="utf-8")
    assert len(_EXPECTED_PDFS) == 299
    # Cấm glob cho data/published/*.pdf để tránh lọt sách ngoài PD vào Docker
    assert "nhan-tuong-*.pdf" not in dockerfile
    assert "nhan-tuong-*.pdf" not in dockerignore
    copied = _extract_embedded_pdf_copies(dockerfile)
    assert len(copied) == len(set(copied)) == len(_EXPECTED_PDFS), len(copied)
    assert set(copied) == set(_EXPECTED_PDFS)
    # Khóa dư địa layer Stage 2 xa trần 127 layer của Docker overlay2
    assert _count_stage2_layers(dockerfile) <= 50
    pd_map: dict[str, tuple[bool, str | None]] = {}
    for mp in (_ROOT / "data/restored_books").glob("*/manifest.json"):
        m = json.loads(mp.read_text(encoding="utf-8"))
        pub_pdf = m.get("published_pdf")
        if isinstance(pub_pdf, str):
            pd_map[Path(pub_pdf).name] = (m.get("public_domain") is True, m.get("source_license_spdx"))
    for name in _EXPECTED_PDFS:
        pdf_path = _ROOT / "data/published" / name
        assert pdf_path.is_file(), name
        assert pdf_path.read_bytes()[:5] == b"%PDF-", name
        assert pd_map.get(name) == (True, "PUBLIC-DOMAIN"), (name, pd_map.get(name))
        assert f"!data/published/{name}" in dockerignore, name
    assert "COPY data/published/nhan-tuong-linh-khu-ngu-sac-v1.0.pdf ./embedded_data/published/" in dockerfile
    assert "- 'data/published/**'" not in deploy_yml


def test_render_published_pdf_prefers_embedded_and_blocks_traversal_and_non_pd(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from engine.yi_library import restored_books

    lib = tmp_path / "restored_books"
    pub = tmp_path / "data" / "published"
    emb = tmp_path / "embedded_data" / "published"
    pub.mkdir(parents=True)
    emb.mkdir(parents=True)
    (lib / "pd-book").mkdir(parents=True)
    (lib / "pd-book" / "content.md").write_text("# Sách PD", encoding="utf-8")
    (lib / "pd-book" / "manifest.json").write_text(
        json.dumps(
            {
                "public_domain": True,
                "source_license_spdx": "PUBLIC-DOMAIN",
                "published_pdf": "data/published/pd-book.pdf",
            }
        ),
        encoding="utf-8",
    )
    (emb / "pd-book.pdf").write_bytes(b"%PDF-1.7-EMB")
    (pub / "pd-book.pdf").write_bytes(b"%PDF-1.7-DATA")

    monkeypatch.setattr(restored_books, "_PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(restored_books, "_resolve_library_root", lambda: lib)
    data, fname = restored_books.render_restored_book_pdf("pd-book")
    assert data == b"%PDF-1.7-EMB"
    assert fname == "yi-chronos-pd-book.pdf"

    # Non-PD book must still raise PermissionError
    (lib / "locked-book").mkdir(parents=True)
    (lib / "locked-book" / "content.md").write_text("# Locked", encoding="utf-8")
    (lib / "locked-book" / "manifest.json").write_text(
        json.dumps({"public_domain": False, "published_pdf": "data/published/pd-book.pdf"}),
        encoding="utf-8",
    )
    with pytest.raises(PermissionError):
        restored_books.render_restored_book_pdf("locked-book")

    # Path traversal in published_pdf must be ignored and fall back to safe render
    (lib / "trav-book").mkdir(parents=True)
    (lib / "trav-book" / "content.md").write_text("# Safe", encoding="utf-8")
    (lib / "trav-book" / "manifest.json").write_text(
        json.dumps(
            {
                "public_domain": True,
                "source_license_spdx": "PUBLIC-DOMAIN",
                "published_pdf": "data/published/../secret.pdf",
            }
        ),
        encoding="utf-8",
    )
    (tmp_path / "data" / "secret.pdf").write_bytes(b"%PDF-1.7-SECRET")
    out, _ = restored_books.render_restored_book_pdf("trav-book")
    assert out.startswith(b"%PDF-") and out != b"%PDF-1.7-SECRET"
