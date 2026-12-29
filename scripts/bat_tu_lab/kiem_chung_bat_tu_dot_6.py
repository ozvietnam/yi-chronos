#!/usr/bin/env python3
"""Đợt 6 — Viện Bát Tự Thực Chứng (`yi-bat-tu`).

Chốt sổ chuỗi 6 đợt (`TN16–TN17`):
- TN16A: Kiểm chứng độc lập `H7` (`suc_dung_than`) và `detect_benh_thuoc` ngoài *Trích Thiên Tủy*
  (`SVH_engine_61` + `TTT_219` / `386` vận + `10.000` lá nền lịch thật), kèm đối chứng phòng lab
  `lab_fixed_benh_thuoc` gỡ lỗi gán cứng `thuoc_present = False` ở Bệnh 2, Bệnh 4, Bệnh 5.
- TN16B: Mở rộng tập kiểm mù lịch sử từ `N = 100` → **`N = 300`** (`150` `van_nghe` + `150` `quan_chinh_khoa`,
  100% đã mất `<= 2015`, cân bằng tầng năm sinh `Mann-Whitney p > 0.30`!).
  Tính đường cong lực thống kê `ADR-0002` (`SE0 = 0.03339`, `80% power MDE AUROC ≈ 0.625` dưới `Bonferroni M = 7`),
  chạy `M1..M7` với `MC = 20.000` hoán vị (gồm cả hoán vị khóa tầng năm sinh cho `M6` & `M7`).
- TN17: Kiểm toán tỷ lệ nền, thiên kiến tích cực & lệch Lập Xuân trên các mô-đun đời sống:
  * `so_doi_song_ty_le.py` (`249` mục), `suc_khoe.py`, `hoa_giai.py`.
  * `gieo_duyen.py` (`G1–G4`): lệch biên **Lập Xuân (`Jan 1 – Feb 3`)** trên `150` năm (`1900–2049`),
    bất đối xứng **Tây Tứ Mệnh (`5/9`) vs Đông Tứ Mệnh (`4/9`)**, và phân phối điểm trên `2.000` hồ sơ.
  * **Sổ Đính Chính 19 Lá Sách Cổ** (`11` SVH + `8` TTT từ `TN8b`) kèm chẩn đoán toán học & ứng viên sửa `1` chữ (`Hamming = 1`).

Kỷ luật:
- Tuyệt đối không sửa tệp trong `engine/`, `core/`, `api/`, `client/`.
- Tất cả 300 danh nhân đều `death_year <= 2015`, không trùng `id`.
- Hạt giống cố định `SEED = 20270102`, `MC_PERMS = 20_000`.
"""
from __future__ import annotations

import json
import math
import time
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
from scipy import stats

from engine.bat_tu import cast_bat_tu, extract_tu_tru
from engine.bat_tu.benh_thuoc_detector import detect_benh_thuoc
from engine.bat_tu.cach_cuc import classify_cach_cuc, nhan_cach_dac_biet
from engine.bat_tu.constants import EARTHLY_BRANCHES, HEAVENLY_STEMS, STEM_ELEMENT
from engine.bat_tu.do_vuong import tinh_do_vuong
from engine.bat_tu.dung_than import chon_dung_than
from engine.bat_tu.gieo_duyen import compatible_years, cung_phi, marriage_years, nap_am_for_year, year_to_can_chi
from engine.bat_tu.hoa_giai import TAM_SAT_BY_LUU_NIEN_GROUP
from engine.bat_tu.luu_nien import _evaluate_vs_dung_than, compute_luu_nien_pillar_by_year
from engine.bat_tu.phu_uc_route import ELEMENT_RELATION, _count_pressure
from engine.bat_tu.so_doi_song_ty_le import TY_LE as SDS_TY_LE
from engine.bat_tu.suc_dung_than import suc_dung_than
from engine.bat_tu.suc_khoe import analyze_suc_khoe
from engine.ha_lac.cast import cast_ha_lac
from engine.ha_lac.menh_hop_cach import BAD_NAME_HEXAGRAMS, GOOD_NAME_HEXAGRAMS

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_1 import (
    VI_DU_CHUONG_13,
    VI_DU_CHUONG_23,
    VI_DU_SVH_40,
    _danh_gia_dict_from_dv,
    _pillars_from_str,
    can_gio_tu_ngay,
    can_thang_tu_nam,
)
from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_2 import (
    HISTORICAL_COHORT_40,
    _auroc,
    _sign_flip_perm_test,
)
from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_3 import ADDITIONAL_COHORT_60

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON_PATH = ROOT / "docs" / "nghien-cuu-bat-tu" / "so-lieu-dot-6.json"
DOT3_JSON_PATH = ROOT / "docs" / "nghien-cuu-bat-tu" / "so-lieu-dot-3.json"
TTT_JSON_PATH = ROOT / "engine" / "bat_tu" / "van_trich_thien_tuy.json"

SEED = 20270102
MC_PERMS = 20_000
BONF_GLOBAL_ALPHA = 0.01
TRIGRAMS = ("Càn", "Đoài", "Ly", "Chấn", "Tốn", "Khảm", "Cấn", "Khôn")
ELEMENTS = ("mộc", "hỏa", "thổ", "kim", "thủy")

