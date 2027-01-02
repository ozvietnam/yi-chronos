<template>
  <div class="tu-vi-3layer-panel">
    <h2>🌌 Luận giải Tử Vi theo sách</h2>
    <p v-if="tenPhaiDangChon">Tứ Hóa theo bảng: <b>{{ tenPhaiDangChon }}</b></p>

    <div v-if="loading" class="loading">Đang luận giải lá số...</div>

    <div v-else-if="error" class="error">{{ error }}</div>

    <div v-else-if="result">
      <!-- Lớp 1: Chuyện về anh — bài luận mượt là MẶC ĐỊNH (tự chạy) -->
      <section class="lop-1">
        <h3>💬 Chuyện về {{ xung }}
          <button v-if="narrative" class="narrative-btn" :disabled="narrativeLoading" @click="loadNarrative">
            {{ narrativeLoading ? '⏳ Đang viết...' : '🔄 Viết lại' }}
          </button>
        </h3>
        <div v-if="narrativeLoading && !narrative" class="content narrative-loading">
          ✍️ Đang viết bài từ câu sách trong lá số của {{ xung }}… (thường nửa phút tới một phút)
        </div>
        <template v-else-if="narrative">
          <p v-if="narrativeErr" class="narrative-err" role="alert">{{ narrativeErr }}
            <button class="narrative-btn" :disabled="narrativeLoading" @click="loadNarrative">Thử lại</button></p>
          <div class="content narrative-text" v-html="renderMarkdown(narrative)"></div>
        </template>
        <template v-else>
          <p v-if="narrativeErr" class="narrative-err">{{ narrativeErr }}
            <button class="narrative-btn" :disabled="narrativeLoading" @click="loadNarrative">Thử lại</button></p>
          <div class="content" v-html="renderMarkdown(boTieuDe(result.lop_1_chuyen_ve_anh))"></div>
        </template>
        <small v-if="narrative" class="narrative-meta">✨ Bài do máy viết, dựa trên câu sách trong lá số này</small>
      </section>

      <!-- Phần đọc chính: 12 cung bằng lời thường (ADR-0017), không gọi AI -->
      <MuoiHaiCung :cung="result.muoi_hai_cung || []" :comfort="tuDongPhongChu" />

      <!-- Món chính: luận theo CHỦ ĐỀ ĐỜI SỐNG — bấm món nào nấu món đó -->
      <section class="mon-chinh">
        <h3>🍽️ Luận sâu theo chủ đề</h3>
        <p class="mc-hint">Chọn một mảng đời {{ xung }} muốn nghe kỹ — thầy sẽ luận riêng từng món.</p>
        <div class="mc-cards">
          <button v-for="m in chuDeList" :key="m.slug"
                  :class="['mc-card', { active: chuDeActive === m.slug }]"
                  :disabled="chuDeLoading"
                  @click="loadChuDe(m.slug)">
            <span class="mc-icon">{{ m.icon }}</span>
            <span class="mc-ten">{{ m.ten }}</span>
          </button>
        </div>
        <div v-if="chuDeLoading" class="content narrative-loading">
          ✍️ Đang luận món "{{ chuDeTen }}" từ kho sách... (20-40 giây)
        </div>
        <div v-else-if="chuDeText" class="content narrative-text mc-text" v-html="renderMarkdown(chuDeText)"></div>
        <p v-else-if="chuDeErr" class="narrative-err">{{ chuDeErr }}</p>
        <small v-if="chuDeText" class="narrative-meta">✨ Luận gộp các mảng liên quan — mệnh là động từ: cấu trúc này vận hành mạnh nhất khi {{ xung }} chủ động</small>

        <!-- Bài đọc DETERMINISTIC: Con cái (phương pháp nam-đẩu/bắc-đẩu cổ điển) -->
        <div v-if="tuTucReading" class="mc-det-card">
          <h5>🍼 Con cái — đọc theo sao cổ điển</h5>
          <ul>
            <li><b>Giới tính (xu hướng):</b> {{ tuTucReading.gioi_tinh_con.xu_huong }}<br>
              <small>{{ tuTucReading.gioi_tinh_con.ly_do }}</small></li>
            <li><b>Số con (xu hướng):</b> {{ tuTucReading.so_con.xu_huong }}<br>
              <small>{{ (tuTucReading.so_con.yeu_to || []).join('; ') }}</small></li>
            <li v-if="tuTucReading.phuc_con && tuTucReading.phuc_con.co"><b>Phúc con:</b> {{ tuTucReading.phuc_con.mo_ta }}</li>
          </ul>
          <p class="mc-det-caveat">⚖ {{ tuTucReading.caveat }}</p>
        </div>

        <!-- Bài đọc DETERMINISTIC: Tình duyên (đào hoa-cấu-trúc / độc thân / duyên xa) -->
        <div v-if="phuTheSignals" class="mc-det-card">
          <h5>💞 Tín hiệu tình duyên — đọc cấu trúc</h5>
          <ul>
            <li v-if="phuTheSignals.dao_hoa_field">
              <b>Trường đào hoa ({{ phuTheSignals.dao_hoa_field.muc }}):</b> {{ phuTheSignals.dao_hoa_field.mo_ta }}<br>
              <small>→ {{ phuTheSignals.dao_hoa_field.hanh_dong }}</small></li>
            <li><b>Duyên đến muộn / độc thân:</b> {{ phuTheSignals.doc_than_risk.muc }}
              <small v-if="(phuTheSignals.doc_than_risk.yeu_to || []).length">({{ phuTheSignals.doc_than_risk.yeu_to.join('; ') }})</small></li>
            <li v-if="phuTheSignals.duyen_xa"><b>Duyên xa:</b> {{ phuTheSignals.duyen_xa.mo_ta }}</li>
          </ul>
          <p class="mc-det-caveat">⚖ {{ phuTheSignals.caveat }}</p>
        </div>

        <!-- Sau khi nghe món tổng quan: 2 hành động đào sâu + soi mình -->
        <div v-if="chuDeText && !chuDeLoading" class="mc-actions">
          <button class="mc-deep-btn" :disabled="sauLoading" @click="loadChuDeSau(chuDeActive)">
            🔍 Đào sâu — 2 trụ kinh điển + trích nguồn
          </button>
          <button class="mc-quiz-btn" :disabled="giaViLoading" @click="loadGiaVi(chuDeActive)">
            💬 Soi mình — vài câu hỏi để thầy hiểu {{ xung }} hơn
          </button>
        </div>

        <!-- Món sâu: bài 2 trụ + bảng xuất xứ nguyên liệu -->
        <div v-if="sauLoading" class="content narrative-loading">📚 Đang mở kho sách 2 trụ, đối chiếu Trung Châu × Trần Đoàn... (15-20 giây)</div>
        <p v-else-if="sauErr" class="mc-sau-err">{{ sauErr }} <button class="mc-deep-btn" @click="loadChuDeSau(chuDeActive)">Thử lại</button></p>
        <div v-else-if="sauText" class="mc-sau">
          <div class="content narrative-text mc-text" v-html="renderMarkdown(sauText)"></div>
          <details v-if="sauNguyenLieu.length" class="mc-nguyenlieu">
            <summary>📜 Xuất xứ nguyên liệu ({{ sauNguyenLieu.length }} sao — sách & trang)</summary>
            <div v-for="(n, i) in sauNguyenLieu" :key="i" class="nl-row">
              <strong>{{ n.sao_vi }} @ {{ n.cung_vi }}</strong>
              <span :class="['nl-badge', n.hoi_tu ? 'hoi' : 'don']">{{ n.hoi_tu ? '🟢 2 trụ hội tụ' : '⚪ 1 trụ' }}</span>
              <ul><li v-for="(src, j) in n.nguon" :key="j">{{ src }}</li></ul>
            </div>
          </details>
        </div>

        <!-- Soi mình: câu hỏi gia vị → lưu phản hồi -->
        <div v-if="giaViLoading" class="content narrative-loading">💭 Đang chuẩn bị vài câu hỏi...</div>
        <p v-else-if="giaViErr" class="mc-sau-err" role="alert">{{ giaViErr }} <button class="mc-deep-btn" @click="loadGiaVi(chuDeActive)">Thử lại</button></p>
        <div v-else-if="giaViList.length" class="mc-quiz">
          <p class="quiz-hint">Trả lời giúp thầy biết đúng/sai để lần sau luận chuẩn hơn cho riêng {{ xung }}:</p>
          <div v-for="(q, i) in giaViList" :key="i" class="quiz-row" :class="{ done: feedbackSent[q.atom_id] }">
            <div class="quiz-q">{{ q.cau_hoi }}</div>
            <div v-if="!feedbackSent[q.atom_id]" class="quiz-opts">
              <button :disabled="!!sendingFeedback[q.atom_id]" @click="sendFeedback(q, 'dung')">Đúng</button>
              <button :disabled="!!sendingFeedback[q.atom_id]" @click="sendFeedback(q, 'chua')">Chưa rõ</button>
              <button :disabled="!!sendingFeedback[q.atom_id]" @click="sendFeedback(q, 'khong')">Không</button>
            </div>
            <div v-else class="quiz-thanks">✓ Cảm ơn {{ xung }}, đã ghi nhận</div>
          </div>
          <div class="quiz-tn">
            <textarea v-model="traiNghiem" placeholder="Anh muốn kể thêm trải nghiệm của mình? (công việc, biến cố, điều đang trăn trở...) — thầy sẽ nhớ để luận sát hơn" rows="2"></textarea>
            <button :disabled="!traiNghiem.trim() || sendingTraiNghiem" @click="sendTraiNghiem">Gửi</button>
          </div>
          <p v-if="feedbackNeedLogin" class="quiz-login">💡 Đăng nhập để thầy lưu phản hồi và nhớ {{ xung }} giữa các lần xem.</p>
          <p v-if="feedbackErr" class="quiz-err" role="alert">⚠ {{ feedbackErr }}</p>
        </div>
      </section>

      <!-- Góc nhìn phái Thiên Lương (đọc tuổi trước sao, Thái Tuế chủ đạo) -->
      <section v-if="thienLuong" class="thien-luong">
        <h3>🌿 Góc nhìn phái Thiên Lương <small>(đọc tuổi trước sao · Thái Tuế = chánh danh)</small></h3>
        <div class="tl-row"><b>Bậc tuổi:</b> bậc {{ thienLuong.bac_tuoi.bac }} — {{ thienLuong.bac_tuoi.quan_he }} ({{ thienLuong.bac_tuoi.can }}{{ thienLuong.bac_tuoi.chi }}): {{ thienLuong.bac_tuoi.y_nghia }}</div>
        <div class="tl-row"><b>Tư cách (vòng Thái Tuế):</b> Mệnh = <em>{{ thienLuong.tu_cach_menh.vong }}</em> · Thân = <em>{{ thienLuong.tu_cach_than.vong }}</em>
          <div class="tl-sub">{{ thienLuong.tu_cach_menh.mo_ta }}</div></div>
        <div class="tl-row"><b>Âm dương Mệnh:</b> {{ thienLuong.am_duong_menh.nhan_dinh }}</div>
        <div class="tl-row"><b>Đức bản mệnh:</b> {{ thienLuong.duc_ban_menh }}</div>
        <div v-if="thienLuong.dong_luc_doi_nguoi" class="tl-row"><b>Động lực đời:</b> {{ thienLuong.dong_luc_doi_nguoi }}</div>
        <small class="tl-note">{{ thienLuong.tong_chi }}</small>
      </section>

      <!-- Lớp 2: Vì sao -->
      <section class="lop-2">
        <h3>💡 Vì sao</h3>
        <div class="content" v-html="renderMarkdown(boTieuDe(result.lop_2_vi_sao))"></div>

        <!-- Paradigm warnings detail -->
        <div class="warnings">
          <h4>Ghi chú của máy về lá số này</h4>
          <div v-for="(w, i) in result.warnings" :key="i" :class="['warning', `severity-${w.severity}`]">
            <strong>{{ nhanGhiChu(w.type) }}:</strong> {{ w.msg }}
            <div v-if="w.citation" class="citation">📜 {{ w.citation }}</div>
          </div>
        </div>
      </section>

      <!-- Lớp 3: Sách cổ nói — DẪN CHỨNG, ẩn mặc định (atoms thô) -->
      <section class="lop-3">
        <h3>📚 Dẫn chứng từ sách cổ</h3>
        <p v-if="soCauDaBo" class="to-hop-hint">
          Máy chỉ giữ câu sách hợp với lá số này: đã bỏ {{ soCauDaBo }} câu nói về cấu hình sao mà lá này không có
          (khác vị trí, khác sao đi kèm, khác tuổi, khác nam nữ) hoặc nói theo năm / vận.
        </p>

        <!-- Điểm nổi bật toàn lá (engine quét — luôn hiện trước) -->
        <div v-if="highlights.length" class="hl-section">
          <h4>⭐ Điểm nổi bật nhất lá số</h4>
          <div v-for="(h, i) in highlights" :key="i" class="hl-row">
            <span class="hl-vitri">{{ h.vi_tri }}</span>
            <span class="hl-mota">{{ h.mo_ta }}</span>
          </div>
        </div>

        <!-- Định lý gốc đang vận hành (0-LLM, Zero-PII, mặc định đóng để giữ gọn) -->
        <details v-if="dinhLyVanHanh.length" class="dl-van-hanh" data-test="tu-vi-dinh-ly-van-hanh">
          <summary>🧭 Định lý gốc đang vận hành trên lá số này ({{ dinhLyVanHanh.length }})</summary>
          <div class="dl-vh-grid">
            <article v-for="dl in dinhLyVanHanh" :key="dl.id" class="dl-vh-card">
              <div class="dl-vh-kicker">{{ dl.mon || 'Tử Vi' }}</div>
              <h5>{{ dl.ten }}</h5>
              <p class="dl-vh-reason">{{ dl.ly_do_khop }}</p>
              <p v-if="dl.tom_tat_doi_thuong" class="dl-vh-summary">{{ dl.tom_tat_doi_thuong }}</p>
              <div class="dl-vh-imagery">
                <p v-if="dl.tuong_thien_nhien"><strong>Thiên nhiên:</strong> {{ dl.tuong_thien_nhien }}</p>
                <p v-if="dl.tuong_hien_dai_thuan"><strong>Đời sống thuận:</strong> {{ dl.tuong_hien_dai_thuan }}</p>
                <p v-if="dl.tuong_hien_dai_qua_tai"><strong>Khi quá tải:</strong> {{ dl.tuong_hien_dai_qua_tai }}</p>
                <p v-if="dl.khe_tinh_thuc"><strong>Tự soi:</strong> {{ dl.khe_tinh_thuc }}</p>
              </div>
            </article>
          </div>
        </details>

        <!-- Tóm tắt + tên cách cục (luôn hiện, súc tích) -->
        <div v-if="cachCucNamed.length" class="cc-summary">
          🏆 Cách cục trong lá số:
          <span v-for="cc in cachCucNamed.filter(c => !c.bi_pha)" :key="cc.slug" :class="['cc-chip', cc.loai]">{{ cc.ten }}</span>
        </div>

        <!-- Tứ Hóa năm sinh (trục động — luôn hiện) -->
        <div v-if="tuHoa.length" class="tu-hoa-bar">
          <span v-for="t in tuHoa" :key="t.hoa" :class="['tu-hoa-chip', t.hoa]">
            {{ formatStar(t.hoa) }}: {{ formatStar(t.star) }} ({{ formatFn(t.palace_fn) || formatPalace(t.palace_chi) }})
          </span>
        </div>

        <!-- Bộ phụ tinh theo cặp + thế (luôn hiện — Anh quan tâm) -->
        <div v-if="boPhuTinhList.length" class="bo-pt-section">
          <h4>✦ Bộ phụ tinh — xem theo CẶP + THẾ</h4>
          <p class="to-hop-hint">Phụ tinh không xem lẻ: ghép thành bộ (cặp sao) và xét thế với cung — đồng cung / giáp (kẹp) / hội chiếu / xung chiếu.</p>
          <div v-for="row in boPhuTinhList" :key="row.chi" class="bo-pt-cung">
            <strong>🏛 {{ formatPalace(row.chi) }}:</strong>
            <span v-for="b in row.bos" :key="b.slug" :class="['bo-pt-chip', b.loai]" :title="b.the_vi + (b.du_cap ? ' · đủ cặp' : ' · lẻ')">
              <img v-if="boPhuTinhImage(b)" :src="boPhuTinhImage(b)" :alt="`Ảnh ${b.ten}`" loading="lazy" />
              {{ b.ten }} <em>{{ b.the_vi }}</em>{{ b.du_cap ? '' : '*' }}
            </span>
          </div>
          <p class="bo-pt-note">* = bộ lẻ (chỉ 1 sao có thế). Màu: <span class="bo-pt-chip sat">sát</span> <span class="bo-pt-chip hung">hung</span> <span class="bo-pt-chip cat">cát</span> <span class="bo-pt-chip dao_hoa">đào hoa</span></p>
        </div>

        <button class="atoms-toggle" @click="showAtoms = !showAtoms">
          {{ showAtoms ? '▲ Thu gọn dẫn chứng' : `📖 Xem dẫn chứng chi tiết từ sách (${result.metadata.atoms_pulled} trích dẫn, ${result.metadata.schools_count} hệ phái)` }}
        </button>

        <div v-show="showAtoms">
        <div class="schools-legend">
          <span v-for="(name, code) in result.lop_3_sach_co.schools_summary" :key="code" class="school-tag">
            {{ name }}
          </span>
        </div>

        <!-- Đại vận hiện tại (BIẾN) -->
        <div v-if="daiVan" class="dai-van-section">
          <h4>🧭 Đại vận hiện tại — vận {{ daiVan.cycle_index }} (tuổi {{ daiVan.start_age }}–{{ daiVan.end_age }}), cung {{ formatPalace(daiVan.chi) }}</h4>
          <p class="to-hop-hint">Cung đại vận luận như Mệnh tạm 10 năm. {{ daiVan.citation }}</p>
          <p v-if="daiVan.vo_chinh_dieu" class="to-hop-hint">↪ Cung vận vô chính diệu — mượn sao đối cung: {{ (daiVan.stars || []).map(formatStar).join(', ') }}</p>
          <div v-for="(cv, star) in (daiVan.cross_views || {})" :key="'dv-' + star" class="star-block">
            <h5>⭐ {{ formatStar(star) }} (tọa cung vận)
              <span v-if="cv.mieu_ham" :class="['mh-badge', mhClass(cv.mieu_ham)]">{{ cv.mieu_ham }} tại cung vận</span>
              <span class="badge">{{ cv.total_atoms }} câu sách</span>
            </h5>
            <template v-for="(atoms, school) in cv.schools" :key="school">
            <div v-if="atoms && atoms.length > 0" class="school-view">
              <strong class="school-name">{{ result.lop_3_sach_co.schools_summary[school] }}:</strong>
              <ul>
                <li v-for="atom in atoms" :key="atom.atom_id" class="atom">
                  <div class="quote" v-html="quoteHtml(atom)"></div>
                  <div v-if="atom.viet_thuan" class="paraphrase" v-html="'→ ' + annotateTerms(atom.viet_thuan)"></div>
                  <div v-if="atom.cho_trong || atom.page_start" class="meta">📍 {{ atom.cho_trong || `trang ${atom.page_start}` }}</div>
                </li>
              </ul>
            </div>
            </template>
          </div>
          <details v-if="daiVan.loi_nang?.length" class="to-hop-hint">
            <summary>{{ daiVan.loi_nang.length }} lời xưa nói nặng về hạn này, để riêng</summary>
            <p>Lời sách cổ về một thế sao, không phải điều sẽ xảy ra.</p>
            <blockquote v-for="k in daiVan.loi_nang" :key="k.atom_id">{{ k.nguyen_van }} <small>({{ formatStar(k.sao) }}, {{ k.sach || 'Toàn Thư' }}<span v-if="k.cho_trong"> {{ k.cho_trong }}</span>)</small></blockquote>
          </details>
        </div>

        <!-- Cách cục có tên riêng — máy match điều kiện chính xác -->
        <div v-if="cachCucNamed.length" class="cc-named-section">
          <h4>🏆 Cách cục có tên trong lá số</h4>
          <div v-for="cc in cachCucNamed" :key="cc.slug" class="cc-named-block">
            <h5>
              <span :class="['cc-loai', cc.loai]">{{ cc.loai === 'cat' ? 'thuận' : cc.loai === 'hung' ? 'cần giữ' : 'hai mặt' }}</span>
              {{ cc.ten }}
              <span v-if="cc.total_atoms" class="badge">{{ cc.total_atoms }} câu sách</span>
              <span v-if="cc.do_hiem" class="badge">{{ cc.do_hiem }}</span>
            </h5>
            <p class="cc-dieu-kien">{{ cc.loi_doc || cc.dieu_kien }}</p>
            <p v-if="cc.di_biet" class="cc-dieu-kien">Sách khác nói: {{ cc.di_biet }}</p>
            <div v-if="cc.nguon" class="meta">📍 {{ cc.nguon }}</div>
            <template v-for="(atoms, school) in cc.schools" :key="school">
            <div v-if="atoms && atoms.length > 0" class="school-view">
              <strong class="school-name">{{ result.lop_3_sach_co.schools_summary[school] }}:</strong>
              <ul>
                <li v-for="atom in atoms" :key="atom.atom_id" class="atom">
                  <div class="quote" v-html="quoteHtml(atom)"></div>
                  <div v-if="atom.viet_thuan" class="paraphrase" v-html="'→ ' + annotateTerms(atom.viet_thuan)"></div>
                  <div v-if="atom.cho_trong || atom.page_start" class="meta">📍 {{ atom.cho_trong || `trang ${atom.page_start}` }}</div>
                </li>
              </ul>
            </div>
            </template>
          </div>
        </div>

        <!-- Tổ hợp cung: tam phương tứ chính / giáp / mượn sao (chống "luận máy móc" — Trung Châu) -->
        <div v-if="toHopList.length" class="to-hop-section">
          <h4>🔗 Tổ hợp cung — tam phương tứ chính · giáp · mượn sao</h4>
          <p class="to-hop-hint">Trung Châu dạy: chỉ xét 1 cung đơn lẻ = "luận đoán máy móc". Phần này gom sao hội chiếu từ tam hợp + xung chiếu rồi đối chiếu sách.</p>
          <div v-for="th in toHopList" :key="th.cung" class="to-hop-block">
            <h5>🏛 Cung {{ formatPalace(th.cung) }}
              <span class="badge">{{ th.total_atoms }} câu về tổ hợp sao</span>
            </h5>
            <div class="to-hop-meta">
              Tứ chính: {{ th.to_hop.tu_chinh.tu_chinh.map(formatPalace).join(' · ') }}
              — hội chiếu: {{ th.to_hop.hoi_chieu_stars.map(formatStar).join(', ') }}
              <template v-if="th.to_hop.muon_sao.vo_chinh_dieu && th.to_hop.muon_sao.borrowed_from">
                <br>↪ Vô chính diệu — mượn sao từ {{ formatPalace(th.to_hop.muon_sao.borrowed_from) }}:
                {{ th.to_hop.muon_sao.stars.map(formatStar).join(', ') }}
              </template>
              <template v-if="th.to_hop.giap.thien_tuong_note">
                <br>⚠ {{ th.to_hop.giap.thien_tuong_note }}
              </template>
            </div>
            <template v-for="(atoms, school) in th.schools" :key="school">
            <div v-if="atoms && atoms.length > 0" class="school-view">
              <strong class="school-name">{{ result.lop_3_sach_co.schools_summary[school] }}:</strong>
              <ul>
                <li v-for="atom in atoms" :key="atom.atom_id" class="atom">
                  <span v-for="rel in (atom.relations || [])" :key="rel" class="rel-tag">{{ formatRelation(rel) }}</span>
                  <div class="quote" v-html="quoteHtml(atom)"></div>
                  <div v-if="atom.viet_thuan" class="paraphrase" v-html="'→ ' + annotateTerms(atom.viet_thuan)"></div>
                  <div v-if="atom.cho_trong || atom.page_start" class="meta">📍 {{ atom.cho_trong || `trang ${atom.page_start}` }}</div>
                </li>
              </ul>
            </div>
            </template>
          </div>
        </div>

        <div v-for="(palace_data, palace) in result.lop_3_sach_co.per_palace" :key="palace" class="palace-block">
          <h4>🏛 {{ tenMucCung(palace) }}</h4>
          <div v-for="(cv, star) in palace_data.cross_views" :key="star" class="star-block">
            <h5>⭐ {{ formatStar(star) }}
              <span v-if="cv.mieu_ham" :class="['mh-badge', mhClass(cv.mieu_ham)]">{{ cv.mieu_ham }}</span>
              <span class="badge">{{ cv.total_atoms }} câu sách</span>
            </h5>
            <p v-if="daBo(cv)" class="to-hop-hint">Đã bỏ {{ daBo(cv) }} câu không hợp lá này.</p>
            <template v-for="(atoms, school) in cv.schools" :key="school">
            <div v-if="atoms && atoms.length > 0" class="school-view">
              <strong class="school-name">{{ result.lop_3_sach_co.schools_summary[school] }}:</strong>
              <ul>
                <li v-for="atom in atoms" :key="atom.atom_id" :class="['atom', { 'atom-lech': atom.dieu_kien_khop === false }]">
                  <div v-if="atom.khop_la === 'rieng'" class="rieng-la">Câu này nói đúng cấu hình sao của lá số này</div>
                  <div v-if="atom.khop_ghi_chu" class="dieu-kien-note">Máy chưa chắc câu này hợp lá: {{ atom.khop_ghi_chu }}</div>
                  <div v-if="atom.dieu_kien_note" class="dieu-kien-note">⚠ {{ atom.dieu_kien_note }}</div>
                  <div class="quote" v-html="quoteHtml(atom)"></div>
                  <div v-if="atom.viet_thuan" class="paraphrase" v-html="'→ ' + annotateTerms(atom.viet_thuan)"></div>
                  <div v-if="atom.cho_trong || atom.page_start" class="meta">📍 {{ atom.cho_trong || `trang ${atom.page_start}` }}</div>
                </li>
              </ul>
            </div>
            </template>
          </div>

          <!-- Phụ tinh / sát tinh / Tứ Hóa cùng cung -->
          <div v-for="(cv, star) in (palace_data.phu_tinh_views || {})" :key="'pt-' + star" class="star-block phu-tinh-block">
            <h5>✦ {{ formatStar(star) }} <span class="badge badge-phu">{{ cv.total_atoms }} câu sách</span></h5>
            <template v-for="(atoms, school) in cv.schools" :key="school">
            <div v-if="atoms && atoms.length > 0" class="school-view">
              <strong class="school-name">{{ result.lop_3_sach_co.schools_summary[school] }}:</strong>
              <ul>
                <li v-for="atom in atoms" :key="atom.atom_id" class="atom">
                  <div class="quote" v-html="quoteHtml(atom)"></div>
                  <div v-if="atom.viet_thuan" class="paraphrase" v-html="'→ ' + annotateTerms(atom.viet_thuan)"></div>
                  <div v-if="atom.cho_trong || atom.page_start" class="meta">📍 {{ atom.cho_trong || `trang ${atom.page_start}` }}</div>
                </li>
              </ul>
            </div>
            </template>
          </div>
        </div>
        </div><!-- /v-show showAtoms -->
      </section>

      <!-- Chân dung xuyên suốt 4 cặp trục đời sống (mặc định đóng — decisions/0053, 0054) -->
      <CapTrucPanel :birth-datetime-local="birthDatetimeLocal" :timezone="timezone" :gender="gender" :birth-province="selectedProvince" :comfort="tuDongPhongChu" />

      <!-- Kiểm chứng toàn cục chống Đoạn kiến (0-LLM, mặc định đóng — Đợt 343) -->
      <HolisticTuViPanel :birth-datetime-local="birthDatetimeLocal" :timezone="timezone" :gender="gender" :comfort="tuDongPhongChu" @province-change="selectedProvince = $event" />

      <!-- 6 quy luật gốc (5 tầng đời thường, mặc định đóng — decisions/0052) -->
      <DinhLyGocPanel :comfort="tuDongPhongChu" />

      <!-- Metadata footer -->
      <footer class="metadata">
        <p>📊 {{ result.metadata.atoms_pulled }} câu sách, từ {{ result.metadata.schools_count }} hệ phái</p>
      </footer>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { renderMarkdown, escapeHtml } from '../utils/tuviMarkdown.js'  // XSS-safe (escape-first)
