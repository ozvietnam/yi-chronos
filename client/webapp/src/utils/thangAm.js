/**
 * Tháng âm ghi trên lá số Tử Vi.
 *
 * `lunar_month` là tháng dùng để AN SAO. Người sinh tháng nhuận thì sách quy về một tháng thường, nên phải ghi
 * cả tháng sinh thật, không thì khách thấy sai ngày sinh âm của mình.
 */
export function thangAmHienThi(laSo) {
  const nhuan = laSo?.thang_nhuan;
  if (!nhuan) return laSo?.lunar_month || "";
  return `${nhuan.thang} nhuận (an sao theo tháng ${nhuan.an_theo})`;
}