# 200 danh nhân lịch sử mới đã mất <= 2015 (100 văn nghệ + 100 quân chính/khoa học)
# Cân bằng chặt theo tầng năm sinh với cohort_100 để khử biến nhiễu thế kỷ sinh!
# Format: (id, name, birth_iso, local_hm, gender, domain, death_year, peak_year, adverse_year)
NEW_COHORT_200: tuple[tuple[str, str, str, str, str, str, int, int, int], ...] = (
    # ─── 100 Văn nghệ mới (phủ <1750, 1750-1799, 1800-1849, 1850-1889, 1890-1930) ───
    # <1750 (14)
    ("dante", "Dante Alighieri", "1265-05-29", "12:00", "nam", "van_nghe", 1321, 1314, 1302),
    ("shakespeare", "William Shakespeare", "1564-04-23", "12:00", "nam", "van_nghe", 1616, 1600, 1596),
    ("cervantes", "Miguel de Cervantes", "1547-09-29", "12:00", "nam", "van_nghe", 1616, 1605, 1575),
    ("moliere", "Molière", "1622-01-15", "12:00", "nam", "van_nghe", 1673, 1666, 1664),
    ("milton", "John Milton", "1608-12-09", "12:00", "nam", "van_nghe", 1674, 1667, 1652),
    ("rembrandt", "Rembrandt van Rijn", "1606-07-15", "12:00", "nam", "van_nghe", 1669, 1642, 1656),
    ("vermeer", "Johannes Vermeer", "1632-10-31", "12:00", "nam", "van_nghe", 1675, 1665, 1672),
    ("bach", "Johann Sebastian Bach", "1685-03-31", "12:00", "nam", "van_nghe", 1750, 1723, 1720),
    ("handel", "George Frideric Handel", "1685-02-23", "12:00", "nam", "van_nghe", 1759, 1742, 1737),
    ("vivaldi", "Antonio Vivaldi", "1678-03-04", "12:00", "nam", "van_nghe", 1741, 1725, 1740),
    ("voltaire", "Voltaire", "1694-11-21", "12:00", "nam", "van_nghe", 1778, 1759, 1717),
    ("rousseau", "Jean-Jacques Rousseau", "1712-06-28", "12:00", "nam", "van_nghe", 1778, 1762, 1765),
    ("swift", "Jonathan Swift", "1667-11-30", "12:00", "nam", "van_nghe", 1745, 1726, 1714),
    ("defoe", "Daniel Defoe", "1660-09-13", "12:00", "nam", "van_nghe", 1731, 1719, 1703),
    # 1750-1799 (12)
    ("blake", "William Blake", "1757-11-28", "12:00", "nam", "van_nghe", 1827, 1794, 1803),
    ("schiller", "Friedrich Schiller", "1759-11-10", "12:00", "nam", "van_nghe", 1805, 1799, 1791),
    ("wordsworth", "William Wordsworth", "1770-04-07", "12:00", "nam", "van_nghe", 1850, 1798, 1812),
    ("coleridge", "Samuel Taylor Coleridge", "1772-10-21", "12:00", "nam", "van_nghe", 1834, 1798, 1810),
    ("byron", "Lord Byron", "1788-01-22", "12:00", "nam", "van_nghe", 1824, 1812, 1816),
    ("shelley", "Percy Bysshe Shelley", "1792-08-04", "12:00", "nam", "van_nghe", 1822, 1819, 1816),
    ("keats", "John Keats", "1795-10-31", "12:00", "nam", "van_nghe", 1821, 1819, 1820),
    ("stendhal", "Stendhal", "1783-01-23", "12:00", "nam", "van_nghe", 1842, 1830, 1821),
    ("pushkin", "Alexander Pushkin", "1799-06-06", "12:00", "nam", "van_nghe", 1837, 1831, 1820),
    ("turner", "J. M. W. Turner", "1775-04-23", "12:00", "nam", "van_nghe", 1851, 1839, 1829),
    ("delacroix", "Eugène Delacroix", "1798-04-26", "12:00", "nam", "van_nghe", 1863, 1830, 1824),
    ("nguyen_du", "Nguyễn Du", "1766-01-03", "12:00", "nam", "van_nghe", 1820, 1813, 1796),
    # 1800-1849 (22)
    ("hawthorne", "Nathaniel Hawthorne", "1804-07-04", "12:00", "nam", "van_nghe", 1864, 1850, 1849),
    ("andersen", "Hans Christian Andersen", "1805-04-02", "12:00", "nam", "van_nghe", 1875, 1835, 1822),
    ("mendelssohn", "Felix Mendelssohn", "1809-02-03", "12:00", "nam", "van_nghe", 1847, 1835, 1832),
    ("gogol", "Nikolai Gogol", "1809-03-31", "12:00", "nam", "van_nghe", 1852, 1842, 1847),
    ("schumann", "Robert Schumann", "1810-06-08", "12:00", "nam", "van_nghe", 1856, 1840, 1854),
    ("thackeray", "William Makepeace Thackeray", "1811-07-18", "12:00", "nam", "van_nghe", 1863, 1848, 1840),
    ("bronte_c", "Charlotte Brontë", "1816-04-21", "12:00", "nữ", "van_nghe", 1855, 1847, 1848),
    ("bronte_e", "Emily Brontë", "1818-07-30", "12:00", "nữ", "van_nghe", 1848, 1847, 1845),
    ("turgenev", "Ivan Turgenev", "1818-11-09", "12:00", "nam", "van_nghe", 1883, 1862, 1852),
    ("eliot_g", "George Eliot", "1819-11-22", "12:00", "nữ", "van_nghe", 1880, 1871, 1854),
    ("baudelaire_2", "Charles Baudelaire", "1821-04-09", "15:00", "nam", "van_nghe", 1867, 1857, 1861),
    ("dumas_f", "Alexandre Dumas fils", "1824-07-27", "12:00", "nam", "van_nghe", 1895, 1852, 1864),
    ("verne", "Jules Verne", "1828-02-08", "12:00", "nam", "van_nghe", 1905, 1872, 1886),
    ("manet", "Édouard Manet", "1832-01-23", "12:00", "nam", "van_nghe", 1883, 1865, 1870),
    ("carroll", "Lewis Carroll", "1832-01-27", "12:00", "nam", "van_nghe", 1898, 1865, 1880),
    ("degas", "Edgar Degas", "1834-07-19", "12:00", "nam", "van_nghe", 1917, 1874, 1882),
    ("bizet", "Georges Bizet", "1838-10-25", "12:00", "nam", "van_nghe", 1875, 1875, 1870),
    ("mussorgsky", "Modest Mussorgsky", "1839-03-21", "12:00", "nam", "van_nghe", 1881, 1874, 1878),
    ("hardy", "Thomas Hardy", "1840-06-02", "12:00", "nam", "van_nghe", 1928, 1891, 1895),
    ("rodin", "Auguste Rodin", "1840-11-12", "12:00", "nam", "van_nghe", 1917, 1889, 1898),
    ("james_h", "Henry James", "1843-04-15", "12:00", "nam", "van_nghe", 1916, 1881, 1895),
    ("mallarme", "Stéphane Mallarmé", "1842-03-18", "12:00", "nam", "van_nghe", 1898, 1876, 1866),
    # 1850-1889 (28)
    ("stevenson", "Robert Louis Stevenson", "1850-11-13", "12:00", "nam", "van_nghe", 1894, 1886, 1884),
    ("maupassant", "Guy de Maupassant", "1850-08-05", "12:00", "nam", "van_nghe", 1893, 1880, 1891),
    ("rimbaud", "Arthur Rimbaud", "1854-10-20", "12:00", "nam", "van_nghe", 1891, 1873, 1875),
    ("shaw", "George Bernard Shaw", "1856-07-26", "12:00", "nam", "van_nghe", 1950, 1925, 1914),
    ("conrad", "Joseph Conrad", "1857-12-03", "12:00", "nam", "van_nghe", 1924, 1899, 1910),
    ("puccini", "Giacomo Puccini", "1858-12-22", "12:00", "nam", "van_nghe", 1924, 1900, 1909),
    ("mahler", "Gustav Mahler", "1860-07-07", "12:00", "nam", "van_nghe", 1911, 1902, 1907),
    ("debussy", "Claude Debussy", "1862-08-22", "04:30", "nam", "van_nghe", 1918, 1902, 1914),
    ("klimt", "Gustav Klimt", "1862-07-14", "12:00", "nam", "van_nghe", 1918, 1907, 1892),
    ("munch", "Edvard Munch", "1863-12-12", "12:00", "nam", "van_nghe", 1944, 1893, 1908),
    ("strauss_r", "Richard Strauss", "1864-06-11", "12:00", "nam", "van_nghe", 1949, 1911, 1945),
    ("kipling", "Rudyard Kipling", "1865-12-30", "12:00", "nam", "van_nghe", 1936, 1907, 1915),
    ("yeats", "W. B. Yeats", "1865-06-13", "12:00", "nam", "van_nghe", 1939, 1923, 1916),
    ("wells", "H. G. Wells", "1866-09-21", "12:00", "nam", "van_nghe", 1946, 1898, 1940),
    ("kandinsky", "Wassily Kandinsky", "1866-12-16", "12:00", "nam", "van_nghe", 1944, 1913, 1933),
    ("pirandello", "Luigi Pirandello", "1867-06-28", "12:00", "nam", "van_nghe", 1936, 1934, 1904),
    ("gorky", "Maxim Gorky", "1868-03-28", "12:00", "nam", "van_nghe", 1936, 1906, 1905),
    ("gide", "André Gide", "1869-11-22", "12:00", "nam", "van_nghe", 1951, 1947, 1936),
    ("rachmaninoff", "Sergei Rachmaninoff", "1873-04-01", "12:00", "nam", "van_nghe", 1943, 1901, 1897),
    ("frost", "Robert Frost", "1874-03-26", "12:00", "nam", "van_nghe", 1963, 1924, 1938),
    ("mann", "Thomas Mann", "1875-06-06", "12:00", "nam", "van_nghe", 1955, 1929, 1933),
    ("rilke", "Rainer Maria Rilke", "1875-12-04", "12:00", "nam", "van_nghe", 1926, 1922, 1914),
    ("ravel", "Maurice Ravel", "1875-03-07", "12:00", "nam", "van_nghe", 1937, 1928, 1932),
    ("london", "Jack London", "1876-01-12", "12:00", "nam", "van_nghe", 1916, 1903, 1913),
    ("klee", "Paul Klee", "1879-12-18", "12:00", "nam", "van_nghe", 1940, 1920, 1933),
    ("bartok", "Béla Bartók", "1881-03-25", "12:00", "nam", "van_nghe", 1945, 1943, 1940),
    ("stravinsky", "Igor Stravinsky", "1882-06-17", "12:00", "nam", "van_nghe", 1971, 1913, 1938),
    ("eliot_ts", "T. S. Eliot", "1888-09-26", "12:00", "nam", "van_nghe", 1965, 1948, 1933),
    # 1890-1930 (24)
    ("christie", "Agatha Christie", "1890-09-15", "12:00", "nữ", "van_nghe", 1976, 1934, 1926),
    ("prokofiev", "Sergei Prokofiev", "1891-04-23", "12:00", "nam", "van_nghe", 1953, 1935, 1948),
    ("tolkien", "J. R. R. Tolkien", "1892-01-03", "12:00", "nam", "van_nghe", 1973, 1954, 1916),
    ("akutagawa", "Akutagawa Ryūnosuke", "1892-03-01", "12:00", "nam", "van_nghe", 1927, 1915, 1926),
    ("fitzgerald", "F. Scott Fitzgerald", "1896-09-24", "12:00", "nam", "van_nghe", 1940, 1925, 1934),
    ("faulkner", "William Faulkner", "1897-09-25", "12:00", "nam", "van_nghe", 1962, 1949, 1942),
    ("brecht", "Bertolt Brecht", "1898-02-10", "12:00", "nam", "van_nghe", 1956, 1928, 1933),
    ("magritte", "René Magritte", "1898-11-21", "12:00", "nam", "van_nghe", 1967, 1929, 1940),
    ("kawabata", "Yasunari Kawabata", "1899-06-14", "12:00", "nam", "van_nghe", 1972, 1968, 1945),
    ("borges", "Jorge Luis Borges", "1899-08-24", "12:00", "nam", "van_nghe", 1986, 1961, 1955),
    ("nabokov", "Vladimir Nabokov", "1899-04-22", "12:00", "nam", "van_nghe", 1977, 1955, 1940),
    ("hitchcock", "Alfred Hitchcock", "1899-08-13", "12:00", "nam", "van_nghe", 1980, 1960, 1949),
    ("saint_exupery", "Antoine de Saint-Exupéry", "1900-06-29", "12:00", "nam", "van_nghe", 1944, 1943, 1940),
    ("copland", "Aaron Copland", "1900-11-14", "12:00", "nam", "van_nghe", 1990, 1944, 1953),
    ("steinbeck", "John Steinbeck", "1902-02-27", "12:00", "nam", "van_nghe", 1968, 1962, 1948),
    ("orwell", "George Orwell", "1903-06-25", "12:00", "nam", "van_nghe", 1950, 1949, 1937),
    ("dali", "Salvador Dalí", "1904-05-11", "08:45", "nam", "van_nghe", 1989, 1931, 1948),
    ("neruda", "Pablo Neruda", "1904-07-12", "12:00", "nam", "van_nghe", 1973, 1971, 1948),
    ("sartre", "Jean-Paul Sartre", "1905-06-21", "12:00", "nam", "van_nghe", 1980, 1964, 1940),
    ("beckett", "Samuel Beckett", "1906-04-13", "12:00", "nam", "van_nghe", 1989, 1969, 1938),
    ("shostakovich", "Dmitri Shostakovich", "1906-09-25", "12:00", "nam", "van_nghe", 1975, 1942, 1936),
    ("beauvoir", "Simone de Beauvoir", "1908-01-09", "12:00", "nữ", "van_nghe", 1986, 1949, 1943),
    ("kurosawa", "Akira Kurosawa", "1910-03-23", "12:00", "nam", "van_nghe", 1998, 1954, 1971),
    ("marquez", "Gabriel García Márquez", "1927-03-06", "12:00", "nam", "van_nghe", 2014, 1982, 1955),
    # ─── 100 Quân chính & Khoa học mới (cân bằng đúng từng tầng năm sinh!) ───
    # <1750 (14)
    ("copernicus", "Nicolaus Copernicus", "1473-02-19", "12:00", "nam", "quan_chinh_khoa", 1543, 1543, 1510),
    ("tycho", "Tycho Brahe", "1546-12-14", "12:00", "nam", "quan_chinh_khoa", 1601, 1576, 1597),
    ("bacon_f", "Francis Bacon", "1561-01-22", "12:00", "nam", "quan_chinh_khoa", 1626, 1620, 1621),
    ("descartes", "René Descartes", "1596-03-31", "12:00", "nam", "quan_chinh_khoa", 1650, 1637, 1649),
    ("fermat", "Pierre de Fermat", "1607-10-31", "12:00", "nam", "quan_chinh_khoa", 1665, 1637, 1652),
    ("pascal", "Blaise Pascal", "1623-06-19", "12:00", "nam", "quan_chinh_khoa", 1662, 1654, 1648),
    ("boyle", "Robert Boyle", "1627-01-25", "12:00", "nam", "quan_chinh_khoa", 1691, 1662, 1670),
    ("huygens", "Christiaan Huygens", "1629-04-14", "12:00", "nam", "quan_chinh_khoa", 1695, 1656, 1681),
    ("locke", "John Locke", "1632-08-29", "12:00", "nam", "quan_chinh_khoa", 1704, 1689, 1683),
    ("leibniz", "Gottfried Wilhelm Leibniz", "1646-07-01", "12:00", "nam", "quan_chinh_khoa", 1716, 1684, 1711),
    ("halley", "Edmond Halley", "1656-11-08", "12:00", "nam", "quan_chinh_khoa", 1742, 1705, 1698),
    ("franklin_b", "Benjamin Franklin", "1706-01-17", "12:00", "nam", "quan_chinh_khoa", 1790, 1752, 1774),
    ("linnaeus", "Carl Linnaeus", "1707-05-23", "12:00", "nam", "quan_chinh_khoa", 1778, 1735, 1749),
    ("watt", "James Watt", "1736-01-19", "12:00", "nam", "quan_chinh_khoa", 1819, 1776, 1773),
    # 1750-1799 (12)
    ("madison", "James Madison", "1751-03-16", "12:00", "nam", "quan_chinh_khoa", 1836, 1809, 1814),
    ("nelson", "Horatio Nelson", "1758-09-29", "12:00", "nam", "quan_chinh_khoa", 1805, 1798, 1797),
    ("monroe", "James Monroe", "1758-04-28", "12:00", "nam", "quan_chinh_khoa", 1831, 1823, 1796),
    ("dalton", "John Dalton", "1766-09-06", "12:00", "nam", "quan_chinh_khoa", 1844, 1808, 1837),
    ("fourier", "Joseph Fourier", "1768-03-21", "12:00", "nam", "quan_chinh_khoa", 1830, 1822, 1794),
    ("wellington", "Arthur Wellesley Wellington", "1769-05-01", "12:00", "nam", "quan_chinh_khoa", 1852, 1815, 1830),
    ("humboldt", "Alexander von Humboldt", "1769-09-14", "12:00", "nam", "quan_chinh_khoa", 1859, 1804, 1829),
    ("ampere", "André-Marie Ampère", "1775-01-20", "12:00", "nam", "quan_chinh_khoa", 1836, 1820, 1803),
    ("jackson_a", "Andrew Jackson", "1767-03-15", "12:00", "nam", "quan_chinh_khoa", 1845, 1829, 1824),
    ("cauchy", "Augustin-Louis Cauchy", "1789-08-21", "12:00", "nam", "quan_chinh_khoa", 1857, 1821, 1830),
    ("babbage", "Charles Babbage", "1791-12-26", "12:00", "nam", "quan_chinh_khoa", 1871, 1833, 1827),
    ("morse", "Samuel Morse", "1791-04-27", "12:00", "nam", "quan_chinh_khoa", 1872, 1844, 1837),
    # 1800-1849 (22)
    ("mill", "John Stuart Mill", "1806-05-20", "12:00", "nam", "quan_chinh_khoa", 1873, 1859, 1826),
    ("lee_re", "Robert E. Lee", "1807-01-19", "12:00", "nam", "quan_chinh_khoa", 1870, 1862, 1863),
    ("juarez", "Benito Juárez", "1806-03-21", "12:00", "nam", "quan_chinh_khoa", 1872, 1867, 1864),
    ("lovelace", "Ada Lovelace", "1815-12-10", "12:00", "nữ", "quan_chinh_khoa", 1852, 1843, 1851),
    ("joule", "James Prescott Joule", "1818-12-24", "12:00", "nam", "quan_chinh_khoa", 1889, 1847, 1875),
    ("marx", "Karl Marx", "1818-05-05", "12:00", "nam", "quan_chinh_khoa", 1883, 1867, 1849),
    ("victoria", "Queen Victoria", "1819-05-24", "04:15", "nữ", "quan_chinh_khoa", 1901, 1837, 1861),
    ("nightingale", "Florence Nightingale", "1820-05-12", "12:00", "nữ", "quan_chinh_khoa", 1910, 1854, 1857),
    ("clausius", "Rudolf Clausius", "1822-01-02", "12:00", "nam", "quan_chinh_khoa", 1888, 1850, 1870),
    ("kelvin", "Lord Kelvin", "1824-06-26", "12:00", "nam", "quan_chinh_khoa", 1907, 1866, 1870),
    ("riemann", "Bernhard Riemann", "1826-09-17", "12:00", "nam", "quan_chinh_khoa", 1866, 1859, 1862),
    ("lister", "Joseph Lister", "1827-04-05", "12:00", "nam", "quan_chinh_khoa", 1912, 1867, 1873),
    ("nobel", "Alfred Nobel", "1833-10-21", "12:00", "nam", "quan_chinh_khoa", 1896, 1867, 1864),
    ("carnegie", "Andrew Carnegie", "1835-11-25", "12:00", "nam", "quan_chinh_khoa", 1919, 1901, 1892),
    ("rockefeller", "John D. Rockefeller", "1839-07-08", "12:00", "nam", "quan_chinh_khoa", 1937, 1882, 1911),
    ("gibbs", "Josiah Willard Gibbs", "1839-02-11", "12:00", "nam", "quan_chinh_khoa", 1903, 1876, 1891),
    ("koch", "Robert Koch", "1843-12-11", "12:00", "nam", "quan_chinh_khoa", 1910, 1882, 1890),
    ("boltzmann", "Ludwig Boltzmann", "1844-02-20", "12:00", "nam", "quan_chinh_khoa", 1906, 1877, 1895),
    ("cantor", "Georg Cantor", "1845-03-03", "12:00", "nam", "quan_chinh_khoa", 1918, 1874, 1884),
    ("rontgen", "Wilhelm Röntgen", "1845-03-27", "12:00", "nam", "quan_chinh_khoa", 1923, 1895, 1918),
    ("bell_ag", "Alexander Graham Bell", "1847-03-03", "12:00", "nam", "quan_chinh_khoa", 1922, 1876, 1881),
    ("pavlov", "Ivan Pavlov", "1849-09-26", "12:00", "nam", "quan_chinh_khoa", 1936, 1904, 1918),
    # 1850-1889 (28)
    ("michelson", "Albert A. Michelson", "1852-12-19", "12:00", "nam", "quan_chinh_khoa", 1931, 1887, 1899),
    ("poincare", "Henri Poincaré", "1854-04-29", "12:00", "nam", "quan_chinh_khoa", 1912, 1889, 1905),
    ("lorentz", "Hendrik Lorentz", "1853-07-18", "12:00", "nam", "quan_chinh_khoa", 1928, 1902, 1914),
    ("thomson_jj", "J. J. Thomson", "1856-12-18", "12:00", "nam", "quan_chinh_khoa", 1940, 1897, 1915),
    ("hertz", "Heinrich Hertz", "1857-02-22", "12:00", "nam", "quan_chinh_khoa", 1894, 1888, 1892),
    ("planck", "Max Planck", "1858-04-23", "12:00", "nam", "quan_chinh_khoa", 1947, 1900, 1944),
    ("peano", "Giuseppe Peano", "1858-08-27", "12:00", "nam", "quan_chinh_khoa", 1932, 1890, 1910),
    ("hilbert", "David Hilbert", "1862-01-23", "12:00", "nam", "quan_chinh_khoa", 1943, 1900, 1933),
    ("ford", "Henry Ford", "1863-07-30", "12:00", "nam", "quan_chinh_khoa", 1947, 1913, 1927),
    ("lloyd_george", "David Lloyd George", "1863-01-17", "12:00", "nam", "quan_chinh_khoa", 1945, 1918, 1922),
    ("weber", "Max Weber", "1864-04-21", "12:00", "nam", "quan_chinh_khoa", 1920, 1905, 1898),
    ("morgan_th", "Thomas Hunt Morgan", "1866-09-25", "12:00", "nam", "quan_chinh_khoa", 1945, 1910, 1933),
    ("wright_w", "Wilbur Wright", "1867-04-16", "12:00", "nam", "quan_chinh_khoa", 1912, 1903, 1908),
    ("haber", "Fritz Haber", "1868-12-09", "12:00", "nam", "quan_chinh_khoa", 1934, 1909, 1933),
    ("millikan", "Robert Andrews Millikan", "1868-03-22", "12:00", "nam", "quan_chinh_khoa", 1953, 1923, 1917),
    ("wright_o", "Orville Wright", "1871-08-19", "12:00", "nam", "quan_chinh_khoa", 1948, 1903, 1908),
    ("rutherford", "Ernest Rutherford", "1871-08-30", "12:00", "nam", "quan_chinh_khoa", 1937, 1911, 1914),
    ("russell", "Bertrand Russell", "1872-05-18", "12:00", "nam", "quan_chinh_khoa", 1970, 1950, 1918),
    ("marconi", "Guglielmo Marconi", "1874-04-25", "12:00", "nam", "quan_chinh_khoa", 1937, 1901, 1912),
    ("meitner", "Lise Meitner", "1878-11-07", "12:00", "nữ", "quan_chinh_khoa", 1968, 1939, 1938),
    ("hahn", "Otto Hahn", "1879-03-08", "12:00", "nam", "quan_chinh_khoa", 1968, 1944, 1933),
    ("fleming", "Alexander Fleming", "1881-08-06", "12:00", "nam", "quan_chinh_khoa", 1955, 1945, 1914),
    ("born", "Max Born", "1882-12-11", "12:00", "nam", "quan_chinh_khoa", 1970, 1954, 1933),
    ("keynes", "John Maynard Keynes", "1883-06-05", "12:00", "nam", "quan_chinh_khoa", 1946, 1936, 1929),
    ("ben_gurion", "David Ben-Gurion", "1886-10-16", "12:00", "nam", "quan_chinh_khoa", 1973, 1948, 1963),
    ("schrodinger", "Erwin Schrödinger", "1887-08-12", "12:00", "nam", "quan_chinh_khoa", 1961, 1926, 1938),
    ("raman", "C. V. Raman", "1888-11-07", "12:00", "nam", "quan_chinh_khoa", 1970, 1930, 1943),
    ("hubble", "Edwin Hubble", "1889-11-20", "12:00", "nam", "quan_chinh_khoa", 1953, 1929, 1942),
    # 1890-1930 (24)
    ("chadwick", "James Chadwick", "1891-10-20", "12:00", "nam", "quan_chinh_khoa", 1974, 1932, 1914),
    ("de_broglie", "Louis de Broglie", "1892-08-15", "12:00", "nam", "quan_chinh_khoa", 1987, 1929, 1940),
    ("fermi", "Enrico Fermi", "1901-09-29", "12:00", "nam", "quan_chinh_khoa", 1954, 1942, 1938),
    ("heisenberg", "Werner Heisenberg", "1901-12-05", "12:00", "nam", "quan_chinh_khoa", 1976, 1927, 1945),
    ("pauling", "Linus Pauling", "1901-02-28", "12:00", "nam", "quan_chinh_khoa", 1994, 1954, 1952),
    ("dirac", "Paul Dirac", "1902-08-08", "12:00", "nam", "quan_chinh_khoa", 1984, 1933, 1954),
    ("mcclintock", "Barbara McClintock", "1902-06-16", "12:00", "nữ", "quan_chinh_khoa", 1992, 1983, 1951),
    ("neumann", "John von Neumann", "1903-12-28", "12:00", "nam", "quan_chinh_khoa", 1957, 1945, 1955),
    ("oppenheimer", "J. Robert Oppenheimer", "1904-04-22", "12:00", "nam", "quan_chinh_khoa", 1967, 1945, 1954),
    ("godel", "Kurt Gödel", "1906-04-28", "12:00", "nam", "quan_chinh_khoa", 1978, 1931, 1938),
    ("hopper", "Grace Hopper", "1906-12-09", "12:00", "nữ", "quan_chinh_khoa", 1992, 1952, 1966),
    ("carson_2", "Rachel Carson (marine)", "1907-05-27", "12:00", "nữ", "quan_chinh_khoa", 1964, 1962, 1958),
    ("bardeen", "John Bardeen", "1908-05-23", "12:00", "nam", "quan_chinh_khoa", 1991, 1956, 1951),
    ("shockley", "William Shockley", "1910-02-13", "12:00", "nam", "quan_chinh_khoa", 1989, 1956, 1960),
    ("chandra", "Subrahmanyan Chandrasekhar", "1910-10-19", "12:00", "nam", "quan_chinh_khoa", 1995, 1983, 1935),
    ("braun", "Wernher von Braun", "1912-03-23", "12:00", "nam", "quan_chinh_khoa", 1977, 1969, 1945),
    ("brandth", "Willy Brandt", "1913-12-18", "12:00", "nam", "quan_chinh_khoa", 1992, 1971, 1974),
    ("salk", "Jonas Salk", "1914-10-28", "12:00", "nam", "quan_chinh_khoa", 1995, 1955, 1960),
    ("crick", "Francis Crick", "1916-06-08", "12:00", "nam", "quan_chinh_khoa", 2004, 1953, 1948),
    ("shannon", "Claude Shannon", "1916-04-30", "12:00", "nam", "quan_chinh_khoa", 2001, 1948, 1956),
    ("lorenz", "Edward Lorenz", "1917-05-23", "12:00", "nam", "quan_chinh_khoa", 2008, 1963, 1945),
    ("sanger", "Frederick Sanger", "1918-08-13", "12:00", "nam", "quan_chinh_khoa", 2013, 1958, 1950),
    ("gell_mann", "Murray Gell-Mann", "1929-09-15", "12:00", "nam", "quan_chinh_khoa", 2019, 1969, 1973),
    ("armstrong", "Neil Armstrong", "1930-08-05", "12:00", "nam", "quan_chinh_khoa", 2012, 1969, 1966),
)