import MuoiHaiCung from './MuoiHaiCung.vue'
import DinhLyGocPanel from './DinhLyGocPanel.vue'
import CapTrucPanel from './CapTrucPanel.vue'
import HolisticTuViPanel from './HolisticTuViPanel.vue'
import { kemTuHoaPhai, phaiTuHoa, tenPhaiDangChon } from '../composables/useTuHoaPhai.js'
import { resolveLifeStage } from '../composables/useLifeStageGenderLens.js'
import { kemMui, muiCua } from '../lib/dongHo.js'

const props = defineProps({
  // "1990-05-15T10:30"; bỏ trống thì báo chưa có ngày giờ sinh
  birthDatetimeLocal: { type: String, default: null },
  timezone: { type: String, default: 'Asia/Ho_Chi_Minh' },
  gender: { type: String, default: 'nam' },
})

const tuDongPhongChu = computed(() => Boolean(resolveLifeStage({ birthDatetimeLocal: props.birthDatetimeLocal })?.autoLargeFont))

const loading = ref(true)
const error = ref(null)
const result = ref(null)
const selectedProvince = ref('')
const narrative = ref(null)
const narrativeLoading = ref(false)
const narrativeErr = ref('')  // máy viết hỏng thì nói ra, đừng im lặng
const chuDeErr = ref('')
const showAtoms = ref(false)  // dẫn chứng thô ẩn mặc định — atoms là hậu trường

