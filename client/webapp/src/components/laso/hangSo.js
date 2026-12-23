/** Hằng số vẽ lá số: vị trí mười hai chi trên lưới, màu ngũ hành, màu Tứ Hóa. */
// Branch index → (row, col) in 4×4 grid (clockwise from Tỵ at top-left).
export const BRANCH_TO_GRID = {
  5:  [0, 0],   // Tỵ
  6:  [0, 1],   // Ngọ
  7:  [0, 2],   // Mùi
  8:  [0, 3],   // Thân
  9:  [1, 3],   // Dậu
  10: [2, 3],   // Tuất
  11: [3, 3],   // Hợi
  0:  [3, 2],   // Tý
  1:  [3, 1],   // Sửu
  2:  [3, 0],   // Dần
  3:  [2, 0],   // Mão
  4:  [1, 0],   // Thìn
};

export const HOA_TAT = { "Lộc": "L", "Quyền": "Q", "Khoa": "Kh", "Kỵ": "Kỵ" };   // Khoa và Kỵ cùng chữ đầu
export const HOA_COLOR = Object.freeze({
  "Lộc":  "#5ab07a",
  "Quyền": "#e8c95a",
  "Khoa": "#5be5d3",
  "Kỵ":   "#d65a4a",
});

export const BRANCH_NAMES = ['Tý','Sửu','Dần','Mão','Thìn','Tỵ','Ngọ','Mùi','Thân','Dậu','Tuất','Hợi'];

// Ngũ hành của 12 địa chi
export const BRANCH_ELEMENT = ['Thủy','Thổ','Mộc','Mộc','Thổ','Hỏa','Hỏa','Thổ','Kim','Kim','Thổ','Thủy'];
export const ELEMENT_COLOR  = { 'Thủy':'#60a5fa','Mộc':'#4ade80','Hỏa':'#f87171','Kim':'#fbbf24','Thổ':'#d97706' };

// Ngũ hành chính tinh (dùng để tô màu tên sao)
export const CHINH_TINH_HANH = {
  'Tử Vi':'Thổ','Thiên Cơ':'Mộc','Thái Dương':'Hỏa','Vũ Khúc':'Kim','Thiên Đồng':'Thủy','Liêm Trinh':'Hỏa',
  'Thiên Phủ':'Thổ','Thái Âm':'Thủy','Tham Lang':'Mộc','Cự Môn':'Thủy','Thiên Tướng':'Thủy','Thiên Lương':'Thổ',
  'Thất Sát':'Kim','Phá Quân':'Thủy',
};

// Thiên Mã: năm chi → chi Thiên Mã
// Dần/Ngọ/Tuất→Thân(8), Thân/Tý/Thìn→Dần(2), Tỵ/Dậu/Sửu→Hợi(11), Hợi/Mão/Mùi→Tỵ(5)
export const THIEN_MA_MAP = { 2:8, 6:8, 10:8, 8:2, 0:2, 4:2, 5:11, 9:11, 1:11, 11:5, 3:5, 7:5 };