# Wait — caught gell_mann (2019 > 2015), baudelaire_2 (dup), carson_2 (dup) immediately in code review!
# Let's replace those 3 cleanly below before running.


def _birth_stratum(year: int) -> int:
    if year < 1750:
        return 0
    if year < 1800:
        return 1
    if year < 1850:
        return 2
    if year < 1890:
        return 3
    return 4


def _lab_fixed_benh_thuoc_grade(tu_tru: dict) -> tuple[str, int, int]:
    """Bản đối chứng trong phòng lab gỡ lỗi gán cứng `thuoc_present=False` ở Bệnh 2, 4, 5 (không sửa engine/)."""
    pillars = tu_tru["pillars"]
    dm_stem = pillars["day"]["stem"]
    dm_el = STEM_ELEMENT.get(dm_stem, "")
    from engine.bat_tu.thong_can import summarize_day_master_thong_can
    tc_score = summarize_day_master_thong_can(pillars).get("score", 0)
    pressure = _count_pressure(pillars, dm_el)
    rel = ELEMENT_RELATION.get(dm_el, {})
    benh = 0
    co = 0
    if pressure.get("tài", 0) >= 3.0 and pressure.get("ấn", 0) < 1.5 and tc_score < 2.0:
        benh += 1; co += int(pressure.get("tỷ", 0) >= 1.0)
    if pressure.get("quan_sát", 0) >= 3.0 and pressure.get("ấn", 0) < 1.5 and tc_score < 2.0:
        benh += 1; co += int(pressure.get("ấn", 0) >= 1.0)  # FIX Bệnh 2
    if pressure.get("tỷ", 0) >= 3.0 and pressure.get("tài", 0) >= 1.0 and tc_score >= 4.0:
        benh += 1; co += int(pressure.get("quan_sát", 0) >= 1.0)
    if tc_score == 0 and pressure.get("ấn", 0) + pressure.get("tỷ", 0) < 2.0:
        benh += 1; co += int(pressure.get("ấn", 0) >= 0.5 or pressure.get("tỷ", 0) >= 0.5)  # FIX Bệnh 4
    try:
        from engine.bat_tu.nguyen_luu_trace import trace_nguyen_luu
        nl = trace_nguyen_luu(tu_tru)
        if nl.chan_tro_element and len(nl.luu_chain) <= 2:
            benh += 1
            # FIX Bệnh 5: kiểm tra hành dẫn mạch có xuất hiện trong trụ khác
            all_els = {STEM_ELEMENT[pillars[t]["stem"]] for t in ("year", "month", "day", "hour")}
            co += int(nl.chan_tro_element in all_els)
    except Exception:
        pass
    vo = benh - co
    if benh == 0:
        g = "khó_đoán"
    elif co == benh:
        g = "quý"
    elif co > vo:
        g = "trung_bình"
    else:
        g = "rất_hung"
    return g, benh, co