// Góc nhìn Thiên Lương (lazy theo lá số)
const thienLuong = ref(null)
async function loadThienLuong() {
  const cuaLuot = luot
  if (!props.birthDatetimeLocal) return
  try {
    const r = await fetch('/api/tu-vi/thien-luong', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(kemMui({
        birth: props.birthDatetimeLocal,
        gender: props.gender,
        ...(props.timezone && props.timezone !== 'Asia/Ho_Chi_Minh' ? { timezone: props.timezone } : {}),
      })),
    })
    if (!r.ok) return
    const d = await r.json().catch(() => null)
    if (cuaLuot !== luot) return
    if (d && typeof d === 'object' && !Array.isArray(d) && d.bac_tuoi) thienLuong.value = d   // trả lời lỗi mà gán vào thì cả trang ngừng vẽ
  } catch { /* để trống nếu lỗi */ }
}

// Món chính theo chủ đề
const chuDeList = ref([])
const chuDeActive = ref(null)
const chuDeText = ref(null)
const chuDeTen = ref('')
const chuDeLoading = ref(false)
const tuTucReading = ref(null)    // bài đọc Con Cái deterministic (Gia đạo)
const phuTheSignals = ref(null)   // tín hiệu Tình Duyên deterministic
const chuDeCache = {}  // slug → {narrative, tuTuc, phuThe} đã luận (đỡ gọi lại trong phiên)

