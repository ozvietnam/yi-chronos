"""Tập N = 100 nhân vật lịch sử đã qua đời (năm mất <= 2015) dùng kiểm định bác bỏ mù Mũi 2.

Chỉ gồm danh nhân công cộng đã mất (năm mất <= 2015), trải đều 12 tháng sinh và
nhiều thế kỷ/lĩnh vực. Mỗi bản ghi gồm:
  (id, birth_date_iso, gender, peak_year, adverse_year, death_year)
"""
from __future__ import annotations

# 100 nhân vật lịch sử độc lập, 100% death_year <= 2015.
HISTORICAL_COHORT_100: tuple[tuple[str, str, str, int, int, int], ...] = (
    # Tháng 1
    ("benjamin_franklin", "1706-01-17", "nam", 1776, 1790, 1790),
    ("wolfgang_mozart", "1756-01-27", "nam", 1786, 1791, 1791),
    ("edgar_allan_poe", "1809-01-19", "nam", 1845, 1849, 1849),
    ("virginia_woolf", "1882-01-25", "nữ", 1927, 1941, 1941),
    ("franklin_roosevelt", "1882-01-30", "nam", 1933, 1945, 1945),
    ("paul_cezanne", "1839-01-19", "nam", 1895, 1906, 1906),
    ("simone_de_beauvoir", "1908-01-09", "nữ", 1949, 1986, 1986),
    ("david_lloyd_george", "1863-01-17", "nam", 1916, 1945, 1945),
    ("anton_chekhov", "1860-01-29", "nam", 1901, 1904, 1904),
    # Tháng 2
    ("charles_darwin", "1809-02-12", "nam", 1859, 1882, 1882),
    ("abraham_lincoln", "1809-02-12", "nam", 1863, 1865, 1865),
    ("thomas_edison", "1847-02-11", "nam", 1879, 1931, 1931),
    ("galileo_galilei", "1564-02-15", "nam", 1610, 1633, 1642),
    ("charles_dickens", "1812-02-07", "nam", 1850, 1870, 1870),
    ("frederic_chopin", "1810-02-22", "nam", 1838, 1849, 1849),
    ("victor_hugo", "1802-02-26", "nam", 1862, 1870, 1885),
    ("nicolaus_copernicus", "1473-02-19", "nam", 1543, 1543, 1543),
    # Tháng 3
    ("albert_einstein", "1879-03-14", "nam", 1905, 1955, 1955),
    ("johann_bach", "1685-03-31", "nam", 1723, 1750, 1750),
    ("vincent_van_gogh", "1853-03-30", "nam", 1888, 1890, 1890),
    ("alexander_bell", "1847-03-03", "nam", 1876, 1922, 1922),
    ("rosa_luxemburg", "1871-03-05", "nữ", 1913, 1919, 1919),
    ("robert_frost", "1874-03-26", "nam", 1924, 1963, 1963),
    ("otto_von_bismarck", "1815-03-31", "nam", 1871, 1890, 1898),
    ("rene_descartes", "1596-03-31", "nam", 1637, 1650, 1650),
    # Tháng 4
    ("leonardo_da_vinci", "1452-04-15", "nam", 1503, 1519, 1519),
    ("william_shakespeare", "1564-04-23", "nam", 1601, 1616, 1616),
    ("charlie_chaplin", "1889-04-16", "nam", 1936, 1952, 1977),
    ("immanuel_kant", "1724-04-22", "nam", 1781, 1804, 1804),
    ("carl_gauss", "1777-04-30", "nam", 1801, 1855, 1855),
    ("ella_fitzgerald", "1917-04-25", "nữ", 1958, 1996, 1996),
    ("vladimir_lenin", "1870-04-22", "nam", 1917, 1924, 1924),
    ("gabriel_garcia_marquez", "1927-03-06", "nam", 1982, 2014, 2014),
    # Tháng 5
    ("sigmund_freud", "1856-05-06", "nam", 1900, 1938, 1939),
    ("pyotr_tchaikovsky", "1840-05-07", "nam", 1877, 1893, 1893),
    ("richard_feynman", "1918-05-11", "nam", 1965, 1988, 1988),
    ("john_kennedy", "1917-05-29", "nam", 1961, 1963, 1963),
    ("florence_nightingale", "1820-05-12", "nữ", 1860, 1910, 1910),
    ("karl_marx", "1818-05-05", "nam", 1867, 1883, 1883),
    ("audrey_hepburn", "1929-05-04", "nữ", 1954, 1993, 1993),
    ("john_stuart_mill", "1806-05-20", "nam", 1859, 1873, 1873),
    ("richard_wagner", "1813-05-22", "nam", 1876, 1883, 1883),
    # Tháng 6
    ("alan_turing", "1912-06-23", "nam", 1943, 1952, 1954),
    ("george_orwell", "1903-06-25", "nam", 1949, 1950, 1950),
    ("adam_smith", "1723-06-05", "nam", 1776, 1790, 1790),
    ("blaise_pascal", "1623-06-19", "nam", 1656, 1662, 1662),
    ("james_maxwell", "1831-06-13", "nam", 1865, 1879, 1879),
    ("william_yeats", "1865-06-13", "nam", 1923, 1939, 1939),
    ("helen_keller", "1880-06-27", "nữ", 1903, 1968, 1968),
    ("jean_jacques_rousseau", "1712-06-28", "nam", 1762, 1778, 1778),
    # Tháng 7
    ("nikola_tesla", "1856-07-10", "nam", 1893, 1943, 1943),
    ("ernest_hemingway", "1899-07-21", "nam", 1954, 1961, 1961),
    ("frida_kahlo", "1907-07-06", "nữ", 1939, 1954, 1954),
    ("nelson_mandela", "1918-07-18", "nam", 1994, 1964, 2013),
    ("rembrandt", "1606-07-15", "nam", 1642, 1656, 1669),
    ("gustav_mahler", "1860-07-07", "nam", 1901, 1911, 1911),
    ("amelia_earhart", "1897-07-24", "nữ", 1932, 1937, 1937),
    ("simone_bolivar", "1783-07-24", "nam", 1821, 1830, 1830),
    # Tháng 8
    ("napoleon_bonaparte", "1769-08-15", "nam", 1804, 1815, 1821),
    ("johann_goethe", "1749-08-28", "nam", 1808, 1832, 1832),
    ("michael_faraday", "1791-09-22", "nam", 1831, 1867, 1867),
    ("erwin_schrodinger", "1887-08-12", "nam", 1926, 1961, 1961),
    ("claude_debussy", "1862-08-22", "nam", 1902, 1918, 1918),
    ("herman_melville", "1819-08-01", "nam", 1851, 1891, 1891),
    ("coco_chanel", "1883-08-19", "nữ", 1921, 1971, 1971),
    ("jorge_luis_borges", "1899-08-24", "nam", 1944, 1986, 1986),
    # Tháng 9
    ("leo_tolstoy", "1828-09-09", "nam", 1869, 1910, 1910),
    ("agatha_christie", "1890-09-15", "nữ", 1934, 1976, 1976),
    ("elizabeth_i", "1533-09-07", "nữ", 1588, 1603, 1603),
    ("t_s_eliot", "1888-09-26", "nam", 1948, 1965, 1965),
    ("enrico_fermi", "1901-09-29", "nam", 1938, 1954, 1954),
    ("fyodor_dostoevsky", "1821-11-11", "nam", 1866, 1849, 1881),
    ("john_coltrane", "1926-09-23", "nam", 1964, 1967, 1967),
    ("william_faulkner", "1897-09-25", "nam", 1949, 1962, 1962),
    # Tháng 10
    ("mahatma_gandhi", "1869-10-02", "nam", 1947, 1948, 1948),
    ("pablo_picasso", "1881-10-25", "nam", 1937, 1973, 1973),
    ("oscar_wilde", "1854-10-16", "nam", 1895, 1897, 1900),
    ("niels_bohr", "1885-10-07", "nam", 1922, 1962, 1962),
    ("alfred_nobel", "1833-10-21", "nam", 1867, 1896, 1896),
    ("friedrich_nietzsche", "1844-10-15", "nam", 1883, 1889, 1900),
    ("giuseppe_verdi", "1813-10-10", "nam", 1871, 1901, 1901),
    ("hannah_arendt", "1906-10-14", "nữ", 1951, 1975, 1975),
    ("john_keats", "1795-10-31", "nam", 1819, 1821, 1821),
    # Tháng 11
    ("marie_curie", "1867-11-07", "nữ", 1911, 1934, 1934),
    ("winston_churchill", "1874-11-30", "nam", 1940, 1965, 1965),
    ("mark_twain", "1835-11-30", "nam", 1884, 1910, 1910),
    ("claude_monet", "1840-11-14", "nam", 1899, 1926, 1926),
    ("charles_de_gaulle", "1890-11-22", "nam", 1958, 1969, 1970),
    ("robert_stevenson", "1850-11-13", "nam", 1886, 1894, 1894),
    ("indira_gandhi", "1917-11-19", "nữ", 1971, 1984, 1984),
    ("bruce_lee", "1940-11-27", "nam", 1973, 1973, 1973),
    # Tháng 12
    ("ludwig_beethoven", "1770-12-16", "nam", 1808, 1827, 1827),
    ("isaac_newton", "1643-01-04", "nam", 1687, 1727, 1727),
    ("louis_pasteur", "1822-12-27", "nam", 1885, 1895, 1895),
    ("emily_dickinson", "1830-12-10", "nữ", 1862, 1886, 1886),
    ("mao_zedong", "1893-12-26", "nam", 1949, 1976, 1976),
    ("frank_sinatra", "1915-12-12", "nam", 1955, 1998, 1998),
    ("rudyard_kipling", "1865-12-30", "nam", 1907, 1936, 1936),
    ("gustave_eiffel", "1832-12-15", "nam", 1889, 1923, 1923),
    ("ramanuja_srinivasa", "1887-12-22", "nam", 1918, 1920, 1920),
)

assert len(HISTORICAL_COHORT_100) == 100
assert len({r[0] for r in HISTORICAL_COHORT_100}) == 100
assert all(r[5] <= 2015 for r in HISTORICAL_COHORT_100)