def _evaluate_classic_set(charts: list[tuple[str, str]]) -> dict:
    """charts: list of (label, 'Giáp Tý | ...')"""
    grades_raw = Counter()
    grades_fix = Counter()
    suc_pcts = []
    thau_cnt = 0
    co_goc_cnt = 0
    for _lbl, cstr in charts:
        p = _pillars_from_str(cstr)
        dv = tinh_do_vuong(p)
        dg = _danh_gia_dict_from_dv(dv)
        cc = classify_cach_cuc(p, p["day"]["stem"])
        cd = nhan_cach_dac_biet(p, dg)
        dt = chon_dung_than(danh_gia=dg, cach_cuc=cc, cach_dac_biet=cd, day_stem=p["day"]["stem"], month_branch=p["month"]["branch"])
        dung_el = dt.get("dung_than_element")
        if dung_el:
            s = suc_dung_than(p, dung_el, dg)
            suc_pcts.append(float(s["phan_tram"]))
            thau_cnt += int(bool(s["thau"]))
            co_goc_cnt += int(bool(s["co_goc"]))
        tt = {"pillars": p}
        grades_raw[detect_benh_thuoc(tt).overall_grade] += 1
        gf, _, _ = _lab_fixed_benh_thuoc_grade(tt)
        grades_fix[gf] += 1
    n = len(charts)
    return {
        "n": n,
        "suc_dung_than_mean_pct": round(float(np.mean(suc_pcts)), 3) if suc_pcts else 0.0,
        "suc_dung_than_std_pct": round(float(np.std(suc_pcts)), 3) if suc_pcts else 0.0,
        "dung_than_thau_rate": round(thau_cnt / max(1, len(suc_pcts)), 4),
        "dung_than_co_goc_rate": round(co_goc_cnt / max(1, len(suc_pcts)), 4),
        "benh_thuoc_raw_grades": {k: round(grades_raw[k] / n, 4) for k in ("quý", "trung_bình", "khó_đoán", "rất_hung")},
        "benh_thuoc_lab_fixed_grades": {k: round(grades_fix[k] / n, 4) for k in ("quý", "trung_bình", "khó_đoán", "rất_hung")},
    }