async function loadChuDeList() {
  try {
    const res = await fetch('/api/tu-vi/3-layer/chu-de')
    if (!res.ok) return
    const data = await res.json().catch(() => null)
    if (!data || typeof data !== 'object' || Array.isArray(data)) return
    chuDeList.value = Array.isArray(data.chu_de) ? data.chu_de : []
  } catch { /* để trống nếu lỗi */ }
}

// Món sâu 2 trụ + xuất xứ
const sauText = ref(null)
const sauErr = ref('')
const sauNguyenLieu = ref([])
const sauLoading = ref(false)
const sauCache = {}
// Gia vị: câu hỏi soi mình + phản hồi
const giaViList = ref([])
const giaViLoading = ref(false)
const giaViErr = ref('')
const giaViCache = {}
const feedbackSent = ref({})
const sendingFeedback = ref({})
const sendingTraiNghiem = ref(false)
const feedbackNeedLogin = ref(false)
const feedbackErr = ref('')
const traiNghiem = ref('')

// Mỗi lần đổi lá số là một lượt mới. Câu trả lời về trễ của lượt trước bị bỏ, không rơi vào trang của người sau.
let luot = 0
let sauSeq = 0
let giaViSeq = 0
let chuDeSeq = 0

function _birthBody(extra) {
  return JSON.stringify(kemTuHoaPhai(kemMui({
    birth_datetime_local: props.birthDatetimeLocal,
    timezone: props.timezone, gender: props.gender, ...extra,
  })))
}

async function loadChuDeSau(slug) {
  if (!props.birthDatetimeLocal || !slug) return
  const cuaLuot = luot, seq = ++sauSeq
  const conXem = () => cuaLuot === luot && chuDeActive.value === slug && seq === sauSeq   // còn đúng người, đúng chủ đề, đúng lượt bấm
  if (sauCache[slug]) { sauErr.value = ''; sauLoading.value = false; sauText.value = sauCache[slug].t; sauNguyenLieu.value = sauCache[slug].n; return }
  sauLoading.value = true; sauText.value = null; sauNguyenLieu.value = []; sauErr.value = ''
  try {
    const res = await fetch('/api/tu-vi/3-layer/chu-de-sau', {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: _birthBody({ chu_de: slug }),
    })
    const data = await res.json().catch(() => null)
    if (!conXem()) return
    if (!res.ok) {
      sauErr.value = data?.error || `Chưa luận sâu được lúc này (HTTP ${res.status}).`
      return
    }
    if (data?.narrative) {
      sauText.value = data.narrative; sauNguyenLieu.value = data.nguyen_lieu || []
      sauCache[slug] = { t: data.narrative, n: sauNguyenLieu.value }
    } else {
      sauErr.value = data?.error || 'Chưa luận sâu được, anh/chị thử lại sau giây lát.'
    }
  } catch { if (conXem()) sauErr.value = 'Lỗi kết nối, thử lại.' } finally { if (conXem()) sauLoading.value = false }
}

async function loadGiaVi(slug) {
  if (!props.birthDatetimeLocal || !slug) return
  const cuaLuot = luot, seq = ++giaViSeq
  const conXem = () => cuaLuot === luot && chuDeActive.value === slug && seq === giaViSeq   // còn đúng người, đúng chủ đề, đúng lượt bấm
  if (giaViCache[slug]) { giaViErr.value = ''; giaViLoading.value = false; giaViList.value = giaViCache[slug]; return }
  giaViLoading.value = true; giaViList.value = []; giaViErr.value = ''
  try {
    const res = await fetch('/api/tu-vi/3-layer/gia-vi', {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: _birthBody({ chu_de: slug }),
    })
    if (!conXem()) return
    if (!res.ok) { giaViErr.value = `Chưa tải được câu hỏi soi mình (HTTP ${res.status}).`; return }
    const data = await res.json().catch(() => null)
    if (!conXem()) return
    if (!data || typeof data !== 'object' || Array.isArray(data) || !Array.isArray(data.cau_hoi)) {
      giaViErr.value = 'Dữ liệu câu hỏi soi mình không hợp lệ.'
      return
    }
    giaViList.value = data.cau_hoi; giaViCache[slug] = giaViList.value
  } catch { if (conXem()) giaViErr.value = 'Lỗi kết nối khi tải câu hỏi soi mình, thử lại.' } finally { if (conXem()) giaViLoading.value = false }
}

async function sendFeedback(q, answer) {
  if (sendingFeedback.value[q.atom_id]) return
  const cuaLuot = luot, slug = chuDeActive.value, seq = chuDeSeq
  const conXem = () => cuaLuot === luot && chuDeActive.value === slug && seq === chuDeSeq
  feedbackErr.value = ''
  sendingFeedback.value = { ...sendingFeedback.value, [q.atom_id]: true }
  try {
    const res = await fetch('/api/tu-vi/3-layer/feedback', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ chu_de: slug, atom_id: q.atom_id, sao: q.sao_vi, cau_hoi: q.cau_hoi, answer }),
    })
    if (!conXem()) return
    if (res.status === 401) { feedbackNeedLogin.value = true; return }
    if (!res.ok) { feedbackErr.value = 'Chưa lưu được phản hồi, anh/chị thử lại sau ít phút.'; return }
    feedbackSent.value = { ...feedbackSent.value, [q.atom_id]: answer }
  } catch {
    if (conXem()) feedbackErr.value = 'Chưa lưu được phản hồi, anh/chị thử lại sau ít phút.'
  } finally {
    if (conXem()) {
      const next = { ...sendingFeedback.value }
      delete next[q.atom_id]
      sendingFeedback.value = next
    }
  }
}