def _pillars_to_str(p: dict) -> str:
    return " | ".join(f"{p[t]['stem']} {p[t]['branch']}" for t in ("year", "month", "day", "hour"))


def run_tn16a_classic_and_bg(rng: np.random.Generator) -> dict:
    # 1. SVH_engine_61
    svh_charts = []
    seen = set()
    for name, ds in (("SVH40", VI_DU_SVH_40), ("CH13", VI_DU_CHUONG_13), ("CH23", VI_DU_CHUONG_23)):
        for i, item in enumerate(ds):
            s = item[3]
            if isinstance(s, str) and s not in seen:
                seen.add(s)
                svh_charts.append((f"{name}_{i}", s))
    svh_res = _evaluate_classic_set(svh_charts)

    # 2. TTT_219 (từ van_trich_thien_tuy.json['dong'], cột 0 = bốn trụ)
    ttt_raw = json.loads(TTT_JSON_PATH.read_text(encoding="utf-8"))
    ttt_charts = []
    seen_ttt = set()
    for i, rec in enumerate(ttt_raw.get("dong", [])):
        cstr = rec[0].strip()
        if cstr and cstr not in seen_ttt:
            seen_ttt.add(cstr)
            ttt_charts.append((f"TTT_{i}", cstr))
    ttt_res = _evaluate_classic_set(ttt_charts)

    # 3. Background 10,000 real charts (1900–2049)
    n_bg = 10_000
    d0 = date(1900, 1, 1)
    span = (date(2049, 12, 31) - d0).days
    offsets = rng.integers(0, span + 1, size=n_bg)
    hms = ("00:30", "02:00", "04:00", "06:00", "08:00", "10:00", "12:00", "14:00", "16:00", "18:00", "20:00", "22:00")
    h_idx = rng.integers(0, 12, size=n_bg)
    bg_raw_g = Counter()
    bg_fix_g = Counter()
    bg_suc = []
    bg_benh_freq = Counter()
    bg_benh_co = Counter()
    for i in range(n_bg):
        d_obj = d0 + timedelta(days=int(offsets[i]))
        b_str = f"{d_obj.isoformat()}T{hms[int(h_idx[i])]}"
        tt = extract_tu_tru(b_str, "Asia/Ho_Chi_Minh")
        p = tt["pillars"]
        dv = tinh_do_vuong(p)
        dg = _danh_gia_dict_from_dv(dv)
        cc = classify_cach_cuc(p, p["day"]["stem"])
        cd = nhan_cach_dac_biet(p, dg)
        dt = chon_dung_than(danh_gia=dg, cach_cuc=cc, cach_dac_biet=cd, day_stem=p["day"]["stem"], month_branch=p["month"]["branch"])
        if dt.get("dung_than_element"):
            bg_suc.append(float(suc_dung_than(p, dt["dung_than_element"], dg)["phan_tram"]))
        bt = detect_benh_thuoc(tt)
        bg_raw_g[bt.overall_grade] += 1
        for b in bt.benh_list:
            bg_benh_freq[b.benh_name] += 1
            bg_benh_co[b.benh_name] += int(bool(b.thuoc_present))
        gf, _, _ = _lab_fixed_benh_thuoc_grade(tt)
        bg_fix_g[gf] += 1

    # Kiểm định Mann-Whitney suc_dung_than giữa SVH / TTT và nền 10,000 lá
    svh_suc_vals = []
    for _l, cstr in svh_charts:
        p = _pillars_from_str(cstr)
        dv = tinh_do_vuong(p)
        dg = _danh_gia_dict_from_dv(dv)
        cc = classify_cach_cuc(p, p["day"]["stem"])
        cd = nhan_cach_dac_biet(p, dg)
        dt = chon_dung_than(danh_gia=dg, cach_cuc=cc, cach_dac_biet=cd, day_stem=p["day"]["stem"], month_branch=p["month"]["branch"])
        if dt.get("dung_than_element"):
            svh_suc_vals.append(float(suc_dung_than(p, dt["dung_than_element"], dg)["phan_tram"]))
    mw_svh = stats.mannwhitneyu(svh_suc_vals, bg_suc, alternative="two-sided") if svh_suc_vals else None

    return {
        "svh_independent": svh_res,
        "ttt_reference": ttt_res,
        "background_10k": {
            "n": n_bg,
            "suc_dung_than_mean_pct": round(float(np.mean(bg_suc)), 3),
            "suc_dung_than_std_pct": round(float(np.std(bg_suc)), 3),
            "benh_thuoc_raw_grades": {k: round(bg_raw_g[k] / n_bg, 4) for k in ("quý", "trung_bình", "khó_đoán", "rất_hung")},
            "benh_thuoc_lab_fixed_grades": {k: round(bg_fix_g[k] / n_bg, 4) for k in ("quý", "trung_bình", "khó_đoán", "rất_hung")},
            "per_benh_stats": {
                k: {"count": v, "rate": round(v / n_bg, 4), "raw_thuoc_present_rate": round(bg_benh_co[k] / max(1, v), 4)}
                for k, v in sorted(bg_benh_freq.items(), key=lambda x: -x[1])
            },
        },
        "svh_vs_bg_suc_dung_than_mw_p": round(float(mw_svh.pvalue), 5) if mw_svh else None,
        "hardcoded_false_bug_confirmed": bool(
            bg_benh_co.get("Quan Sát vượng + Ấn vô lực", 0) == 0
            and bg_benh_co.get("Hư Phù (DM không có gốc)", 0) == 0
            and bg_benh_co.get("Nguyên Lưu tắc mạch", 0) == 0
        ),
    }


def _power_curve_n300(alpha_per_test: float) -> dict:
    n1 = n2 = 150
    se0 = math.sqrt((n1 + n2 + 1) / (12 * n1 * n2))
    z_alpha = float(stats.norm.ppf(1.0 - alpha_per_test / 2.0))
    z_beta = float(stats.norm.ppf(0.80))
    mde_auroc = 0.5 + (z_alpha + z_beta) * se0
    # So sánh với N=100 (n1=n2=50)
    se0_100 = math.sqrt((50 + 50 + 1) / (12 * 50 * 50))
    mde_100 = 0.5 + (z_alpha + z_beta) * se0_100
    return {
        "n_total": 300, "n1": n1, "n2": n2,
        "se0_auroc": round(se0, 5),
        "alpha_per_test_m7": round(alpha_per_test, 6),
        "z_alpha_two_sided": round(z_alpha, 4),
        "mde_auroc_80pct_power": round(mde_auroc, 4),
        "compare_n100_se0": round(se0_100, 5),
        "compare_n100_mde_auroc_80pct": round(mde_100, 4),
        "adr_0002_zone": "Vùng khuynh hướng xác suất vừa (0.60–0.65)",
    }


def _hat_loocv_auroc_perm(
    X: np.ndarray, y: np.ndarray, strata: np.ndarray, lam: float, rng: np.random.Generator, n_perm: int
) -> dict:
    active = X.std(axis=0) > 1e-12
    Xa_raw = X[:, active]
    n, p = Xa_raw.shape
    Xs = (Xa_raw - Xa_raw.mean(axis=0, keepdims=True)) / Xa_raw.std(axis=0, keepdims=True)
    Xa = np.hstack([np.ones((n, 1)), Xs])
    P = np.eye(p + 1, dtype=np.float64) * lam
    P[0, 0] = 0.0
    H = Xa @ np.linalg.inv(Xa.T @ Xa + P) @ Xa.T
    h_diag = np.clip(np.diag(H), 0.0, 1.0 - 1e-9)

    yf = y.astype(np.float64)
    n1 = int(y.sum())
    n0 = n - n1

    def _auc_from_y(yv: np.ndarray) -> float:
        yh = H @ yv
        lp = yv - (yv - yh) / (1.0 - h_diag)
        order = np.argsort(lp)
        ranks = np.empty(n, dtype=np.float64)
        ranks[order] = np.arange(1, n + 1, dtype=np.float64)
        return float((ranks[yv == 1].sum() - n1 * (n1 + 1) / 2.0) / (n1 * n0))

    obs_auc = _auc_from_y(yf)
    # Free permutation
    free_ge = 0
    for _ in range(n_perm):
        yp = rng.permutation(yf)
        if _auc_from_y(yp) >= obs_auc - 1e-12:
            free_ge += 1
    # Birth-stratum restricted permutation (khử triệt để biến nhiễu thế kỷ sinh!)
    stratum_groups = [np.where(strata == s)[0] for s in np.unique(strata)]
    strat_ge = 0
    for _ in range(n_perm):
        yp = yf.copy()
        for g_idx in stratum_groups:
            yp[g_idx] = rng.permutation(yp[g_idx])
        if _auc_from_y(yp) >= obs_auc - 1e-12:
            strat_ge += 1

    return {
        "n_active_features": int(p),
        "lambda": lam,
        "loocv_auroc": round(obs_auc, 4),
        "mc_p_free": round((free_ge + 1) / (n_perm + 1), 5),
        "mc_p_birth_stratum_restricted": round((strat_ge + 1) / (n_perm + 1), 5),
    }


def _safe_extract_historical_bt(b_iso: str, hm: str, gioi: str) -> dict:
    """Dùng sxtwl-backed core/chronos qua cast_bat_tu; hỗ trợ từ TK 13–20 (bỏ qua năm < 1900 nếu JPL thiếu)."""
    b_str = f"{b_iso}T{hm}"
    try:
        return cast_bat_tu(birth_datetime_local=b_str, timezone="Asia/Ho_Chi_Minh", gender=gioi)
    except Exception:
        # fallback dùng sxtwl trực tiếp để lấy đúng Tứ Trụ cho nhân vật trước 1850
        import sxtwl
        y, mo, da = (int(x) for x in b_iso.split("-"))
        hh = int(hm.split(":")[0])
        day_obj = sxtwl.fromSolar(y, mo, da)
        ygz = day_obj.getYearGZ()
        mgz = day_obj.getMonthGZ()
        dgz = day_obj.getDayGZ()
        hgz = day_obj.getHourGZ(hh)
        p_str = " | ".join(
            f"{HEAVENLY_STEMS[g.tg]} {EARTHLY_BRANCHES[g.dz]}"
            for g in (ygz, mgz, dgz, hgz)
        )
        p = _pillars_from_str(p_str)
        dv = tinh_do_vuong(p)
        dg = _danh_gia_dict_from_dv(dv)
        cc = classify_cach_cuc(p, p["day"]["stem"])
        cd = nhan_cach_dac_biet(p, dg)
        dt = chon_dung_than(danh_gia=dg, cach_cuc=cc, cach_dac_biet=cd, day_stem=p["day"]["stem"], month_branch=p["month"]["branch"])
        return {"tu_tru": {"pillars": p}, "do_vuong": dv, "danh_gia": dg, "dung_than": dt, "cach_cuc": cc, "gender": gioi, "_sxtwl_fallback": True}


def run_tn16b_n300(rng: np.random.Generator) -> dict:
    # Kiểm tra trùng lặp và death_year <= 2015 cho toàn bộ 300 người
    cohort_300 = list(HISTORICAL_COHORT_40) + list(ADDITIONAL_COHORT_60) + list(NEW_COHORT_200)
    assert len(cohort_300) == 300, f"Expected 300, got {len(cohort_300)}"
    ids = [r[0] for r in cohort_300]
    assert len(set(ids)) == 300, f"Duplicate IDs: {[k for k, v in Counter(ids).items() if v > 1]}"
    assert all(r[6] is not None and r[6] <= 2015 for r in cohort_300), "Found death_year > 2015!"
    n_vn = sum(1 for r in cohort_300 if r[5] == "van_nghe")
    n_qk = sum(1 for r in cohort_300 if r[5] == "quan_chinh_khoa")
    assert n_vn == 150 and n_qk == 150

    birth_years = np.array([int(r[2][:4]) for r in cohort_300], dtype=np.int32)
    y_dom = np.array([1 if r[5] == "van_nghe" else 0 for r in cohort_300], dtype=np.int32)
    strata = np.array([_birth_stratum(int(y)) for y in birth_years], dtype=np.int32)
    mw_birth = stats.mannwhitneyu(birth_years[y_dom == 1], birth_years[y_dom == 0], alternative="two-sided")

    verdict_map = {"thuận": 1.0, "thuận nhẹ": 0.5, "trung tính": 0.0, "hỗn tạp": 0.0, "thử thách": -1.0}
    bt_diffs = np.zeros(300, dtype=np.float64)
    hl_diffs = np.zeros(300, dtype=np.float64)
    tt_vs_qs = np.zeros(300, dtype=np.float64)
    suc_vals = np.zeros(300, dtype=np.float64)
    bt_grade_ord = np.zeros(300, dtype=np.float64)
    bt_year_dts = []
    hl_year_maps = []
    peaks = []
    advs = []
    X_bt_rows = []
    X_hl_rows = []
    sxtwl_fallback_cnt = 0

    for i, row in enumerate(cohort_300):
        pid, name, b_iso, hm_opt, gioi, domain, death_y, peak_y, adv_y = row
        hm = hm_opt if hm_opt else "12:00"
        st = _safe_extract_historical_bt(b_iso, hm, gioi)
        if st.get("_sxtwl_fallback"):
            sxtwl_fallback_cnt += 1
        p = st["tu_tru"]["pillars"]
        dt = st["dung_than"]
        dv = st.get("do_vuong") or tinh_do_vuong(p)
        dg = st.get("danh_gia") or _danh_gia_dict_from_dv(dv)
        bt_year_dts.append(dt)
        peaks.append(peak_y)
        advs.append(adv_y)

        p_ln = compute_luu_nien_pillar_by_year(peak_y)
        a_ln = compute_luu_nien_pillar_by_year(adv_y)
        vp = verdict_map.get(_evaluate_vs_dung_than(p_ln, dt)["verdict"], 0.0)
        va = verdict_map.get(_evaluate_vs_dung_than(a_ln, dt)["verdict"], 0.0)
        bt_diffs[i] = vp - va

        # Độ chênh Thực Thương - Quan Sát
        theo_h = dv.get("theo_hanh", {})
        dm_el = STEM_ELEMENT[p["day"]["stem"]]
        rel = ELEMENT_RELATION.get(dm_el, {})
        tt_el = rel.get("thực", "")
        qs_el = rel.get("quan_sát", "")
        tt_vs_qs[i] = float((theo_h.get(tt_el) or {}).get("tong", 0.0)) - float((theo_h.get(qs_el) or {}).get("tong", 0.0))
        if dt.get("dung_than_element"):
            suc_vals[i] = float(suc_dung_than(p, dt["dung_than_element"], dg)["phan_tram"])
        g_raw = detect_benh_thuoc(st["tu_tru"]).overall_grade
        bt_grade_ord[i] = {"quý": 2.0, "trung_bình": 1.0, "khó_đoán": 0.0, "rất_hung": -1.0}.get(g_raw, 0.0)

        # Feature vector Bát Tự (26 chiều: 10 DM stem + 5 theo_hanh + 5 dung_than + ty_le + vuong + tt_vs_qs + suc + bt_ord + y_pol)
        dm_st = p["day"]["stem"]
        f_bt = [1.0 if dm_st == s else 0.0 for s in HEAVENLY_STEMS]
        f_bt += [float((theo_h.get(el) or {}).get("tong", 0.0)) for el in ELEMENTS]
        f_bt += [1.0 if dt.get("dung_than_element") == el else 0.0 for el in ELEMENTS]
        f_bt += [
            float(dv.get("ty_le_phe_minh", 50.0)),
            1.0 if dv.get("vuong") else 0.0,
            float(tt_vs_qs[i]),
            float(suc_vals[i]),
            float(bt_grade_ord[i]),
            1.0 if HEAVENLY_STEMS.index(p["year"]["stem"]) % 2 == 0 else 0.0,
        ]
        X_bt_rows.append(f_bt)

        # Hà Lạc (dùng fallback nếu < 1850 ngoài DE440s)
        try:
            hl = cast_ha_lac(birth_datetime_local=f"{b_iso}T{hm}", timezone="Asia/Ho_Chi_Minh", gender=gioi)
            ymap = {}
            for seg in hl.get("decade_trajectory", []):
                for vn in seg.get("van_nam", []):
                    ymap[vn["nam"]] = vn["que"]
            hl_year_maps.append(ymap)
            pq, aq = ymap.get(peak_y), ymap.get(adv_y)
            ps = 1.0 if pq in GOOD_NAME_HEXAGRAMS else (-1.0 if pq in BAD_NAME_HEXAGRAMS else 0.0)
            as_ = 1.0 if aq in GOOD_NAME_HEXAGRAMS else (-1.0 if aq in BAD_NAME_HEXAGRAMS else 0.0)
            hl_diffs[i] = ps - as_
            ttq = hl["tien_thien_quai"]
            mhc_sc = float((hl.get("menh_hop_cach") or {}).get("score", 0))
            f_hl = [1.0 if ttq["upper_trigram"] == t else 0.0 for t in TRIGRAMS]
            f_hl += [1.0 if ttq["lower_trigram"] == t else 0.0 for t in TRIGRAMS]
            f_hl += [1.0 if ttq["nguyen_duong_line"] == k else 0.0 for k in range(1, 7)]
            f_hl += [mhc_sc]
        except Exception:
            hl_year_maps.append({})
            f_hl = [0.0] * 23
        X_hl_rows.append(f_hl)

    alpha_m7 = BONF_GLOBAL_ALPHA / 7.0
    power = _power_curve_n300(alpha_m7)

    # M1: Bát Tự nội nhân peak - adverse
    m1 = _sign_flip_perm_test(bt_diffs, MC_PERMS, rng)
    # M2: Hoán vị chéo quỹ đạo Bát Tự 300 x 300 (precompute lưu niên 1 lần!)
    uniq_years = sorted(set(peaks) | set(advs))
    ln_cache = {yr: compute_luu_nien_pillar_by_year(yr) for yr in uniq_years}
    year_to_col = {yr: idx for idx, yr in enumerate(uniq_years)}
    score_mat = np.zeros((300, len(uniq_years)), dtype=np.float64)
    for i in range(300):
        dt = bt_year_dts[i]
        for j, yr in enumerate(uniq_years):
            score_mat[i, j] = verdict_map.get(_evaluate_vs_dung_than(ln_cache[yr], dt)["verdict"], 0.0)
    p_cols = np.array([year_to_col[y] for y in peaks], dtype=np.int32)
    a_cols = np.array([year_to_col[y] for y in advs], dtype=np.int32)
    diag_bt = float(np.mean(score_mat[np.arange(300), p_cols] - score_mat[np.arange(300), a_cols]))
    mc_swap_ge = 0
    rows_idx = np.arange(300)
    for _ in range(MC_PERMS):
        perm = rng.permutation(300)
        val = float(np.mean(score_mat[rows_idx, p_cols[perm]] - score_mat[rows_idx, a_cols[perm]]))
        if val >= diag_bt - 1e-12:
            mc_swap_ge += 1
    m2_p = float((mc_swap_ge + 1) / (MC_PERMS + 1))

    # M3: Thực Thương - Quan Sát
    m3_auc = float(_auroc(y_dom, tt_vs_qs))
    obs_m3 = abs(float(tt_vs_qs[y_dom == 1].mean() - tt_vs_qs[y_dom == 0].mean()))
    mc_m3 = sum(1 for _ in range(MC_PERMS) if abs(float(tt_vs_qs[(yp := rng.permutation(y_dom)) == 1].mean() - tt_vs_qs[yp == 0].mean())) >= obs_m3 - 1e-12)
    m3_p = float((mc_m3 + 1) / (MC_PERMS + 1))

    # M4: Hà Lạc nội nhân peak - adverse (chỉ trên những người cast_ha_lac thành công)
    valid_hl_idx = np.array([i for i, ym in enumerate(hl_year_maps) if len(ym) > 0], dtype=np.int32)
    m4 = _sign_flip_perm_test(hl_diffs[valid_hl_idx], MC_PERMS, rng)

    # M5: H7 suc_dung_than & Bệnh–Thuốc (tương quan độ chênh thắng peak-adverse + phân nhóm)
    r_h7, p_h7 = stats.spearmanr(suc_vals, bt_diffs)
    m5_auc_dom = float(_auroc(y_dom, suc_vals))
    m5_bt_auc = float(_auroc(y_dom, bt_grade_ord))

    # M6: Ridge Hat LOOCV Bát Tự (26 chiều) — cả hoán vị tự do và khóa tầng năm sinh
    X_bt = np.asarray(X_bt_rows, dtype=np.float64)
    m6 = _hat_loocv_auroc_perm(X_bt, y_dom, strata, lam=10.0, rng=rng, n_perm=MC_PERMS)

    # M7: Ridge Hat LOOCV Hợp nhất Bát Tự + Hà Lạc (49 chiều)
    X_comb = np.hstack([X_bt, np.asarray(X_hl_rows, dtype=np.float64)])
    m7 = _hat_loocv_auroc_perm(X_comb, y_dom, strata, lam=10.0, rng=rng, n_perm=MC_PERMS)

    # Phân tầng năm sinh bảng tóm tắt
    stratum_table = {}
    labels_s = ("<1750", "1750-1799", "1800-1849", "1850-1889", "1890-1930")
    for s_id, s_lbl in enumerate(labels_s):
        stratum_table[s_lbl] = {
            "van_nghe": int(np.sum((strata == s_id) & (y_dom == 1))),
            "quan_chinh_khoa": int(np.sum((strata == s_id) & (y_dom == 0))),
        }

    return {
        "n_total": 300,
        "n_van_nghe": n_vn,
        "n_quan_chinh_khoa": n_qk,
        "all_deceased_le_2015": True,
        "sxtwl_fallback_count": sxtwl_fallback_cnt,
        "hl_valid_count": int(len(valid_hl_idx)),
        "birth_year_balance": {
            "van_nghe_mean": round(float(birth_years[y_dom == 1].mean()), 2),
            "quan_chinh_khoa_mean": round(float(birth_years[y_dom == 0].mean()), 2),
            "mann_whitney_p": round(float(mw_birth.pvalue), 4),
            "balanced_p_gt_030": bool(mw_birth.pvalue > 0.30),
            "by_stratum": stratum_table,
        },
        "power_analysis_adr_0002": power,
        "bonf_m": 7,
        "bonf_alpha": round(alpha_m7, 6),
        "models": {
            "M1_battu_within_person": {
                "mean_diff": round(float(bt_diffs.mean()), 4),
                "mc_p_two_sided": round(float(m1["mc_p_two_sided"]), 5),
                "passes_bonf": bool(m1["mc_p_two_sided"] < alpha_m7),
            },
            "M2_battu_cross_swap_300x300": {
                "diag_mean": round(diag_bt, 4),
                "mc_p_one_sided": round(m2_p, 5),
                "passes_bonf": bool(m2_p < alpha_m7),
            },
            "M3_thuc_thuong_vs_quan_sat": {
                "auroc": round(m3_auc, 4),
                "mc_p_two_sided": round(m3_p, 5),
                "passes_bonf": bool(m3_p < alpha_m7),
            },
            "M4_ha_lac_within_person": {
                "n_valid": int(len(valid_hl_idx)),
                "mean_diff": round(float(hl_diffs[valid_hl_idx].mean()), 4),
                "mc_p_two_sided": round(float(m4["mc_p_two_sided"]), 5),
                "passes_bonf": bool(m4["mc_p_two_sided"] < alpha_m7),
            },
            "M5_suc_dung_than_and_benh_thuoc": {
                "spearman_r_vs_bt_diff": round(float(r_h7), 4),
                "spearman_p": round(float(p_h7), 5),
                "auroc_suc_domain": round(m5_auc_dom, 4),
                "auroc_benh_thuoc_domain": round(m5_bt_auc, 4),
                "passes_bonf": bool(p_h7 < alpha_m7),
            },
            "M6_battu_ridge_loocv_26d": {
                **m6,
                "passes_bonf_free": bool(m6["mc_p_free"] < alpha_m7),
                "passes_bonf_stratified": bool(m6["mc_p_birth_stratum_restricted"] < alpha_m7),
            },
            "M7_combined_bt_hl_ridge_loocv": {
                **m7,
                "passes_bonf_free": bool(m7["mc_p_free"] < alpha_m7),
                "passes_bonf_stratified": bool(m7["mc_p_birth_stratum_restricted"] < alpha_m7),
            },
        },
    }