async function sendTraiNghiem() {
  const text = traiNghiem.value.trim()
  if (!text || sendingTraiNghiem.value) return
  const cuaLuot = luot, slug = chuDeActive.value, seq = chuDeSeq
  const conXem = () => cuaLuot === luot && chuDeActive.value === slug && seq === chuDeSeq
  feedbackErr.value = ''
  sendingTraiNghiem.value = true
  try {
    const res = await fetch('/api/tu-vi/3-layer/feedback', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ chu_de: slug, free_text: text }),
    })
    if (!conXem()) return
    if (res.status === 401) { feedbackNeedLogin.value = true; return }
    if (!res.ok) { feedbackErr.value = 'Chưa gửi được trải nghiệm, anh/chị thử lại sau ít phút.'; return }
    if (traiNghiem.value.trim() === text) traiNghiem.value = ''
  } catch {
    if (conXem()) feedbackErr.value = 'Chưa gửi được trải nghiệm, anh/chị thử lại sau ít phút.'
  } finally {
    if (conXem()) sendingTraiNghiem.value = false
  }
}

async function loadChuDe(slug) {
  const cuaLuot = luot, conXem = () => cuaLuot === luot && chuDeActive.value === slug   // còn đúng người, đúng chủ đề
  if (!props.birthDatetimeLocal) return
  chuDeActive.value = slug
  sauSeq += 1; giaViSeq += 1; chuDeSeq += 1
  chuDeErr.value = ''
  const m = chuDeList.value.find(x => x.slug === slug)
  chuDeTen.value = m ? m.ten : ''
  // reset món sâu + gia vị khi đổi món
  sauText.value = null; sauNguyenLieu.value = []; giaViList.value = []
  sauErr.value = ''; giaViErr.value = ''; sauLoading.value = false; giaViLoading.value = false; chuDeLoading.value = false
  feedbackSent.value = {}; sendingFeedback.value = {}; sendingTraiNghiem.value = false
  feedbackNeedLogin.value = false; feedbackErr.value = ''; traiNghiem.value = ''
  tuTucReading.value = null; phuTheSignals.value = null
  if (chuDeCache[slug]) {
    const c = chuDeCache[slug]
    chuDeText.value = c.narrative; tuTucReading.value = c.tuTuc; phuTheSignals.value = c.phuThe
    return
  }
  chuDeLoading.value = true; chuDeErr.value = ''
  chuDeText.value = null
  try {
    const res = await fetch('/api/tu-vi/3-layer/chu-de', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: _birthBody({ chu_de: slug }),
    })
    const data = await res.json().catch(() => null)
    if (!conXem()) return
    if (!res.ok) {
      chuDeErr.value = 'Bài viết riêng cho mục này chưa soạn được lúc này, anh/chị bấm lại sau ít phút.'
      return
    }
    // Bài đọc deterministic hiện độc lập với narrative LLM (kể cả khi LLM lỗi/rate-limit).
    tuTucReading.value = data?.tu_tuc_reading || null
    phuTheSignals.value = data?.phu_the_signals || null
    if (data?.narrative) chuDeText.value = data.narrative
    else chuDeErr.value = 'Bài viết riêng cho mục này chưa soạn được lúc này, anh/chị bấm lại sau ít phút.'
    if (data?.narrative) {  // chỉ nhớ khi có bài, để bấm lại còn viết lại được
      chuDeCache[slug] = { narrative: data.narrative || null, tuTuc: tuTucReading.value, phuThe: phuTheSignals.value }
    }
  } catch { if (conXem()) chuDeErr.value = 'Bài viết riêng cho mục này chưa soạn được lúc này, anh/chị bấm lại sau ít phút.' } finally {
    if (conXem()) chuDeLoading.value = false
  }
}

async function loadNarrative() {
  const cuaLuot = luot
  if (!props.birthDatetimeLocal) return
  const daCoBai = !!narrative.value
  const errMsg = daCoBai
    ? 'Chưa viết lại được bài mới lúc này. Dưới đây là bài cũ.'
    : 'Bài viết riêng chưa soạn được lúc này. Dưới đây là phần đọc lá số cơ bản.'
  narrativeLoading.value = true; narrativeErr.value = ''
  try {
    const res = await fetch('/api/tu-vi/3-layer/narrative', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: _birthBody({ force: daCoBai }),  // đã có → user bấm lại = viết lại
    })
    const data = await res.json().catch(() => null)
    if (cuaLuot !== luot) return
    if (!res.ok || !data?.narrative) {
      narrativeErr.value = errMsg
      return
    }
    narrative.value = data.narrative
  } catch { if (cuaLuot === luot) narrativeErr.value = errMsg } finally {
    if (cuaLuot === luot) narrativeLoading.value = false
  }
}

const PALACE_NAMES = {
  ty: 'Tý', suu: 'Sửu', dan: 'Dần', mao: 'Mão', thin: 'Thìn', ti: 'Tỵ',
  ngo: 'Ngọ', mui: 'Mùi', than: 'Thân', dau: 'Dậu', tuat: 'Tuất', hoi: 'Hợi',
}

const STAR_NAMES = {
  tu_vi: 'Tử Vi', thien_co: 'Thiên Cơ', thai_duong: 'Thái Dương',
  vu_khuc: 'Vũ Khúc', thien_dong: 'Thiên Đồng', liem_trinh: 'Liêm Trinh',
  thien_phu: 'Thiên Phủ', thai_am: 'Thái Âm', tham_lang: 'Tham Lang',
  cu_mon: 'Cự Môn', thien_tuong: 'Thiên Tướng', thien_luong: 'Thiên Lương',
  that_sat: 'Thất Sát', pha_quan: 'Phá Quân',
  // Phụ tinh + sát tinh + Tứ Hóa
  ta_phu: 'Tả Phụ', huu_bat: 'Hữu Bật', van_xuong: 'Văn Xương', van_khuc: 'Văn Khúc',
  thien_khoi: 'Thiên Khôi', thien_viet: 'Thiên Việt',
  kinh_duong: 'Kình Dương', da_la: 'Đà La', hoa_tinh: 'Hỏa Tinh', linh_tinh: 'Linh Tinh',
  dia_khong: 'Địa Không', dia_kiep: 'Địa Kiếp', loc_ton: 'Lộc Tồn',
  hoa_loc: 'Hóa Lộc', hoa_quyen: 'Hóa Quyền', hoa_khoa: 'Hóa Khoa', hoa_ky: 'Hóa Kỵ',
}

const FN_NAMES = {
  menh: 'Mệnh', huynh_de: 'Huynh Đệ', phu_the: 'Phu Thê', tu_tuc: 'Tử Tức',
  tai_bach: 'Tài Bạch', tat_ach: 'Tật Ách', thien_di: 'Thiên Di', no_boc: 'Cộng sự',
  quan_loc: 'Quan Lộc', dien_trach: 'Điền Trạch', phuc_duc: 'Phúc Đức', phu_mau: 'Phụ Mẫu',
}

function formatFn(f) {
  return f ? (FN_NAMES[f] || f) : null
}

const tuHoa = computed(() => result.value?.la_so_input?.tu_hoa || [])
const cachCucNamed = computed(() => result.value?.lop_3_sach_co?.cach_cuc_named || [])
const highlights = computed(() => result.value?.highlights || [])
const dinhLyVanHanh = computed(() => Array.isArray(result.value?.dinh_ly_van_hanh) ? result.value.dinh_ly_van_hanh : [])
// Bộ phụ tinh: chỉ hiện cung có bộ ĐÁNG KỂ (đủ cặp, hoặc sát/hung)
const boPhuTinhList = computed(() => {
  const all = result.value?.lop_3_sach_co?.bo_phu_tinh_per_palace || {}
  const rows = []
  for (const [chi, bos] of Object.entries(all)) {
    const keep = (bos || []).filter(b => b.du_cap || b.loai === 'sat' || b.loai === 'hung')
    if (keep.length) rows.push({ chi, bos: keep })
  }
  return rows
})
const daiVan = computed(() => result.value?.lop_3_sach_co?.dai_van_hien_tai || null)

const BO_PHU_TINH_ART = {
  'kinh_da:giap': '/oracle-cards/tu-vi/web_ready/170-kinh-da-giap-cung.webp',
  'ta_huu:hoi_chieu': '/oracle-cards/tu-vi/web_ready/171-ta-huu-hoi-chieu.webp',
  'xuong_khuc:dong_cung': '/oracle-cards/tu-vi/web_ready/172-xuong-khuc-dong-cung.webp',
  'khong_kiep:xung_chieu': '/oracle-cards/tu-vi/web_ready/173-khong-kiep-xung-chieu.webp',
  'loc_ma:dong_cung': '/oracle-cards/tu-vi/web_ready/174-loc-ma-dong-hoi.webp',
  'loc_ma:hoi_chieu': '/oracle-cards/tu-vi/web_ready/174-loc-ma-dong-hoi.webp',
  'hoa_linh:dong_cung': '/oracle-cards/tu-vi/web_ready/175-hoa-linh-kich-phat.webp',
  'hoa_linh:giap': '/oracle-cards/tu-vi/web_ready/175-hoa-linh-kich-phat.webp',
  'hoa_linh:xung_chieu': '/oracle-cards/tu-vi/web_ready/175-hoa-linh-kich-phat.webp',
  'hoa_linh:hoi_chieu': '/oracle-cards/tu-vi/web_ready/175-hoa-linh-kich-phat.webp',
}