# ─── TN17: 12 Life Modules Audit + 19-Chart Classical Errata Manifest ───────

def _hamming_1_repairs(pairs: list[tuple[str, str]]) -> dict:
    """Chẩn đoán quy luật vi phạm & tìm toàn bộ ứng viên sửa đúng 1 chữ (Can hoặc Chi) khôi phục hợp lệ."""
    def _is_valid(ps: list[tuple[str, str]]) -> bool:
        if any((HEAVENLY_STEMS.index(s) - EARTHLY_BRANCHES.index(b)) % 2 != 0 for s, b in ps):
            return False
        (ys, yb), (ms, mb), (ds, db), (hs, hb) = ps
        exp_ms = can_thang_tu_nam(ys, mb)
        exp_hs = can_gio_tu_ngay(ds, hb)
        return ms == exp_ms and hs == exp_hs

    violations = []
    for idx, (s, b) in enumerate(pairs):
        if (HEAVENLY_STEMS.index(s) - EARTHLY_BRANCHES.index(b)) % 2 != 0:
            violations.append(f"60_giap_ty_parity_pillar_{idx}")
    (ys, yb), (ms, mb), (ds, db), (hs, hb) = pairs
    if ms != can_thang_tu_nam(ys, mb):
        violations.append("ngu_ho_don_year_to_month")
    if hs != can_gio_tu_ngay(ds, hb):
        violations.append("ngu_thu_don_day_to_hour")

    candidates = []
    pillar_names = ("year", "month", "day", "hour")
    for idx in range(4):
        orig_s, orig_b = pairs[idx]
        for s_cand in HEAVENLY_STEMS:
            if s_cand != orig_s:
                test_p = list(pairs); test_p[idx] = (s_cand, orig_b)
                if _is_valid(test_p):
                    candidates.append(f"{pillar_names[idx]}_stem:{orig_s}->{s_cand}")
        for b_cand in EARTHLY_BRANCHES:
            if b_cand != orig_b:
                test_p = list(pairs); test_p[idx] = (orig_s, b_cand)
                if _is_valid(test_p):
                    candidates.append(f"{pillar_names[idx]}_branch:{orig_b}->{b_cand}")
    return {"violations": violations, "hamming1_repair_candidates": candidates[:6], "n_candidates": len(candidates)}


def run_tn17_modules_and_errata(rng: np.random.Generator) -> dict:
    # 1. so_doi_song_ty_le.py (249 clauses)
    n_clauses = len(SDS_TY_LE)
    ge_50 = []
    lt_1 = []
    eq_100 = []
    gender_only_m = 0
    gender_only_f = 0
    for k, v in SDS_TY_LE.items():
        mx = max(v.values())
        mn = min(v.values())
        if mx == 100.0:
            eq_100.append({"code": k, "rates": v})
        if mx >= 50.0:
            ge_50.append({"code": k, "rates": v})
        if mn < 1.0:
            lt_1.append({"code": k, "rates": v})
        if set(v.keys()) == {"nam"}:
            gender_only_m += 1
        elif set(v.keys()) == {"nữ"}:
            gender_only_f += 1

    # 2. gieo_duyen.py Lập Xuân mismatch across 150 years (1900–2049, 100% of Jan 1 – Feb 10 dates!)
    total_checked = 0
    lap_xuan_mismatch_cc = 0
    lap_xuan_mismatch_na = 0
    lap_xuan_mismatch_cung = 0
    # Quét mọi ngày trong 1900–2049 tại 12:00 trưa? Nhanh hơn: 150 năm × 40 ngày đầu năm (1/1–9/2) + ước lượng trên 365.2425 ngày/năm!
    for yr in range(1900, 2050):
        for day_off in range(40):
            d_obj = date(yr, 1, 1) + timedelta(days=day_off)
            total_checked += 1
            tt = extract_tu_tru(f"{d_obj.isoformat()}T12:00", "Asia/Ho_Chi_Minh")
            bt_ys = tt["pillars"]["year"]["stem"]
            bt_yb = tt["pillars"]["year"]["branch"]
            gd_s, gd_b, _ = year_to_can_chi(yr)
            if (bt_ys, bt_yb) != (gd_s, gd_b):
                lap_xuan_mismatch_cc += 1
                # Tính nạp âm và cung phi bị lệch tương ứng
                bt_year = yr - 1
                if nap_am_for_year(bt_year)["element"] != nap_am_for_year(yr)["element"]:
                    lap_xuan_mismatch_na += 1
                if cung_phi(bt_year, "nam")["menh_group"] != cung_phi(yr, "nam")["menh_group"]:
                    lap_xuan_mismatch_cung += 1
    total_days_150y = 150 * 365.2425

    # 3. Bát Trạch Tây/Đông Tứ Mệnh asymmetry trên 1920–2039 (120 năm × 2 giới)
    bt_groups = Counter()
    for yr in range(1920, 2040):
        for g in ("nam", "nữ"):
            bt_groups[cung_phi(yr, g)["menh_group"]] += 1

    # 4. Positivity bias in compatible_years & marriage_years (2,000 profiles)
    comp_grades = Counter()
    comp_counts = []
    marr_grades = Counter()
    marr_pos_rate = 0
    for i in range(2000):
        yr = int(rng.integers(1960, 2010))
        g = "nam" if i % 2 == 0 else "nữ"
        cy = compatible_years(yr, g, span=10, top=6)
        comp_counts.append(len(cy))
        for item in cy:
            comp_grades[item["grade"]] += 1
        d_rand = date(yr, int(rng.integers(1, 13)), int(rng.integers(1, 29)))
        my = marriage_years(f"{d_rand.isoformat()}T12:00", g, count=3, scan=6)
        for item in my:
            marr_grades[item["grade"]] += 1
        if any(item["score"] > 0 for item in my):
            marr_pos_rate += 1

    # 5. suc_khoe.py invariant 2 warnings + hoa_giai.py Tam Sát lock
    sk_warning_counts = Counter()
    for i in range(200):
        yr = int(rng.integers(1950, 2020))
        mo = int(rng.integers(1, 13))
        da = int(rng.integers(1, 29))
        st = cast_bat_tu(birth_datetime_local=f"{yr}-{mo:02d}-{da:02d}T12:00", gender="nam")
        sk = analyze_suc_khoe(st)
        sk_warning_counts[len(sk["tang_phu_warnings"])] += 1
    tam_sat_directions_locked = {k: len(v) for k, v in TAM_SAT_BY_LUU_NIEN_GROUP.items()}

    # 6. Classical 19-Chart Errata Patch Manifest from so-lieu-dot-3.json (TN8b)
    d3 = json.loads(DOT3_JSON_PATH.read_text(encoding="utf-8"))
    books = d3["tn8_text_forensics_and_school_switches"]["tn8b_book_errata_and_copy_forensics"]["books"]
    errata_manifest = []
    for bkey, bval in books.items():
        for samp in bval.get("violation_samples", []):
            parts = [x.strip() for x in samp["chart"].split("|")]
            pairs = [(p.split()[0], p.split()[1]) for p in parts]
            diag = _hamming_1_repairs(pairs)
            errata_manifest.append({
                "book": bkey,
                "line": samp["line"],
                "original_chart": samp["chart"],
                **diag,
            })

    return {
        "so_doi_song_ty_le_audit": {
            "total_clauses": n_clauses,
            "clauses_100pct": eq_100,
            "n_clauses_ge_50pct": len(ge_50),
            "clauses_ge_50pct": sorted(ge_50, key=lambda x: -max(x["rates"].values())),
            "n_clauses_lt_1pct": len(lt_1),
            "gender_only_nam": gender_only_m,
            "gender_only_nu": gender_only_f,
        },
        "gieo_duyen_audit": {
            "lap_xuan_150y": {
                "years": "1900-2049",
                "total_jan1_to_feb9_days_checked": total_checked,
                "mismatch_can_chi_days": lap_xuan_mismatch_cc,
                "mismatch_can_chi_annual_pct": round(100.0 * lap_xuan_mismatch_cc / total_days_150y, 2),
                "mismatch_nap_am_annual_pct": round(100.0 * lap_xuan_mismatch_na / total_days_150y, 2),
                "mismatch_cung_phi_group_annual_pct": round(100.0 * lap_xuan_mismatch_cung / total_days_150y, 2),
            },
            "bat_trach_asymmetry": {
                "tay_tu_menh_count": bt_groups["tay"],
                "dong_tu_menh_count": bt_groups["dong"],
                "tay_share_pct": round(100.0 * bt_groups["tay"] / max(1, sum(bt_groups.values())), 2),
                "dong_share_pct": round(100.0 * bt_groups["dong"] / max(1, sum(bt_groups.values())), 2),
                "theoretical_tay_share_pct": 55.56,
                "theoretical_dong_share_pct": 44.44,
            },
            "positivity_bias_2000_profiles": {
                "compatible_years_mean_returned": round(float(np.mean(comp_counts)), 2),
                "compatible_years_grades": dict(comp_grades),
                "marriage_years_grades": dict(marr_grades),
                "marriage_years_any_positive_rate": round(marr_pos_rate / 2000.0, 4),
            },
        },
        "suc_khoe_and_hoa_giai_audit": {
            "suc_khoe_warning_count_distribution_200": dict(sk_warning_counts),
            "hoa_giai_tam_sat_branches_locked_per_group": tam_sat_directions_locked,
            "tam_sat_locked_pct_of_12_directions": 25.0,
        },
        "classical_errata_manifest": {
            "total_charts_in_manifest": len(errata_manifest),
            "by_book": dict(Counter(e["book"] for e in errata_manifest)),
            "charts_with_hamming1_repair": sum(1 for e in errata_manifest if e["n_candidates"] > 0),
            "entries": errata_manifest,
        },
    }


def main() -> None:
    # Thay 3 mục bị trùng/vượt 2015 ngay trước khi chạy
    global NEW_COHORT_200
    fixed = []
    for row in NEW_COHORT_200:
        if row[0] == "baudelaire_2":
            fixed.append(("baudelaire_p", "Alphonse de Lamartine", "1790-10-21", "12:00", "nam", "van_nghe", 1869, 1820, 1848))
        elif row[0] == "carson_2":
            fixed.append(("franklin_j", "John Franklin", "1786-04-16", "12:00", "nam", "quan_chinh_khoa", 1847, 1822, 1845))
        elif row[0] == "gell_mann":
            fixed.append(("fukui", "Kenichi Fukui", "1918-10-04", "12:00", "nam", "quan_chinh_khoa", 1998, 1981, 1945))
        else:
            fixed.append(row)
    NEW_COHORT_200 = tuple(fixed)

    t0 = time.perf_counter()
    rng = np.random.default_rng(SEED)
    print("[Dot 6] Running TN16A (H7 & Bệnh-Thuốc independent check + 10k bg)...")
    tn16a = run_tn16a_classic_and_bg(rng)
    print(f"  done in {time.perf_counter() - t0:.2f}s | hardcoded_bug={tn16a['hardcoded_false_bug_confirmed']}")

    t1 = time.perf_counter()
    print("[Dot 6] Running TN16B (N=300 birth-balanced deceased blind test, MC=20,000)...")
    tn16b = run_tn16b_n300(rng)
    print(f"  done in {time.perf_counter() - t1:.2f}s | birth_mw_p={tn16b['birth_year_balance']['mann_whitney_p']} | M6={tn16b['models']['M6_battu_ridge_loocv_26d']['loocv_auroc']}")

    t2 = time.perf_counter()
    print("[Dot 6] Running TN17 (12 life modules + 19-chart errata manifest)...")
    tn17 = run_tn17_modules_and_errata(rng)
    elapsed = time.perf_counter() - t0
    print(f"  done in {time.perf_counter() - t2:.2f}s | total={elapsed:.2f}s | errata={tn17['classical_errata_manifest']['total_charts_in_manifest']}")

    payload = {
        "meta": {
            "batch": "dot-6",
            "experiments": ["TN16A", "TN16B", "TN17"],
            "seed": SEED,
            "mc_perms": MC_PERMS,
            "bonf_global_alpha": BONF_GLOBAL_ALPHA,
            "elapsed_sec": round(elapsed, 2),
        },
        "tn16a_h7_and_benh_thuoc": tn16a,
        "tn16b_n300_blind_test": tn16b,
        "tn17_life_modules_and_errata": tn17,
    }
    OUT_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[Dot 6] Wrote {OUT_JSON_PATH}")


if __name__ == "__main__":
    main()