function boPhuTinhImage(b) {
  return BO_PHU_TINH_ART[`${b?.slug}:${b?.the}`] || null
}

// Khách nữ từng thấy "Chuyện về anh" nằm ngay trên "Chuyện về chị"
const xung = computed(() => (['nữ', 'nu', 'f'].includes(String(props.gender).toLowerCase()) ? 'chị' : 'anh'))
const boTieuDe = (md) => String(md || '').replace(/^\s*##? [^\n]*\n/, '')   // đầu đề đã có ở khung ngoài

// Dẫn chứng có hai loại: câu nói theo cung (Mệnh, Tài Bạch…) và câu nói theo vị trí (Tý, Sửu…)
function tenMucCung(p) {
  const chiCua = result.value?.la_so_input?.fn_to_chi || {}
  if (FN_NAMES[p]) return `Cung ${FN_NAMES[p]}${chiCua[p] ? ` (ở ${formatPalace(chiCua[p])})` : ''}`
  const fn = Object.keys(chiCua).find((k) => chiCua[k] === p)
  return `Các sao khi đứng ở ${formatPalace(p)}${fn ? ` (cung ${FN_NAMES[fn] || fn})` : ''}`
}

function formatPalace(p) {
  return PALACE_NAMES[p] || p
}

function formatStar(s) {
  return STAR_NAMES[s] || s
}

const RELATION_NAMES = {
  tam_phuong: 'Tam phương tứ chính', tam_hop: 'Tam hợp', hoi_chieu: 'Hội chiếu',
  xung_chieu: 'Xung chiếu', giap: 'Giáp cung', muon_sao: 'Mượn sao',
}

function formatRelation(r) {
  return RELATION_NAMES[r] || r
}

// Tên thường gọi của các ghi chú máy (trước đây hiện mã máy "[nhan_cung]").
const NHAN_GHI_CHU = {
  bac_tuoi: 'Bậc tuổi (cách xếp của cụ Thiên Lương)',
  tam_hop_loc: 'Lộc Tồn theo tuổi',
  ba_vong: 'Ba vòng sao lớn',
  nhan_cung: 'Nhàn cung',
}
function nhanGhiChu(loai) {
  return NHAN_GHI_CHU[loai] || 'Ghi chú'
}
// ADR-0010: số câu máy đã bỏ dưới một sao vì không hợp lá / nói theo năm-vận.
function daBo(cv) {
  const d = cv?.da_loc
  return d ? (d.khong_khop || 0) + (d.tuy_van || 0) : 0
}
const soCauDaBo = computed(() => {
  const m = result.value?.metadata || {}
  return (m.cau_bo_khong_khop || 0) + (m.cau_bo_theo_van || 0) + (m.cau_to_hop_bo || 0)
})

function mhClass(level) {
  if (!level) return ''
  if (level.includes('miếu') || level.includes('vượng') || level.includes('đắc')) return 'mh-good'
  if (level.includes('hãm') || level.includes('lạc')) return 'mh-bad'
  return 'mh-mid'
}

// Tổ hợp cung — chỉ lấy cung có atoms, ưu tiên Mệnh/Thân trước
const toHopList = computed(() => {
  const all = result.value?.lop_3_sach_co?.to_hop_per_palace || {}
  return Object.values(all).filter(v => v.total_atoms > 0)
})

// ── Wiki glossary tooltip (Hán-Việt) ──────────────────────────────
const glossaryTerms = ref({})  // term → note

async function loadGlossary() {
  try {
    // Full glossary từ wiki concept_index (787+ concepts) — wiki = glossary layer
    const res = await fetch('/api/yi-wiki/glossary/tu-vi-full')
    if (!res.ok) return
    const data = await res.json().catch(() => null)
    if (!data || typeof data !== 'object' || Array.isArray(data)) return
    const terms = data.terms && typeof data.terms === 'object' && !Array.isArray(data.terms) ? data.terms : {}
    const flat = {}
    for (const [term, info] of Object.entries(terms)) {
      if (info?.note) {
        flat[term] = info.note
        for (const alias of (Array.isArray(info.aliases) ? info.aliases.filter((a) => typeof a === 'string' && a) : [])) flat[alias] = info.note
      }
    }
    glossaryTerms.value = flat
    _termRegex = null
  } catch { /* glossary optional — bỏ qua nếu lỗi */ }
}

let _termRegex = null  // cached alternation regex — rebuild khi glossary đổi

function buildTermRegex() {
  const terms = Object.keys(glossaryTerms.value)
  if (!terms.length) return null
  // Sort dài trước để match "Tuần Không Vong" trước "Tuần"; 1 regex gộp = 1 pass/text
  terms.sort((a, b) => b.length - a.length)
  const escaped = terms.map(t => t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'))
  return new RegExp(`(${escaped.join('|')})`, 'g')
}

// ADR-0004 ghim nguồn: chỉ đặt trong ngoặc kép khi máy đã ghim được câu trích vào
// nguyên văn nguồn (hiện chữ cắt từ nguồn); câu không ghim được hiện nhãn "Diễn giải".
function quoteHtml(atom) {
  if (atom.la_loi_sach === false) {
    return '<span class="dien-giai-tag">Diễn giải</span> ' + annotateTerms(atom.source_quote)
  }
  const text = atom.la_loi_sach ? (atom.nguyen_van || atom.source_quote) : atom.source_quote
  return '&quot;' + annotateTerms(text) + '&quot;'
}

function annotateTerms(text) {
  const html = escapeHtml(text)
  if (!_termRegex) _termRegex = buildTermRegex()
  if (!_termRegex) return html
  return html.replace(_termRegex, (m) => {
    const note = escapeHtml(glossaryTerms.value[m] || '')
    return note ? `<span class="hv-term" title="${note}">${m}</span>` : m
  })
}

async function load() {
  const cuaLuot = ++luot
  result.value = null
  narrative.value = null  // reset khi đổi lá số
  // Reset món chính khi đổi lá số (cache theo phiên giữ riêng, nhưng UI về trạng thái chọn)
  chuDeActive.value = null; chuDeText.value = null; narrativeErr.value = ''; chuDeErr.value = ''; sauErr.value = ''
  // Quên hết bài của lá trước: bài đào sâu và câu gia vị từng ở lại, người sau thấy bài của người trước.
  for (const nho of [chuDeCache, sauCache, giaViCache]) Object.keys(nho).forEach(k => delete nho[k])
  sauText.value = null; sauNguyenLieu.value = []; giaViList.value = []; giaViErr.value = ''; tuTucReading.value = null; phuTheSignals.value = null
  sauSeq += 1; giaViSeq += 1; chuDeSeq += 1
  feedbackSent.value = {}; sendingFeedback.value = {}; sendingTraiNghiem.value = false
  feedbackNeedLogin.value = false; feedbackErr.value = ''; traiNghiem.value = ''
  thienLuong.value = null
  for (const co of [sauLoading, giaViLoading, chuDeLoading, narrativeLoading]) co.value = false
  loading.value = true
  error.value = null
  try {
    if (!props.birthDatetimeLocal) throw new Error('chưa có ngày giờ sinh. Chọn một hồ sơ có ngày giờ sinh rồi mở lại.')
    const res = await fetch('/api/tu-vi/3-layer/from-birth', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: _birthBody(),
    })
    const data = await res.json().catch(() => null)
    if (cuaLuot !== luot) return
    if (!res.ok) {
      const detailTxt = typeof data?.detail === 'string' ? data.detail.trim() : ''
      throw new Error(detailTxt || `HTTP ${res.status}`)
    }
    if (!data || typeof data !== 'object' || Array.isArray(data)) {
      throw new Error('Dữ liệu lá số không hợp lệ.')
    }
    if (data.detail) {
      const detailTxt = typeof data.detail === 'string' ? data.detail.trim() : ''
      throw new Error(detailTxt || 'Chưa tải được lá số, vui lòng kiểm tra lại ngày giờ sinh.')
    }
    result.value = data
    // Bài luận mượt là MẶC ĐỊNH — tự chạy ngay sau khi có lá số
    loadNarrative(); loadThienLuong()
  } catch (e) {
    const errMsg = typeof e?.message === 'string' ? e.message.trim() : ''
    if (cuaLuot === luot) error.value = `Lỗi: ${errMsg || 'Không thể tải lá số lúc này.'}`
  } finally {
    if (cuaLuot === luot) loading.value = false
  }
}

onMounted(() => { loadGlossary(); loadChuDeList(); load(); })
watch([() => props.birthDatetimeLocal, () => props.gender, () => props.timezone, () => muiCua(props.birthDatetimeLocal), phaiTuHoa], () => { selectedProvince.value = ''; load() })
</script>

<style scoped>
/* Theme-aware: dùng --read-* tokens (tự đổi sáng/tối) — KHÔNG hardcode nền/chữ */
.tu-vi-3layer-panel {
  max-width: 900px;
  margin: 0 auto;
  padding: 20px;
  line-height: 1.6;
  color: var(--read-text);
}

h2 {
  color: var(--read-heading);
  border-bottom: 2px solid var(--read-rule);
  padding-bottom: 8px;
}
h3, h4, h5 { color: var(--read-heading); }

section {
  margin: 32px 0;
  padding: 20px;
  border-radius: 8px;
  background: var(--read-surface);
  border: 1px solid var(--read-border);
}

.lop-1 { border-left: 4px solid var(--hanh-hoa); }
.lop-2 { border-left: 4px solid var(--read-jade); }
.lop-3 { border-left: 4px solid var(--read-rule); }

h3 { margin-top: 0; }

.warnings {
  margin-top: 16px;
  padding: 12px;
  background: var(--read-bg-soft);
  border-radius: 6px;
}

.warning {
  margin: 8px 0;
  padding: 8px 12px;
  border-radius: 4px;
  border-left: 3px solid var(--read-border);
}
.warning.severity-info { background: var(--read-note-bg); border-left-color: var(--read-jade); }
.warning.severity-warning { background: var(--read-cite-bg); border-left-color: var(--read-rule); }
.warning.severity-danger { background: var(--read-vermilion-soft); border-left-color: var(--read-vermilion); }
.warning.severity-neutral { background: var(--read-bg-soft); }

.citation { font-size: 0.85em; color: var(--read-text-dim); margin-top: 4px; }

.schools-legend {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 16px;
}
.school-tag {
  padding: 4px 12px;
  background: var(--read-cite-bg);
  color: var(--read-han);
  border: 1px solid var(--read-border-strong);
  border-radius: 12px;
  font-size: 0.85em;
}

.palace-block {
  margin: 20px 0;
  padding: 12px;
  background: var(--read-bg-soft);
  border-radius: 6px;
}

.star-block {
  margin: 16px 0;
  padding-left: 12px;
  border-left: 2px solid var(--read-border);
}

.badge {
  display: inline-block;
  padding: 2px 8px;
  background: var(--read-cite-bg);
  color: var(--read-han);
  border: 1px solid var(--read-border-strong);
  border-radius: 8px;
  font-size: 0.75em;
}

.school-view {
  margin: 12px 0;
  padding: 8px 12px;
  background: var(--read-surface);
  border-radius: 4px;
  border: 1px solid var(--read-border);
}

.school-name { color: var(--read-link); }

.atom { margin: 12px 0; }

.quote :deep(.dien-giai-tag) {
  font-style: normal;
  font-size: 0.78em;
  padding: 0 0.4em;
  margin-right: 0.3em;
  border: 1px solid var(--read-border);
  border-radius: 4px;
  opacity: 0.85;
}
.quote {
  font-style: italic;
  background: var(--read-cite-bg);
  color: var(--read-text);
  padding: 8px;
  border-left: 3px solid var(--read-cite-accent);
}

.paraphrase {
  margin-top: 4px;
  color: var(--read-note-accent);
}

.meta {
  font-size: 0.8em;
  color: var(--read-text-faint);
  margin-top: 4px;
}

.metadata {
  margin-top: 32px;
  padding: 12px;
  background: var(--read-bg-soft);
  border-radius: 6px;
  text-align: center;
  color: var(--read-text-dim);
}

.loading, .error {
  text-align: center;
  padding: 40px;
  font-size: 1.1em;
  color: var(--read-text);
}
.error { color: var(--read-vermilion-text); }

:deep(.hv-term) {
  border-bottom: 1px dotted var(--read-link);
  cursor: help;
  color: var(--read-link);
}

.dai-van-section {
  margin: 20px 0;
  padding: 12px;
  background: var(--read-bg-soft);
  border-radius: 6px;
  border: 1px solid var(--read-jade);
}

.cc-named-section {
  margin: 20px 0;
  padding: 12px;
  background: var(--read-bg-soft);
  border-radius: 6px;
  border: 1px solid var(--read-rule);
}
.cc-named-block { margin: 14px 0; padding-left: 12px; border-left: 2px solid var(--read-rule); }
.cc-dieu-kien { font-size: 0.88em; color: var(--read-text-dim); margin: 4px 0 8px; }
.cc-loai {
  display: inline-block;
  padding: 1px 8px;
  border-radius: 8px;
  font-size: 0.75rem;
  vertical-align: middle;
}
.cc-loai.cat { background: var(--read-note-bg); color: var(--read-green); }
.cc-loai.hung { background: var(--read-vermilion-soft); color: var(--read-vermilion-text); }
.cc-loai.hung_hoa_cat, .cc-loai.trung_tinh { background: var(--read-cite-bg); color: var(--read-han); }

.tu-hoa-bar { display: flex; gap: 8px; flex-wrap: wrap; margin: 12px 0; }
.tu-hoa-chip {
  padding: 3px 12px;
  border-radius: 12px;
  font-size: 0.82em;
  background: var(--read-overlay-subtle);
  color: var(--read-text);
  border: 1px solid var(--read-border-strong);
}
.tu-hoa-chip.hoa_loc { background: var(--read-note-bg); border-color: var(--read-jade); color: var(--read-green); }
.tu-hoa-chip.hoa_quyen { background: var(--read-cite-bg); border-color: var(--read-rule); color: var(--read-han); }
.tu-hoa-chip.hoa_khoa { background: var(--read-overlay-subtle); border-color: var(--hanh-thuy); color: var(--hanh-thuy); }
.tu-hoa-chip.hoa_ky { background: var(--read-vermilion-soft); border-color: var(--read-vermilion); color: var(--read-vermilion-text); }
.phu-tinh-block { border-left-color: var(--hanh-thuy); }
.badge-phu { background: var(--read-overlay-subtle); color: var(--hanh-thuy); border-color: var(--hanh-thuy); }

.mh-badge {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 8px;
  font-size: 0.75rem;
  margin-right: 6px;
  color: var(--read-text);
  border: 1px solid var(--read-border);
}
.mh-good { background: var(--read-note-bg); border-color: var(--read-jade); color: var(--read-green); }
.mh-bad { background: var(--read-vermilion-soft); border-color: var(--read-vermilion); color: var(--read-vermilion-text); }
.mh-mid { background: var(--read-bg-soft); }
.atom-lech { opacity: 0.68; }
.dieu-kien-note {
  font-size: 0.8em;
  color: var(--read-text);
  background: var(--read-cite-bg);
  border-left: 3px solid var(--read-rule);
  padding: 3px 8px;
  border-radius: 4px;
  margin-bottom: 4px;
}

.to-hop-section {
  margin: 20px 0;
  padding: 12px;
  background: var(--read-bg-soft);
  border-radius: 6px;
  border: 1px dashed var(--read-border-strong);
}
.to-hop-hint { font-size: 0.85em; color: var(--read-text-dim); margin: 4px 0 12px; }
.rieng-la { font-size: 0.8em; color: var(--read-text-dim); font-weight: 600; margin-bottom: 2px; }
.to-hop-block { margin: 16px 0; padding-left: 12px; border-left: 2px solid var(--read-border); }
.to-hop-meta { font-size: 0.88em; color: var(--read-text-dim); margin: 6px 0 10px; }
.rel-tag {
  display: inline-block;
  margin: 0 6px 4px 0;
  padding: 1px 8px;
  background: var(--read-cite-bg);
  color: var(--read-han);
  border: 1px solid var(--read-border-strong);
  border-radius: 8px;
  font-size: 0.75rem;
}

.narrative-btn {
  float: right;
  padding: 4px 14px;
  border: 1px solid var(--read-rule);
  background: var(--read-surface);
  color: var(--read-han);
  border-radius: 14px;
  cursor: pointer;
  font-size: 0.75em;
}
.narrative-btn:disabled { opacity: 0.6; cursor: wait; }
.narrative-text { white-space: pre-wrap; line-height: 1.8; }
.narrative-meta { display: block; margin-top: 8px; color: var(--read-text-faint); }
.narrative-err { margin: 0 0 8px; color: var(--read-text-faint); font-size: calc(0.92em * var(--reading-scale, 1)); }
.narrative-loading { color: var(--read-cite-accent); font-style: italic; padding: 16px 0; }

/* Bộ phụ tinh */
.bo-pt-section { margin: 16px 0; padding: 12px; background: var(--read-bg-soft); border-radius: 6px; border: 1px solid var(--read-border); }
.bo-pt-cung { margin: 8px 0; line-height: 1.9; }
.bo-pt-chip {
  display: inline-flex; align-items: center; gap: 5px; margin: 2px 4px; padding: 1px 9px;
  border-radius: 10px; font-size: 0.82em;
}
.bo-pt-chip img {
  width: 20px;
  height: 28px;
  object-fit: cover;
  border-radius: 4px;
  border: 1px solid var(--read-border-strong);
  flex: 0 0 auto;
}
.bo-pt-chip em { font-style: normal; opacity: 0.72; font-size: 0.9em; }
.bo-pt-chip.sat { background: var(--read-vermilion-soft); color: var(--read-vermilion-text); }
.bo-pt-chip.hung { background: var(--read-cite-bg); color: var(--hanh-hoa); }
.bo-pt-chip.cat { background: var(--read-note-bg); color: var(--read-green); }
.bo-pt-chip.dao_hoa { background: var(--read-overlay-subtle); color: var(--read-vermilion-text); }
.bo-pt-note { font-size: 0.8em; color: var(--read-text-faint); margin-top: 8px; }

/* Đảo sân khấu: dẫn chứng thô ẩn sau nút */
.atoms-toggle {
  width: 100%;
  padding: 10px 16px;
  margin: 8px 0 4px;
  border: 1px dashed var(--read-border-strong);
  background: var(--read-bg-soft);
  color: var(--read-cite-accent);
  border-radius: 8px;
  cursor: pointer;
  font-size: 0.9em;
  text-align: left;
}
.atoms-toggle:hover { background: var(--read-cite-bg); }
.thien-luong { margin: 18px 0; padding: 16px 18px; background: var(--read-note-bg); border: 1px solid var(--read-border); border-radius: 12px; }
.thien-luong h3 { margin: 0 0 10px; color: var(--read-note-accent); }
.thien-luong h3 small { color: var(--read-text-faint); font-weight: 400; font-size: 0.75rem; }
.tl-row { margin: 7px 0; font-size: 0.92em; color: var(--read-text); line-height: 1.55; }
.tl-row b { color: var(--read-note-accent); }
.tl-row em { color: var(--read-heading); font-style: normal; font-weight: 600; }
.tl-sub { margin: 3px 0 0 8px; font-size: 0.9em; color: var(--read-text-dim); }
.tl-note { display: block; margin-top: 10px; font-size: 0.8em; font-style: italic; color: var(--read-text-faint); line-height: 1.5; }
.mon-chinh { margin: 18px 0; }
.mc-hint { margin: 2px 0 10px; color: var(--read-text-faint); font-size: 0.9em; }
.mc-cards { display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 14px; }
.mc-card { display: flex; flex-direction: column; align-items: center; gap: 4px; min-width: 110px; padding: 12px 14px; background: var(--read-surface); border: 1.5px solid var(--read-border); border-radius: 12px; cursor: pointer; transition: border-color 0.15s var(--ease-out-quart), transform 0.15s var(--ease-out-quart), background-color 0.15s var(--ease-out-quart); font: inherit; color: var(--read-text); }
.mc-card:hover:not(:disabled) { border-color: var(--read-rule); transform: translateY(-2px); }
.mc-card.active { border-color: var(--read-rule); background: var(--read-cite-bg); }
.mc-card:disabled { opacity: .55; cursor: wait; }
.mc-icon { font-size: 1.6em; }
.mc-ten { font-size: 0.84em; font-weight: 500; text-align: center; line-height: 1.25; }
.mc-text { background: var(--read-cite-bg); border-left: 3px solid var(--read-rule); padding: 14px 16px; border-radius: 6px; }
.mc-det-card { margin: 12px 0; padding: 12px 14px; border-radius: 8px;
  background: var(--read-surface); border: 1px solid var(--read-border);
  border-left: 3px solid var(--read-jade); }
.mc-det-card h5 { margin: 0 0 8px; font-size: 14px; color: var(--read-heading); }
.mc-det-card ul { margin: 0; padding-left: 18px; }
.mc-det-card li { margin: 5px 0; color: var(--read-text); font-size: 13.5px; line-height: 1.5; }
.mc-det-card small { color: var(--read-text-dim); font-size: 0.75rem; }
.mc-det-caveat { margin: 8px 0 0; padding-top: 8px; border-top: 1px dashed var(--read-border);
  font-size: 12.5px; font-style: italic; color: var(--read-text-dim); }
.mc-actions { display: flex; flex-wrap: wrap; gap: 10px; margin: 14px 0; }
.mc-deep-btn, .mc-quiz-btn { padding: 9px 16px; border-radius: 20px; border: 1.5px solid var(--read-rule); background: transparent; color: var(--read-han); font: inherit; font-size: 0.9em; cursor: pointer; transition: background-color 0.15s var(--ease-out-quart), color 0.15s var(--ease-out-quart); }
.mc-deep-btn:hover:not(:disabled), .mc-quiz-btn:hover:not(:disabled) { background: var(--read-btn-grad); color: var(--read-btn-fg); }
.mc-deep-btn:disabled, .mc-quiz-btn:disabled { opacity: .55; cursor: wait; }
.mc-sau { margin-top: 12px; }
.mc-nguyenlieu { margin-top: 10px; font-size: 0.86em; }
.mc-nguyenlieu summary { cursor: pointer; color: var(--read-cite-accent); font-weight: 500; padding: 6px 0; }
.nl-row { padding: 8px 0; border-top: 1px dashed var(--read-border); }
.nl-badge { margin-left: 8px; font-size: 0.85em; }
.nl-badge.hoi { color: var(--read-note-accent); } .nl-badge.don { color: var(--read-text-faint); }
.nl-row ul { margin: 4px 0 0; padding-left: 18px; color: var(--read-text-dim); }
.nl-row li { margin: 2px 0; }
.mc-quiz { margin-top: 14px; padding: 14px 16px; background: var(--read-bg-soft); border: 1px solid var(--read-border); border-radius: 10px; }
.quiz-hint { margin: 0 0 10px; font-size: 0.9em; color: var(--read-text-dim); }
.quiz-row { padding: 8px 0; border-top: 1px solid var(--read-border); }
.quiz-row:first-of-type { border-top: none; }
.quiz-q { font-size: 0.95em; margin-bottom: 6px; color: var(--read-text); }
.quiz-opts { display: flex; gap: 8px; }
.quiz-opts button { padding: 4px 14px; border-radius: 14px; border: 1px solid var(--read-border); background: var(--read-bg-soft); color: var(--read-text); font: inherit; font-size: 0.85em; cursor: pointer; }
.quiz-opts button:disabled { opacity: .5; cursor: not-allowed; }
.quiz-opts button:not(:disabled):hover { background: var(--read-btn-grad); color: var(--read-btn-fg); border-color: var(--read-rule); }
.quiz-thanks { font-size: 0.85em; color: var(--read-note-accent); }
.quiz-row.done { opacity: 0.7; }
.quiz-tn { margin-top: 12px; display: flex; gap: 8px; align-items: flex-end; }
.quiz-tn textarea { flex: 1; padding: 8px; border-radius: 8px; border: 1px solid var(--read-border); background: var(--read-surface); color: var(--read-text); font: inherit; font-size: 0.88em; resize: vertical; }
.quiz-tn button { padding: 8px 16px; border-radius: 8px; border: none; background: var(--read-btn-grad); color: var(--read-btn-fg); font: inherit; font-weight: 600; cursor: pointer; }
.quiz-tn button:disabled { opacity: .5; cursor: not-allowed; }
.mc-sau-err { margin: 10px 0 0; font-size: 0.9em; color: var(--read-vermilion-text); }
.quiz-login { margin: 10px 0 0; font-size: 0.85em; color: var(--read-cite-accent); }
.quiz-err { margin: 10px 0 0; font-size: 0.85em; color: var(--read-vermilion-text); }
.hl-section { margin: 12px 0; padding: 12px 14px; background: var(--read-cite-bg); border: 1px solid var(--read-rule); border-radius: 8px; }
.hl-section h4 { margin: 0 0 8px; color: var(--read-cite-accent); }
.hl-row { margin: 6px 0; font-size: 0.92em; line-height: 1.5; }
.hl-vitri { display: inline-block; min-width: 64px; padding: 1px 8px; margin-right: 8px; background: var(--read-cite-bg); color: var(--read-cite-accent); border-radius: 8px; font-size: 0.85em; font-weight: 500; }
.hl-mota { color: var(--read-text); }
.cc-summary { margin: 6px 0 4px; font-size: 0.92em; color: var(--read-text-dim); }
.cc-chip {
  display: inline-block; margin: 0 4px; padding: 2px 10px;
  border-radius: 10px; font-size: 0.85em;
}
.cc-chip.cat { background: var(--read-note-bg); color: var(--read-green); }
.cc-chip.hung { background: var(--read-vermilion-soft); color: var(--read-vermilion-text); }
.cc-chip.hung_hoa_cat, .cc-chip.trung_tinh { background: var(--read-cite-bg); color: var(--read-han); }
.dl-van-hanh { margin: 12px 0; padding: 10px 14px; background: var(--read-bg-soft); border: 1px solid var(--read-border); border-left: 3px solid var(--read-rule); border-radius: 8px; }
.dl-van-hanh summary { cursor: pointer; font-weight: 600; color: var(--read-heading); }
.dl-vh-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(240px, 100%), 1fr)); gap: 10px; margin-top: 10px; }
.dl-vh-card { padding: 10px 12px; background: var(--read-surface); border: 1px solid var(--read-border); border-radius: 8px; }
.dl-vh-kicker { font-size: 0.75rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em; color: var(--read-cite-accent); }
.dl-vh-card h5 { margin: 4px 0 6px; color: var(--read-heading); font-size: 0.96em; }
.dl-vh-reason { margin: 0 0 6px; font-size: 0.88em; color: var(--read-text); line-height: 1.5; }
.dl-vh-summary { margin: 0 0 8px; font-size: 0.86em; color: var(--read-text-soft); line-height: 1.5; }
.dl-vh-imagery p { margin: 4px 0 0; font-size: 0.83em; color: var(--read-text-dim); line-height: 1.45; }
</style>
