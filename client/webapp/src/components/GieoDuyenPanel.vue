<template>
  <div class="gieo-duyen">
    <header class="gd-hero">
      <div class="gd-hero-icon">💞</div>
      <h2>Gieo Duyên</h2>
      <p class="gd-sub">Đạo phu thê soi qua ba hệ Đông phương — Tử Vi · Bát Tự · Kinh Dịch</p>
      <p class="gd-tag">Đúc kết sau khi đọc nhiều sách và tự phản biện · không bói toán, mệnh là động từ</p>
      <div class="gd-actions">
        <a class="gd-pdf-btn" href="/GIEO-DUYEN.pdf" target="_blank" rel="noopener">📄 Đọc / tải bản PDF</a>
      </div>
    </header>

    <p v-if="tenPhaiDangChon" class="gd-tool-sub">Tứ Hóa theo bảng: <b>{{ tenPhaiDangChon }}</b> (đổi ở trang lá số).</p>

    <!-- Chọn chế độ -->
    <div class="gd-mode">
      <button :class="{ on: mode === 'tim' }" @click="mode = 'tim'">🔍 Tôi đang tìm</button>
      <button :class="{ on: mode === 'cap' }" @click="mode = 'cap'">💑 Đã có đôi</button>
      <button :class="{ on: mode === 'so' }" @click="mode = 'so'">⚖️ So nhiều người</button>
      <button :class="{ on: mode === 'tinh' }" @click="mode = 'tinh'">💍 Tình duyên</button>
    </div>

    <!-- CHẾ ĐỘ ĐANG TÌM: 4 tính năng cho người độc thân -->
    <section v-if="mode === 'tim'" class="gd-tool">
      <h3>🔍 Duyên của tôi</h3>
      <p class="gd-tool-sub">Nhập lá số của bạn — hệ thống phác hoạ chân dung BIỂU TƯỢNG kiểu người hợp khí chất với bạn, đọc đường tình duyên, chỉ năm có duyên và tuổi hợp.</p>
      <div class="gd-form">
        <div class="gd-person" style="flex:1">
          <input v-model="dn" placeholder="Tên (tuỳ chọn)" class="gd-in" />
          <PersonPicker v-model="db" label="Chọn hồ sơ" @picked="p => { dn = p.name || dn; dg = p.gender || dg; }" />
          <select v-model="dg" class="gd-in"><option value="nam">Nam</option><option value="nữ">Nữ</option></select>
        </div>
      </div>
      <button class="gd-run" :disabled="dloading" @click="runDuyen">
        {{ dloading ? '⏳ Đang xem...' : '💗 Xem duyên của tôi' }}
      </button>
      <p v-if="!db" class="gd-missing-birth" data-test="gieo-duyen-missing-birth">
        Chọn một hồ sơ ở trên hoặc
        <button type="button" class="gd-link-btn" @click="sangMuc('profiles')">+ Nhập ngày sinh ở tab Hồ sơ</button>
        để xem duyên của bạn.
      </p>
      <p v-if="derr" class="gd-err" role="alert">{{ derr }}</p>

      <div v-if="dres" class="gd-result">
        <!-- Chân dung nửa kia -->
        <div class="gd-card">
          <h5>💗 Chân dung nửa kia</h5>
          <ul><li v-for="(m,i) in dres.chan_dung_nua_kia.mo_ta" :key="i">{{ m }}</li></ul>
          <p class="gd-mini">Con giáp dễ hợp:
            <b v-for="(g,i) in dres.chan_dung_nua_kia.con_giap_hop.tam_hop" :key="i">{{ g }} </b>
            <b v-if="dres.chan_dung_nua_kia.con_giap_hop.luc_hop">· {{ dres.chan_dung_nua_kia.con_giap_hop.luc_hop }}</b>
          </p>
          <p class="gd-note">{{ dres.chan_dung_nua_kia.loi_khuyen }}</p>
        </div>
        <!-- Đường tình duyên -->
        <div class="gd-card">
          <h5>🔍 Đường tình duyên — xu hướng: <b>{{ dres.duyen_ca_nhan.xu_huong }}</b></h5>
          <ul><li v-for="(t,i) in dres.duyen_ca_nhan.tin_hieu" :key="i">{{ t.noi_dung }}</li></ul>
          <p class="gd-mini">Cách vận hành (mệnh là động từ):</p>
          <ul class="gd-do"><li v-for="(c,i) in dres.duyen_ca_nhan.cach_van_hanh" :key="i">{{ c }}</li></ul>
        </div>
        <!-- Năm có duyên -->
        <div class="gd-card">
          <h5>📅 Năm có duyên ({{ dres.nam_co_duyen.tu_nam }}–{{ dres.nam_co_duyen.den_nam }})</h5>
          <div v-if="dres.nam_co_duyen.nam_co_duyen.length" class="gd-years">
            <span v-for="(y,i) in dres.nam_co_duyen.nam_co_duyen" :key="i" class="gd-year">
              <b>{{ y.nam }}</b> <small>({{ y.cung.join('/') }} · {{ y.sao }})</small>
            </span>
          </div>
          <p v-else class="gd-mini">Không có năm sao hỉ nổi bật trong 12 năm tới — duyên đến tự nhiên, chủ động vẫn hơn.</p>
          <p class="gd-note">{{ dres.nam_co_duyen.ghi_chu }}</p>
        </div>
        <!-- Tuổi hợp -->
        <div class="gd-card">
          <h5>🧭 Tuổi hợp – tuổi cần ý thức (bạn tuổi {{ dres.tuoi_hop.con_giap }})</h5>
          <div class="gd-tuoi">
            <span class="ok">Tam hợp: <b>{{ dres.tuoi_hop.tam_hop.map(x=>x.con_giap).join(', ') }}</b></span>
            <span class="ok">Lục hợp: <b>{{ dres.tuoi_hop.luc_hop.con_giap }}</b></span>
            <span class="warn">Xung: {{ dres.tuoi_hop.luc_xung.con_giap }}</span>
            <span class="warn">Hại: {{ dres.tuoi_hop.luc_hai.con_giap }}</span>
          </div>
          <p class="gd-note">{{ dres.tuoi_hop.ghi_chu }}</p>
        </div>
        <!-- Món 2: lời văn ấm -->
        <div class="gd-card gd-tho-card">
          <button v-if="!dtho && !dthoLoading" class="gd-soft-btn" @click="runDuyenTho">💌 Nghe lời tâm tình về duyên của bạn</button>
          <p v-if="dthoLoading" class="gd-mini">✍️ Thầy đang viết đôi lời...</p>
          <div v-if="dtho" class="gd-tho">{{ dtho }}</div>
        </div>
        <!-- Món 4: chia sẻ -->
        <div class="gd-share">
          <button class="gd-soft-btn" @click="shareCard('Chân dung nửa kia của tôi', dres.chan_dung_nua_kia.mo_ta[0]||'', 'Xu hướng: '+dres.duyen_ca_nhan.xu_huong, null)">📤 Tạo thẻ chia sẻ</button>
        </div>
        <p class="gd-para">⚖️ {{ dres.paradigm }}</p>
      </div>
    </section>

    <!-- CHẾ ĐỘ SO NHIỀU NGƯỜI -->
    <section v-if="mode === 'so'" class="gd-tool">
      <h3>⚖️ So nhiều người</h3>
      <p class="gd-tool-sub">Đang phân vân giữa vài người? Nhập lá số của bạn và của họ — hệ thống xếp hạng độ tương ứng.</p>
      <div class="gd-person" style="margin-bottom:12px;">
        <h4>Bạn</h4>
        <input v-model="soMe.ten" placeholder="Tên (tuỳ chọn)" class="gd-in" />
        <PersonPicker v-model="soMe.birth" label="Chọn hồ sơ" @picked="p => { soMe.ten = p.name || soMe.ten; soMe.gender = p.gender || soMe.gender; }" />
        <select v-model="soMe.gender" class="gd-in"><option value="nam">Nam</option><option value="nữ">Nữ</option></select>
      </div>
      <div v-for="(o,i) in soOthers" :key="i" class="gd-other-row">
        <input v-model="o.ten" :placeholder="'Người '+(i+1)" class="gd-in gd-other-name" />
        <PersonPicker v-model="o.birth" label="Chọn hồ sơ" @picked="p => { o.ten = p.name || o.ten; o.gender = p.gender || o.gender; }" />
        <select v-model="o.gender" class="gd-in gd-other-gender"><option value="nam">Nam</option><option value="nữ">Nữ</option></select>
        <button type="button" class="gd-x" aria-label="Xóa người này" @click="rmOther(i)" v-if="soOthers.length>1">✕</button>
      </div>
      <button class="gd-add" @click="addOther" v-if="soOthers.length<8">+ Thêm người</button>
      <button class="gd-run" :disabled="soLoading" @click="runSoSanh">{{ soLoading ? '⏳ Đang so...' : '⚖️ Xếp hạng' }}</button>
      <p v-if="soErr" class="gd-err">{{ soErr }}</p>
      <div v-if="soRes" class="gd-result">
        <div v-for="(r,i) in soRes.xep_hang" :key="i" class="gd-rank">
          <span class="gd-rank-no">{{ i+1 }}</span>
          <div class="gd-rank-body">
            <div class="gd-rank-top"><b>{{ r.ten }}</b> <span class="gd-rank-score">{{ r.diem_tong }}</span> <span v-if="r.ung_nhau" class="gd-ung">cương–nhu ứng ✓</span></div>
            <div class="gd-rank-muc">{{ r.muc }}</div>
            <div v-if="r.diem_noi_bat" class="gd-rank-k">🔑 {{ r.diem_noi_bat }}</div>
          </div>
        </div>
        <p class="gd-note">{{ soRes.ghi_chu }}</p>
      </div>
    </section>

    <!-- CHẾ ĐỘ TÌNH DUYÊN — đọc đồng dạng trên lá số của chính bạn -->
    <section v-if="mode === 'tinh'" class="gd-tool">
      <h3>{{ tdHeading }}</h3>
      <p class="gd-tool-sub">
        Soi đường tình duyên trên <b>lá số của chính bạn</b> — hợp nhất Tử Vi và Bát Tự, đọc theo từng
        chặng đời. Mệnh là động từ: lá số cho biết <em>TÍNH</em> (nguyên liệu trời ban), còn cách
        <em>vận hành</em> là ở bạn — không bói cát/hung.
      </p>

      <div v-if="tdWho" class="gd-td-who">
        <span>Đọc cho: <b>{{ tdWho }}</b></span>
        <span v-if="tdBirth"> · sinh {{ tdBirth }}</span>
        <span v-if="tdGender"> · {{ tdGender }}</span>
      </div>

      <button class="gd-run" :disabled="tdLoading" @click="runTinhDuyen">
        {{ tdLoading ? '⏳ Đang soi tình duyên...' : '💗 Xem tình duyên (30 xu)' }}
      </button>
      <p v-if="tdErr" class="gd-err">{{ tdErr }}</p>

      <div v-if="tdRes" class="gd-result gd-td">
        <p v-if="tdRes.cached" class="gd-note">♻️ Lượt hỏi gần đây — không trừ xu lại (một việc một lần).</p>
        <p v-else-if="tdRes.charged_xu" class="gd-note">
          Đã dùng {{ tdRes.charged_xu }} xu<span v-if="tdRes.xu_balance != null"> · số dư: {{ tdRes.xu_balance }} xu</span>.
        </p>

        <!-- ── RENDERER v2: KẾT-QUẢ-TRƯỚC, CĂN-CỨ-ẨN (display.sections tom_tat/can_cu/mac_dinh_an) ──
             • Mặc định render sec.tom_tat (KẾT QUẢ, plain — đã strip Hán ở backend).
             • sec.can_cu (≠ null) → <details> '▸ Căn cứ' gập sẵn (tên sao/Hán/cơ chế/nguồn).
             • sec.mac_dinh_an=true → CẢ section gập trong <details> đóng sẵn, tiêu đề kèm '(căn cứ)'.
             Header gọn: KẾT QUẢ nổi bật · CĂN CỨ chìm (--read-* token, dark-mode safe). -->
        <template v-if="tdSections.length">
          <template v-for="(sec, si) in tdSections" :key="sec.id || si">

            <!-- ════ NHÁNH A — mac_dinh_an: CẢ section là CĂN CỨ, gập đóng sẵn ════ -->
            <details v-if="sec.mac_dinh_an" class="gd-card gd-sec gd-sec-an">
              <summary class="gd-sec-an-sum">
                <TablerIcon v-if="sec.icon" :name="sec.icon" />
                <span class="gd-sec-an-t">{{ sec.title }}</span>
                <span class="gd-sec-an-tag">(căn cứ)</span>
              </summary>
              <div class="gd-sec-an-body">
                <!-- collapsible (luận chi tiết 12+10): can_cu = data -->
                <div v-if="sec.kind === 'collapsible' && sec.can_cu">
                  <p v-if="sec.can_cu.kim_tu_thap" class="gd-qt-tong">{{ sec.can_cu.kim_tu_thap }}</p>
                  <div class="gd-qt-rank">
                    <div v-for="grp in xepHangGroups" :key="grp.key"
                         v-show="(sec.can_cu.xep_hang?.[grp.key] || []).length"
                         class="gd-qt-rank-grp" :class="'xh-' + grp.key">
                      <p class="gd-cd-h">{{ grp.icon }} {{ grp.label }}</p>
                      <ul><li v-for="(y, i) in sec.can_cu.xep_hang[grp.key]" :key="i">{{ fmtRank(y) }}</li></ul>
                    </div>
                  </div>
                  <details v-if="(sec.can_cu.buoc_tu_vi || []).length" class="gd-qt-sub">
                    <summary>🏯 Tử Vi — {{ sec.can_cu.buoc_tu_vi.length }} bước</summary>
                    <div v-for="(b, i) in sec.can_cu.buoc_tu_vi" :key="i" class="gd-qt-step">
                      <div class="gd-qt-step-h"><span class="gd-qt-no">{{ i + 1 }}</span><b>{{ b.ten_buoc }}</b></div>
                      <p v-if="b.luan" class="gd-mini">{{ b.luan }}</p>
                    </div>
                  </details>
                  <details v-if="(sec.can_cu.buoc_bat_tu || []).length" class="gd-qt-sub">
                    <summary>🀄 Bát Tự — {{ sec.can_cu.buoc_bat_tu.length }} bước</summary>
                    <div v-for="(b, i) in sec.can_cu.buoc_bat_tu" :key="i" class="gd-qt-step">
                      <div class="gd-qt-step-h"><span class="gd-qt-no">{{ i + 1 }}</span><b>{{ b.ten_buoc }}</b></div>
                      <p v-if="b.luan" class="gd-mini">{{ b.luan }}</p>
                    </div>
                  </details>
                </div>
                <!-- refs (nguồn): can_cu = list[str] -->
                <ul v-else-if="sec.kind === 'refs'" class="gd-refs">
                  <li v-for="(s, i) in (sec.can_cu || sec.items || [])" :key="i">{{ s }}</li>
                </ul>
              </div>
            </details>

            <!-- ════ NHÁNH B — KẾT QUẢ trước (tom_tat) + Căn cứ ẩn (can_cu) ════ -->
            <div v-else class="gd-card gd-sec">
              <h5 v-if="sec.title" class="gd-sec-h">
                <TablerIcon v-if="sec.icon" :name="sec.icon" /> {{ sec.title }}
              </h5>

            <!-- kind: cap_do — KẾT QUẢ: badge mức + lộ trình + nguyên tắc (tom_tat).
                 CĂN CỨ ẩn: tín hiệu kích hoạt (can_cu.tin_hieu). -->
            <div v-if="sec.kind === 'cap_do'" class="gd-cd">
              <div class="gd-cd-top">
                <span class="gd-cd-badge" :class="'lv-' + cdt(sec).cap_do">
                  Mức độ thử thách {{ cdt(sec).cap_do }}/{{ cdt(sec).max || 5 }}
                  <b v-if="cdt(sec).ten_cap"> — {{ cdt(sec).ten_cap }}</b>
                </span>
                <div class="gd-cd-dots" :aria-label="'Cấp ' + cdt(sec).cap_do + ' trên ' + (cdt(sec).max || 5)">
                  <span v-for="n in (cdt(sec).max || 5)" :key="n" class="gd-cd-dot"
                        :class="{ on: n <= cdt(sec).cap_do }"></span>
                </div>
              </div>
              <p v-if="cdt(sec).do_thay_doi_duoc || cdt(sec).phan_loai" class="gd-cd-summary">
                <b v-if="cdt(sec).do_thay_doi_duoc">{{ cdt(sec).do_thay_doi_duoc }}</b>
                <span v-if="cdt(sec).do_thay_doi_duoc"> chuyển hoá được</span>
                <span v-if="cdt(sec).do_thay_doi_duoc && cdt(sec).phan_loai"> · </span>
                <span v-if="cdt(sec).phan_loai" class="gd-cd-class">{{ cdt(sec).phan_loai }}</span>
              </p>
              <p v-if="cdt(sec).muc_do_thu_thach" class="gd-mini">{{ cdt(sec).muc_do_thu_thach }}</p>
              <div v-if="(cdt(sec).lo_trinh || []).length" class="gd-cd-sec">
                <p class="gd-cd-h">🧭 Lộ trình — việc cần LÀM (mệnh là động từ)</p>
                <ul class="gd-cd-steps">
                  <li v-for="(s, i) in cdt(sec).lo_trinh" :key="i">
                    <span class="gd-cd-check">✓</span><span>{{ s }}</span>
                  </li>
                </ul>
              </div>
              <p v-if="cdt(sec).nguyen_tac" class="gd-cd-vang">“{{ cdt(sec).nguyen_tac }}”</p>
              <!-- CĂN CỨ ẩn: tín hiệu kích hoạt (jargon Thương Quan…) + nguồn -->
              <details v-if="(sec.can_cu?.tin_hieu || []).length || (sec.refs || []).length" class="gd-cc">
                <summary class="gd-cc-sum">▸ Căn cứ</summary>
                <div class="gd-cc-body">
                  <div v-if="(sec.can_cu?.tin_hieu || []).length" class="gd-cd-sec">
                    <p class="gd-cd-h">🔎 Tín hiệu kích hoạt</p>
                    <ul class="gd-cd-signals"><li v-for="(t, i) in sec.can_cu.tin_hieu" :key="i">{{ t }}</li></ul>
                  </div>
                  <RefBlock v-if="(sec.refs || []).length" kind="cite">{{ sec.refs.join('; ') }}</RefBlock>
                </div>
              </details>
            </div>

            <!-- kind: qa — hỏi-đáp (tom_tat plain); câu cta_gieo_que → nút gieo quẻ -->
            <div v-else-if="sec.kind === 'qa'" class="gd-qa">
              <div v-for="(q, i) in (sec.tom_tat || sec.items || [])" :key="i" class="gd-cht-item">
                <div class="gd-cht-q">
                  <span class="gd-cht-he" :class="'he-' + q.he">{{ heLabel(q.he) }}</span>
                  <span class="gd-cht-text">{{ q.hoi }}</span>
                </div>
                <div v-if="q.cta_gieo_que" class="gd-cht-gieo">
                  <p class="gd-note">Đây là câu QUYẾT ĐỊNH — không chốt thay bạn. Gieo một quẻ để soi tâm (không cát/hung).</p>
                  <button v-if="gqOpen !== i" class="gd-soft-btn" @click="openGieo(i, q.hoi)">🔮 Gieo quẻ quyết định</button>
                  <div v-else class="gd-gieo-box">
                    <textarea v-model="gqCauHoi" rows="2" class="gd-in gd-gieo-ta"
                              placeholder="Viết rõ câu hỏi quyết định của bạn (một việc — một quẻ)"></textarea>
                    <div class="gd-gieo-actions">
                      <button class="gd-run gd-gieo-run" :disabled="gqLoading || !gqCauHoi.trim()" @click="runGieoQue(i)">
                        {{ gqLoading ? '⏳ Đang gieo...' : '🔮 Gieo quẻ' }}
                      </button>
                      <button class="gd-soft-btn" @click="closeGieo">Đóng</button>
                    </div>
                    <p v-if="gqErr" class="gd-err">{{ gqErr }}</p>
                  </div>
                  <div v-if="gqRes && gqResFor === i" class="gd-que">
                    <p class="gd-que-cauhoi">“{{ gqRes.cau_hoi }}”</p>
                    <div class="gd-que-row">
                      <div class="gd-que-cell">
                        <span class="gd-que-tag">Quẻ chính</span>
                        <b>{{ gqRes.que_chinh?.ten_que }}</b>
                        <small v-if="gqRes.que_chinh?.king_wen_index">#{{ gqRes.que_chinh.king_wen_index }}</small>
                      </div>
                      <div class="gd-que-cell"><span class="gd-que-tag">Quẻ hỗ</span><b>{{ gqRes.que_ho?.ten_que }}</b></div>
                      <div class="gd-que-cell"><span class="gd-que-tag">Quẻ biến</span><b>{{ gqRes.que_bien?.ten_que }}</b></div>
                      <div class="gd-que-cell"><span class="gd-que-tag">Hào động</span><b>hào {{ gqRes.hao_dong }}</b></div>
                    </div>
                    <div v-if="gqRes.the_dung" class="gd-que-td">
                      <p class="gd-mini">
                        <b>Thể:</b> {{ gqRes.the_dung.que_the }} ({{ gqRes.the_dung.ngu_hanh_the }})
                        · <b>Dụng:</b> {{ gqRes.the_dung.que_dung }} ({{ gqRes.the_dung.ngu_hanh_dung }})
                        · <span class="gd-que-quanhe">{{ gqRes.the_dung.quan_he }}</span>
                      </p>
                      <p v-if="gqRes.the_dung.doc_dong_dang" class="gd-do-text">{{ gqRes.the_dung.doc_dong_dang }}</p>
                    </div>
                    <details class="gd-guide gd-que-buoc">
                      <summary>📿 4 bước đoán quẻ (đọc đồng dạng)</summary>
                      <div v-for="(b, k) in bonBuocList(gqRes.bon_buoc)" :key="k" class="gd-que-buoc-item">
                        <p class="gd-cd-h">{{ b.ten }}</p>
                        <p v-if="b.huong_doc" class="gd-mini">{{ b.huong_doc }}</p>
                        <p v-if="b.cau_hoi_cho_user" class="gd-do-text">❓ {{ b.cau_hoi_cho_user }}</p>
                      </div>
                    </details>
                    <div v-if="gqRes.tam_phap" class="gd-que-tam">
                      <p v-for="(v, k) in gqRes.tam_phap" :key="k" class="gd-note">• {{ v }}</p>
                    </div>
                    <p v-if="gqRes._paradigm" class="gd-para">⚖️ {{ gqRes._paradigm }}</p>
                  </div>
                </div>
                <div v-else class="gd-cht-a"><p>{{ q.dap }}</p></div>
              </div>
            </div>

            <!-- kind: prose_list — KẾT QUẢ: tên + giải nghĩa plain (tom_tat).
                 CĂN CỨ ẩn: tên sao Hán + cát/hung + điều cần chú ý (can_cu) + nguồn. -->
            <div v-else-if="sec.kind === 'prose_list'" class="gd-prose">
              <div v-for="(it, i) in (sec.tom_tat || sec.items || [])" :key="i" class="gd-td-line">
                <b v-if="it.ten">{{ it.ten }}</b>
                <p class="gd-mini">{{ it.noi_dung }}</p>
              </div>
              <details v-if="(sec.can_cu || []).length || (sec.refs || []).length" class="gd-cc">
                <summary class="gd-cc-sum">▸ Căn cứ</summary>
                <div class="gd-cc-body">
                  <div v-for="(it, i) in (sec.can_cu || [])" :key="i" class="gd-cc-line">
                    <b v-if="it.ten">{{ it.ten }}</b>
                    <p v-if="it.noi_dung" class="gd-mini">{{ it.noi_dung }}</p>
                    <p v-if="it.cat_hung" class="gd-cc-meta">{{ catHungLabel(it.cat_hung) }}</p>
                    <p v-if="it.dieu_can_chu_y" class="gd-cc-meta">⚠ {{ it.dieu_can_chu_y }}</p>
                  </div>
                  <RefBlock v-if="(sec.refs || []).length" kind="cite">{{ sec.refs.join('; ') }}</RefBlock>
                </div>
              </details>
            </div>

            <!-- kind: pairs — KẾT QUẢ: chủ đề + 'hai phái hội tụ/dị biệt' + kết luận plain (tom_tat).
                 CĂN CỨ ẩn: cơ chế đọc-bảng từng phái Tử Vi/Bát Tự (can_cu, giữ Hán). -->
            <div v-else-if="sec.kind === 'pairs'" class="gd-pairs">
              <div v-for="(it, i) in (sec.tom_tat || [])" :key="i" class="gd-td-recon-row">
                <div class="gd-td-recon-h">{{ it.chu_de }}
                  <span class="gd-pairs-tt" :class="it.trang_thai === 'hội tụ' ? 'ok' : 'warn'">{{ it.trang_thai }}</span>
                </div>
                <p v-if="it.ket_luan" class="gd-mini">{{ it.ket_luan }}</p>
              </div>
              <template v-if="!(sec.tom_tat || []).length">
                <div v-for="(it, i) in (sec.items || [])" :key="i" class="gd-td-recon-row">
                  <div class="gd-td-recon-h">{{ it.chu_de }}
                    <span class="gd-pairs-tt" :class="it.trang_thai === 'hội tụ' ? 'ok' : 'warn'">{{ it.trang_thai }}</span>
                  </div>
                  <p v-if="it.tu_vi" class="gd-mini"><span class="gd-td-pill tv">Tử Vi</span> {{ it.tu_vi }}</p>
                  <p v-if="it.bat_tu" class="gd-mini"><span class="gd-td-pill bt">Bát Tự</span> {{ it.bat_tu }}</p>
                </div>
              </template>
              <details v-if="(sec.can_cu || []).length" class="gd-cc">
                <summary class="gd-cc-sum">▸ Căn cứ</summary>
                <div class="gd-cc-body">
                  <div v-for="(it, i) in sec.can_cu" :key="i" class="gd-cc-line">
                    <b v-if="it.chu_de">{{ it.chu_de }}</b>
                    <p v-if="it.tu_vi" class="gd-mini"><span class="gd-td-pill tv">Tử Vi</span> {{ it.tu_vi }}</p>
                    <p v-if="it.bat_tu" class="gd-mini"><span class="gd-td-pill bt">Bát Tự</span> {{ it.bat_tu }}</p>
                  </div>
                </div>
              </details>
            </div>

            <!-- kind: timeline — định thời (tom_tat đã plain; không có can_cu) -->
            <div v-else-if="sec.kind === 'timeline'" class="gd-tl">
              <div v-for="(it, i) in (sec.tom_tat || sec.items || [])" :key="i" class="gd-tl-row"
                   :class="it.loai === 'kích hoạt' ? 'kh' : 'gg'">
                <span class="gd-tl-age">
                  <b v-if="it.start_age != null">{{ it.start_age }}<span v-if="it.end_age != null">–{{ it.end_age }}</span> tuổi</b>
                  <small v-if="it.branch"> · {{ it.branch }}</small>
                </span>
                <span class="gd-tl-tag" :class="it.loai === 'kích hoạt' ? 'ok' : 'warn'">{{ it.loai }}</span>
                <p class="gd-mini">{{ it.mo_ta }}</p>
              </div>
            </div>

            <!-- kind: list — cách cục (tom_tat đã reframe đọc-đồng-dạng; không có can_cu) -->
            <div v-else-if="sec.kind === 'list'" class="gd-list">
              <div v-for="(it, i) in (sec.tom_tat || sec.items || [])" :key="i" class="gd-td-cach" :class="'cc-' + (it.tone || 'trung_tinh')">
                <div class="gd-td-cach-h">
                  <b v-if="it.ten">{{ it.ten }}</b>
                  <span class="gd-td-cach-tag" :class="'cc-' + (it.tone || 'trung_tinh')">{{ toneLabel(it.tone) }}</span>
                </div>
                <p class="gd-mini">{{ it.noi_dung }}</p>
              </div>
              <!-- CĂN CỨ ẩn: tên cách kỹ thuật + Hán-tự (sao khớp) + nguồn. -->
              <details v-if="(sec.can_cu || []).length" class="gd-cc">
                <summary class="gd-cc-sum">▸ Căn cứ</summary>
                <div class="gd-cc-body">
                  <div v-for="(it, i) in (sec.can_cu || [])" :key="i" class="gd-cc-line">
                    <b v-if="it.ten_cach">{{ it.ten_cach }}</b>
                    <p v-if="(it.han_tu || []).length" class="gd-cc-meta">{{ it.han_tu.join('、') }}</p>
                    <RefBlock v-if="it._nguon" kind="cite">{{ it._nguon }}</RefBlock>
                  </div>
                </div>
              </details>
            </div>

            <!-- kind: narration — lời thầy (fetch async qua fetch_action) -->
            <div v-else-if="sec.kind === 'narration'" class="gd-narr">
              <button v-if="!tdNarr && !tdNarrLoading" class="gd-soft-btn" @click="runTinhDuyenNarrate">
                ✍️ Nghe lời thầy luận tình duyên
              </button>
              <p v-if="tdNarrLoading" class="gd-mini">✍️ Thầy đang viết...</p>
              <div v-if="tdNarr" class="gd-tho">{{ tdNarr }}</div>
            </div>

            <!-- kind: cta — phác hoạ (nút + disclaimer) -->
            <div v-else-if="sec.kind === 'cta'" class="gd-ph">
              <p class="gd-ph-disc">
                ⚠️ {{ sec.note || 'Chân dung BIỂU TƯỢNG phản chiếu khí chất cung Phu Thê — KHÔNG phải ảnh người thật bạn sẽ cưới. Không tiên đoán, không cát/hung.' }}
              </p>
              <button v-if="!phOpen && !phRes" class="gd-soft-btn" @click="phOpen = true">🎨 {{ sec.title }} (biểu tượng)</button>
              <div v-if="phOpen && !phRes" class="gd-ph-form">
                <label class="gd-ph-lab">Vùng miền</label>
                <select v-model="phVung" class="gd-in">
                  <option value="bắc">Bắc</option><option value="trung">Trung</option>
                  <option value="nam">Nam</option><option value="tây nguyên">Tây Nguyên</option>
                </select>
                <label class="gd-ph-lab">Dân tộc</label>
                <input v-model="phDanToc" class="gd-in" placeholder="Kinh" />
                <label class="gd-ph-lab">Độ tuổi mong muốn: <b>{{ phDoTuoi }}</b></label>
                <input v-model.number="phDoTuoi" type="range" min="18" max="70" step="1" class="gd-ph-range" />
                <div class="gd-ph-actions">
                  <button class="gd-run gd-ph-run" :disabled="phLoading" @click="runPhacHoa(sec.action)">
                    {{ phLoading ? '⏳ Đang phác họa...' : '🎨 Phác họa (50 xu)' }}
                  </button>
                  <button class="gd-soft-btn" @click="phOpen = false">Đóng</button>
                </div>
              </div>
              <p v-if="phErr" class="gd-err">{{ phErr }}</p>
              <div v-if="phRes" class="gd-ph-res">
                <p v-if="phRes.cached" class="gd-note">♻️ Lượt gần đây — không trừ xu lại (một việc một lần).</p>
                <p v-else-if="phRes.charged_xu" class="gd-note">
                  Đã dùng {{ phRes.charged_xu }} xu<span v-if="phRes.xu_balance != null"> · số dư: {{ phRes.xu_balance }} xu</span>.
                </p>
                <div class="gd-ph-img-wrap">
                  <img v-if="phRes.image_b64" :src="'data:image/png;base64,' + phRes.image_b64"
                       alt="Chân dung biểu tượng người phối ngẫu" class="gd-ph-img" />
                  <div v-else class="gd-ph-noimg">
                    <span class="gd-ph-noimg-icon">🖼️</span>
                    <p class="gd-mini">{{ phRes.image_note || 'Ảnh đang tạo / chưa tạo được — xem hồ sơ tướng mạo bên dưới.' }}</p>
                    <button class="gd-soft-btn" :disabled="phLoading" @click="runPhacHoa(sec.action)">🔁 Thử tạo lại ảnh</button>
                  </div>
                </div>
                <table v-if="phRes.ho_so" class="gd-ph-table">
                  <tbody>
                    <tr v-for="row in phHoSoRows" :key="row.key" v-show="phRes.ho_so[row.key]">
                      <th>{{ row.label }}</th><td>{{ phRes.ho_so[row.key] }}</td>
                    </tr>
                  </tbody>
                </table>
                <RefBlock v-if="phRes.ho_so && phRes.ho_so._nguon" kind="cite">{{ fmtNguon(phRes.ho_so._nguon) }}</RefBlock>
                <p class="gd-ph-disc gd-ph-disc-bottom">
                  ⚖️ {{ phRes.disclaimer || phRes.ho_so?._disclaimer ||
                    'Chân dung BIỂU TƯỢNG phản chiếu khí chất cung Phu Thê — KHÔNG phải ảnh người thật bạn sẽ cưới.' }}
                </p>
                <button class="gd-soft-btn" @click="resetPhacHoa">🎨 Phác họa lại (chọn lại vùng/tuổi)</button>
              </div>
            </div>

            <!-- kind: cta_gieo_que — nút gieo quẻ độc lập -->
            <div v-else-if="sec.kind === 'cta_gieo_que'" class="gd-gieo-cta">
              <p class="gd-note">Gieo một quẻ Mai Hoa cho câu hỏi quyết định — soi tâm, không cát/hung (một việc một quẻ).</p>
              <button v-if="gqOpen !== -100" class="gd-soft-btn" @click="openGieo(-100, '')">🔮 Gieo quẻ quyết định</button>
              <div v-else class="gd-gieo-box">
                <textarea v-model="gqCauHoi" rows="2" class="gd-in gd-gieo-ta"
                          placeholder="Viết rõ câu hỏi quyết định của bạn (một việc — một quẻ)"></textarea>
                <div class="gd-gieo-actions">
                  <button class="gd-run gd-gieo-run" :disabled="gqLoading || !gqCauHoi.trim()" @click="runGieoQue(-100)">
                    {{ gqLoading ? '⏳ Đang gieo...' : '🔮 Gieo quẻ' }}
                  </button>
                  <button class="gd-soft-btn" @click="closeGieo">Đóng</button>
                </div>
                <p v-if="gqErr" class="gd-err">{{ gqErr }}</p>
              </div>
              <div v-if="gqRes && gqResFor === -100" class="gd-que">
                <p class="gd-que-cauhoi">“{{ gqRes.cau_hoi }}”</p>
                <div class="gd-que-row">
                  <div class="gd-que-cell"><span class="gd-que-tag">Quẻ chính</span><b>{{ gqRes.que_chinh?.ten_que }}</b></div>
                  <div class="gd-que-cell"><span class="gd-que-tag">Quẻ hỗ</span><b>{{ gqRes.que_ho?.ten_que }}</b></div>
                  <div class="gd-que-cell"><span class="gd-que-tag">Quẻ biến</span><b>{{ gqRes.que_bien?.ten_que }}</b></div>
                  <div class="gd-que-cell"><span class="gd-que-tag">Hào động</span><b>hào {{ gqRes.hao_dong }}</b></div>
                </div>
                <div v-if="gqRes.the_dung" class="gd-que-td">
                  <p v-if="gqRes.the_dung.doc_dong_dang" class="gd-do-text">{{ gqRes.the_dung.doc_dong_dang }}</p>
                </div>
                <p v-if="gqRes._paradigm" class="gd-para">⚖️ {{ gqRes._paradigm }}</p>
              </div>
            </div>

            <!-- kind: refs — nguồn (fallback khi mac_dinh_an=false; thường gập ở NHÁNH A) -->
            <ul v-else-if="sec.kind === 'refs'" class="gd-refs">
              <li v-for="(s, i) in (sec.tom_tat || sec.items || [])" :key="i">{{ s }}</li>
            </ul>
            </div><!-- /NHÁNH B -->

          </template>

          <!-- disclaimer paradigm cuối (từ meta) -->
          <p v-if="tdRes.display?.meta?.disclaimer" class="gd-para">⚖️ {{ tdRes.display.meta.disclaimer }}</p>
        </template>

      </div>
    </section>

    <!-- CHẾ ĐỘ ĐÃ CÓ ĐÔI: Xem tuổi đôi lứa -->
    <section v-if="mode === 'cap'" class="gd-tool">
      <h3>🔮 Xem tuổi đôi lứa — ba hệ</h3>
      <p class="gd-tool-sub">Nhập lá số của bạn và một lá số khác. Hệ thống soi Tử Vi · Bát Tự · Kinh Dịch, chấm độ <em>tương ứng</em> và gợi ý <strong>gia quy</strong>.</p>
      <div class="gd-form">
        <div class="gd-person">
          <h4>Người 1 (bạn)</h4>
          <PersonPicker v-model="b1" label="Chọn hồ sơ" @picked="p => { n1 = p.name || n1; g1 = p.gender || g1; }" />
          <input v-model="n1" placeholder="Tên (tự điền khi chọn hồ sơ)" class="gd-in" />
          <select v-model="g1" class="gd-in"><option value="nam">Nam</option><option value="nữ">Nữ</option></select>
        </div>
        <div class="gd-heart">💞</div>
        <div class="gd-person">
          <h4>Người 2</h4>
          <PersonPicker v-model="b2" label="Chọn hồ sơ" @picked="p => { n2 = p.name || n2; g2 = p.gender || g2; }" />
          <input v-model="n2" placeholder="Tên (tự điền khi chọn hồ sơ)" class="gd-in" />
          <select v-model="g2" class="gd-in"><option value="nam">Nam</option><option value="nữ">Nữ</option></select>
        </div>
      </div>
      <button class="gd-run" :disabled="!b1 || !b2 || loading" @click="run">
        {{ loading ? '⏳ Đang soi ba hệ...' : '✨ Xem tương ứng' }}
      </button>
      <p v-if="err" class="gd-err" role="alert">{{ err }}</p>

      <!-- Kết quả -->
      <div v-if="res" class="gd-result">
        <div class="gd-score">
          <div class="gd-score-num">{{ res.diem_tong }}<span>/100</span></div>
          <div class="gd-score-muc">{{ res.muc }}</div>
        </div>

        <div class="gd-truc" :class="res.truc_cuong_nhu.ung_nhau ? 'ung' : 'chua'">
          <strong>Trục Cương–Nhu:</strong>
          {{ res.ten1 }} <b>{{ res.truc_cuong_nhu.xu_huong_1 }}</b> ·
          {{ res.ten2 }} <b>{{ res.truc_cuong_nhu.xu_huong_2 }}</b>
          {{ res.truc_cuong_nhu.ung_nhau ? '→ ỨNG NHAU ✓' : '' }}
          <div class="gd-truc-gt">{{ res.truc_cuong_nhu.giai_thich }}</div>
        </div>

        <div class="gd-he">
          <span>Tử Vi <b>{{ res.tu_vi.diem }}</b></span>
          <span>Bát Tự <b>{{ res.bat_tu.diem }}</b></span>
          <span>Kinh Dịch <b>{{ res.ha_lac.diem }}</b></span>
        </div>

        <div class="gd-cols">
          <div class="gd-col khoa">
            <h5>🔑 Khóa duyên</h5>
            <ul><li v-for="(k,i) in res.khoa_duyen" :key="i">{{ k }}</li></ul>
          </div>
          <div class="gd-col giu">
            <h5>🛠 Chỗ phải giữ</h5>
            <ul><li v-for="(c,i) in res.cho_phai_giu" :key="i">{{ c }}</li></ul>
          </div>
        </div>

        <div class="gd-giaquy">
          <h5>📜 Gia quy gợi ý cho hai bạn</h5>
          <ol><li v-for="(g,i) in res.gia_quy" :key="i">{{ g }}</li></ol>
        </div>

        <div v-if="res.nghe_nghiep" class="gd-card">
          <h5>💼 Nghề nghiệp đôi bên</h5>
          <p class="gd-mini"><b>{{ res.ten1 }}</b> ({{ res.nghe_nghiep.nguoi1.thien_huong }}): {{ (res.nghe_nghiep.nguoi1.nghe || []).join('; ') }}</p>
          <p class="gd-mini"><b>{{ res.ten2 }}</b> ({{ res.nghe_nghiep.nguoi2.thien_huong }}): {{ (res.nghe_nghiep.nguoi2.nghe || []).join('; ') }}</p>
          <p class="gd-note">{{ res.nghe_nghiep.doi_ben }}</p>
        </div>
        <div v-if="res.con_cai" class="gd-card" :class="{ 'gd-hit': res.con_cai.khop }">
          <h5>👶 Con cái có khớp không</h5>
          <p class="gd-mini">Cung Con Cái: {{ res.ten1 }} ở {{ res.con_cai.chi_nguoi1 }} · {{ res.ten2 }} ở {{ res.con_cai.chi_nguoi2 }}
            <b v-if="res.con_cai.quan_he"> ({{ res.con_cai.quan_he }})</b></p>
          <p class="gd-note">{{ res.con_cai.ghi_chu }}</p>
        </div>

        <div v-if="res.nam_hop_cuoi && res.nam_hop_cuoi.nam.length" class="gd-card">
          <h5>📅 Năm hợp cưới ({{ res.nam_hop_cuoi.tu_nam }}–{{ res.nam_hop_cuoi.den_nam }})</h5>
          <div class="gd-years">
            <span v-for="(y,i) in res.nam_hop_cuoi.nam" :key="i" class="gd-year" :class="{ dam: y.ca_hai }">
              <b>{{ y.nam }}</b> <small>{{ y.ca_hai ? '⭐ cả hai' : 'một người' }}</small>
            </span>
          </div>
          <p class="gd-note">{{ res.nam_hop_cuoi.ghi_chu }}</p>
        </div>

        <div class="gd-share">
          <button class="gd-soft-btn" @click="shareCard(res.ten1+' 💞 '+res.ten2, res.muc, 'Trục cương–nhu: '+(res.truc_cuong_nhu.ung_nhau?'ứng nhau ✓':'cần dung hòa'), res.diem_tong)">📤 Tạo thẻ chia sẻ</button>
        </div>

        <details class="gd-guide">
          <summary>📖 Hướng dẫn đọc kết quả (đọc trước khi tin)</summary>
          <ul><li v-for="(h,i) in res.huong_dan" :key="i">{{ h }}</li></ul>
          <p class="gd-para">⚖️ {{ res.paradigm }}</p>
        </details>
      </div>

      <!-- #55 — Hôn nhân – Gia đình (song phái): Bát Tự THỂ × Tử Vi DỤNG, 12 khía cạnh.
           Khung dựng sẵn (Anh duyệt 2026-06-19) — nối vào luận sâu (30 xu) của chính bạn. -->
      <details class="gd-songphai">
        <summary>🀄 Hôn nhân – Gia đình (song phái) · 12 khía cạnh — luận sâu</summary>
        <p class="gd-tool-sub">
          Hợp nhất <b>Bát Tự (THỂ — bạn là ai)</b> và <b>Tử Vi (DỤNG — bạn vận hành điều gì)</b>
          trên <b>lá số của chính bạn</b>. Hai phái cùng hướng → <em>đồng hướng</em> (tin cao);
          lệch hướng → <em>khác hướng</em> (giữ cả hai, thận trọng). Mệnh là động từ — không bói cát/hung.
        </p>
        <div class="gd-sp-grid">
          <div v-for="a in songPhaiAspects" :key="a.id" class="gd-sp-cell"
               :class="spResult ? ('c-' + (spById[a.id]?.concord || 'mot')) : ''">
            <div class="gd-sp-head">
              <span class="gd-sp-id">{{ a.id }}</span>
              <span class="gd-sp-ten">{{ a.ten }}</span>
              <span class="gd-sp-lead" :class="a.lead">{{ a.lead === 'bat_tu' ? 'Bát Tự' : 'Tử Vi' }}</span>
            </div>
            <div v-if="spResult && spById[a.id]" class="gd-sp-body">
              <span class="gd-sp-concord">{{ concordLabel(spById[a.id].concord) }}</span>
              <p class="gd-sp-read">{{ spById[a.id].lead_reading }}</p>
              <p v-if="spById[a.id].cross_reading" class="gd-sp-cross">↔ {{ spById[a.id].cross_reading }}</p>
              <small v-if="spById[a.id].unsourced" class="gd-sp-uns">chưa có nguồn corpus</small>
            </div>
            <div v-else class="gd-sp-body gd-sp-skel">
              <span class="gd-sp-concord">—</span>
              <p class="gd-sp-read">Mở luận để soi khía cạnh này.</p>
            </div>
          </div>
        </div>
        <button class="gd-run gd-sp-open" :disabled="spLoading" @click="openSongPhai">
          {{ spLoading ? '⏳ Đang luận...' : '🔓 Mở luận sâu (30 xu)' }}
        </button>
        <p v-if="spErr" class="gd-err">{{ spErr }}</p>
        <p v-if="spResult && spResult.cached" class="gd-note">♻️ Lượt hỏi gần đây — không trừ xu lại (một việc một lần).</p>
        <p v-if="spResult" class="gd-para">⚖️ {{ spResult.paradigm }}</p>
      </details>
    </section>

    <section class="gd-base-rate" data-test="gieo-duyen-base-rate-note" aria-label="Lưu ý thực chứng ghép cặp">
      <p class="gd-br-copy">
        <em>Lưu ý thực chứng (10.000 cặp &amp; 600 lá):</em> Phép chấm cặp đạt đối xứng tuyệt đối
        (<code>0,00%</code> lệch khi đổi thứ tự hai người); mức lệch nhịp mạnh nhất chỉ chiếm
        <code>2,82%</code> cặp (<code>1,00%</code> nữ, <code>2,00%</code> nam); cờ giáp ranh ở mức
        <code>35,67%</code> (<code>214/600</code> lá). Đối chiếu song phái Bát Tự × Tử Vi báo trung thực
        <em>một phía</em> khi thiếu tín hiệu thay vì gán đồng thuận giả.
      </p>
      <p class="gd-br-pdf">
        Ấn phẩm nghiên cứu mở:
        <a
          data-test="gieo-duyen-pdf-link"
          href="/api/library/restored-books/tinh-duyen-lien-mon-thuc-chung-tong-hop/export-pdf"
          target="_blank"
          rel="noopener noreferrer"
        >Tình Duyên &amp; Kiểm Định Liên Môn Thực Chứng v1.0 (PDF)</a>
      </p>
    </section>

    <details class="gd-book-toggle">
      <summary>📖 Đọc sách <b>"Gieo Duyên"</b> — đúc kết đầy đủ qua 3 hệ (một ca điển hình)</summary>
      <article class="gd-body reading-surface" v-html="rendered"></article>
      <p class="gd-foot">Cuốn sách là đúc kết của một ca điển hình. Công cụ phía trên áp cùng phương pháp cho lá số bất kỳ — đọc đồng dạng, không bói toán.</p>
    </details>
  </div>
</template>

<script setup>
import { kemMui } from "../lib/dongHo.js";
import { loiDeHieu, sangMuc } from "../lib/loiDeHieu.js";
import { computed, ref, h, onMounted } from "vue";
import manuscript from "../content/gieo-duyen.md?raw";
import { activeBirthDatetime, activePerson } from "../stores/userDataStore.js";
import RefBlock from "./RefBlock.vue";
import PersonPicker from "./PersonPicker.vue";
import { kemTuHoaPhai, tenPhaiDangChon } from "../composables/useTuHoaPhai.js";
import { authReady, currentPerson, isAuthenticated, sessionToken } from "../stores/authStore.js";
import { parseBirthSlug } from "../composables/useBirthShare.js";
import { tuviPersonName, tuviPersonBirth } from "../stores/tuviPersonStore.js";

const props = defineProps({
  gender: { type: String, default: "" },
});

const mode = ref("tim");  // 'tim' | 'cap' | 'so' | 'tinh'

// Icon tiêu đề section: map tên Tabler (display.py) → emoji nhẹ (không thêm dep).
const _ICONS = {
  gauge: "🎯", messages: "💬", users: "🏯", "arrows-shuffle": "⇄",
  clock: "📅", recycle: "📐", "stack-2": "📚", quote: "✍️",
  palette: "🎨", "yin-yang": "🔮", book: "📚",
};
const TablerIcon = (props) => h("span", { class: "gd-sec-ic" }, _ICONS[props.name] || "");
TablerIcon.props = ["name"];

// Sections từ lớp trình bày dùng chung (build_display backend). [] nếu chưa có.
const tdSections = computed(() => tdRes.value?.display?.sections || []);

function toneLabel(t) {
  return t === "the_manh" ? "✓ thế mạnh" : t === "can_chu_y" ? "⚠ cần chú ý" : "• trung tính";
}
// cap_do: KẾT QUẢ lấy từ tom_tat (mức + lộ trình + nguyên tắc, plain — đã strip Hán),
// fallback sang data cũ nếu backend chưa gửi tom_tat (không vỡ contract).
function cdt(sec) {
  return sec?.tom_tat || sec?.data || {};
}
function fmtRank(y) {
  if (y == null) return "";
  if (typeof y === "string") return y;
  if (typeof y === "object") {
    return [y.ten_buoc, y.luan_tom].filter(Boolean).join(" — ") || JSON.stringify(y);
  }
  return String(y);
}

function friendlyGdError(status, d, fallback) {
  if (status === 429 || d?.error === "rate_limited") return loiDeHieu(429);
  if (status >= 500 || !status) return loiDeHieu(status);
  const raw = typeof d?.detail === "string" ? d.detail : (typeof d?.error === "string" ? d.error : "");
  return raw || fallback;
}

// Auth headers (cookie session + token), giống tuviPersonStore.
function _authHeaders() {
  const h = { "Content-Type": "application/json" };
  if (sessionToken.value) h["X-Session-Token"] = sessionToken.value;
  return h;
}

// ── Chế độ TÌNH DUYÊN — đọc trên lá số của chính bạn ──
const tdLoading = ref(false); const tdRes = ref(null); const tdErr = ref("");
const tdNarr = ref(""); const tdNarrLoading = ref(false);
const tdWho = computed(() => tuviPersonName?.value || "");
const tdBirth = computed(() => (tuviPersonBirth?.value || "").slice(0, 16).replace("T", " "));

function _normalizeTdGender(raw) {
  const g = String(raw || "").trim().toLowerCase();
  if (g === "nữ" || g === "nu" || g === "f") return "nữ";
  if (g === "nam" || g === "m") return "nam";
  return "";
}

function _genderFromUrl() {
  if (typeof window === "undefined") return "";
  try {
    const params = new URLSearchParams(window.location.search || "");
    const direct = _normalizeTdGender(params.get("gender"));
    if (direct) return direct;
    const birthRaw = params.get("birth");
    if (birthRaw) return _normalizeTdGender(parseBirthSlug(birthRaw, null)?.gender);
  } catch (_) {}
  return "";
}

const tdGender = computed(() => {
  const fromProp = _normalizeTdGender(props.gender);
  if (fromProp) return fromProp;
  const fromActive = _normalizeTdGender(activePerson?.value?.gender);
  if (fromActive) return fromActive;
  const fromCurrent = _normalizeTdGender(currentPerson?.value?.gender);
  if (fromCurrent) return fromCurrent;
  if (!activePerson?.value && !currentPerson?.value) return _genderFromUrl();
  return "";
});

const tdHeading = computed(() => {
  if (tdGender.value === "nam") return "💍 Nam mệnh — Tình duyên";
  if (tdGender.value === "nữ") return "💍 Nữ mệnh — Tình duyên";
  return "💍 Tình duyên";
});

function fmtNguon(n) {
  if (!n) return "";
  if (typeof n === "string") return n;
  if (Array.isArray(n)) return n.map(fmtNguon).filter(Boolean).join("; ");
  if (typeof n === "object") {
    return [n.sach, n.title, n.quyen, n.trang, n.chuong, n.ghi_chu]
      .filter(Boolean).join(" · ") || JSON.stringify(n);
  }
  return String(n);
}

function catHungLabel(c) {
  return c === "the_manh" ? "✓ thế mạnh" : c === "diem_can_chu_y" ? "⚠ cần chú ý" : "• trung tính";
}

async function runTinhDuyen() {
  if (authReady.value && !isAuthenticated.value) {
    tdErr.value = "Đăng nhập để xem tình duyên trên lá số của bạn.";
    return;
  }
  tdLoading.value = true; tdErr.value = ""; tdRes.value = null; tdNarr.value = "";
  try {
    const r = await fetch("/api/cross-paradigm/tinh-duyen", {
      method: "POST",
      headers: _authHeaders(),
      credentials: "include",
      body: JSON.stringify({ person_key: "self" }),
    });
    let d = null;
    try { d = await r.json(); } catch (_) { d = null; }
    if (r.status === 401) { tdErr.value = "Đăng nhập để xem tình duyên trên lá số của bạn."; return; }
    if (r.status === 402) {
      const need = (d && (d.detail?.need_xu ?? d.need_xu ?? d.required_xu)) || 30;
      const have = d && (d.detail?.xu_balance ?? d.xu_balance);
      tdErr.value = `Không đủ xu — cần ${need} xu để xem tình duyên` +
        (have != null ? ` (bạn đang có ${have} xu).` : ".") + " Mở ví để điểm danh nhận xu hoặc nhập mã quà.";
      return;
    }
    if (r.status === 422) { tdErr.value = "Cần cập nhật giờ sinh của bạn trước khi xem."; return; }
    if (!r.ok) { tdErr.value = friendlyGdError(r.status, d, "Không xem được, thử lại."); return; }
    tdRes.value = d;
  } catch (e) {
    tdErr.value = "Lỗi kết nối, thử lại.";
  } finally {
    tdLoading.value = false;
  }
}

async function runTinhDuyenNarrate() {
  // Narrate optional — lỗi KHÔNG làm vỡ UI.
  tdNarrLoading.value = true; tdNarr.value = "";
  try {
    const r = await fetch("/api/cross-paradigm/tinh-duyen/narrate", {
      method: "POST",
      headers: _authHeaders(),
      credentials: "include",
      body: JSON.stringify({ person_key: "self" }),
    });
    const d = await r.json().catch(() => null);
    if (r.ok && d && d.narration) tdNarr.value = d.narration;
    else tdNarr.value = "";
  } catch (e) {
    tdNarr.value = "";
  } finally {
    tdNarrLoading.value = false;
  }
}

// ── 🎨 Phác hoạ người phối ngẫu (chân dung BIỂU TƯỢNG — Iron #4/#6/#8) ──
// KHÔNG phải ảnh người thật sẽ cưới: là hình tượng hoá KHÍ CHẤT cung Phu Thê.
const phOpen = ref(false);
const phVung = ref("bắc");
const phDanToc = ref("Kinh");
const phDoTuoi = ref(30);
const phLoading = ref(false);
const phRes = ref(null);
const phErr = ref("");

const phHoSoRows = [
  { key: "gioi_tinh_phoi_ngau", label: "Giới tính" },
  { key: "khuon_mat", label: "Khuôn mặt" },
  { key: "dang_nguoi", label: "Dáng người" },
  { key: "chieu_cao", label: "Chiều cao" },
  { key: "da", label: "Nước da" },
  { key: "mat", label: "Ánh mắt" },
  { key: "mui", label: "Mũi" },
  { key: "mieng", label: "Miệng" },
  { key: "toc", label: "Tóc" },
  { key: "nghe", label: "Nghề" },
  { key: "phong_cach", label: "Phong cách" },
  { key: "bieu_cam", label: "Thần thái" },
  { key: "moi_truong", label: "Bối cảnh" },
];

function resetPhacHoa() {
  phRes.value = null; phErr.value = ""; phOpen.value = true;
}

async function runPhacHoa(action) {
  phLoading.value = true; phErr.value = "";
  try {
    const r = await fetch(action || "/api/cross-paradigm/tinh-duyen/phac-hoa", {
      method: "POST",
      headers: _authHeaders(),
      credentials: "include",
      body: JSON.stringify({
        person_key: "self",
        vung_mien: phVung.value,
        dan_toc: (phDanToc.value || "Kinh").trim(),
        do_tuoi: String(phDoTuoi.value),
      }),
    });
    let d = null;
    try { d = await r.json(); } catch (_) { d = null; }
    if (r.status === 401) { phErr.value = "Đăng nhập để phác họa trên lá số của bạn."; return; }
    if (r.status === 402) {
      const need = (d && (d.detail?.need_xu ?? d.need_xu ?? d.required_xu)) || 50;
      const have = d && (d.detail?.xu_balance ?? d.xu_balance);
      phErr.value = `Không đủ xu — cần ${need} xu để phác họa` +
        (have != null ? ` (bạn đang có ${have} xu).` : ".") + " Mở ví để điểm danh nhận xu hoặc nhập mã quà.";
      return;
    }
    if (r.status === 422) { phErr.value = "Cần cập nhật giờ sinh của bạn trước khi phác họa."; return; }
    if (!r.ok) { phErr.value = friendlyGdError(r.status, d, "Không phác họa được, thử lại."); return; }
    phRes.value = d;
    phOpen.value = false;
  } catch (e) {
    phErr.value = "Lỗi kết nối, thử lại.";
  } finally {
    phLoading.value = false;
  }
}

// ── Hỏi–đáp theo tuổi: badge hệ + gieo quẻ quyết định ──
function heLabel(he) {
  return he === "bat_tu" ? "Bát Tự" : he === "mai_hoa" ? "Mai Hoa" : "Tử Vi";
}

const gqOpen = ref(-1);        // index câu đang mở ô gieo quẻ
const gqCauHoi = ref("");
const gqLoading = ref(false);
const gqErr = ref("");
const gqRes = ref(null);
const gqResFor = ref(-1);      // index câu mà kết quả quẻ thuộc về

function openGieo(i, prefill) {
  gqOpen.value = i;
  gqErr.value = "";
  if (gqResFor.value !== i) { gqRes.value = null; gqResFor.value = -1; }
  if (!gqCauHoi.value.trim()) gqCauHoi.value = prefill || "";
}
function closeGieo() { gqOpen.value = -1; gqErr.value = ""; }

async function runGieoQue(i) {
  const cauHoi = gqCauHoi.value.trim();
  if (!cauHoi) { gqErr.value = "Viết câu hỏi quyết định trước khi gieo (không nghi không bói)."; return; }
  gqLoading.value = true; gqErr.value = "";
  try {
    const r = await fetch("/api/cross-paradigm/tinh-duyen/gieo-que", {
      method: "POST",
      headers: _authHeaders(),
      credentials: "include",
      body: JSON.stringify({ cau_hoi: cauHoi }),
    });
    const d = await r.json().catch(() => null);
    if (r.status === 401) { gqErr.value = "Đăng nhập để gieo quẻ."; return; }
    if (r.status === 422) {
      const msg = typeof d?.detail === "string" ? d.detail : (typeof d?.error === "string" ? d.error : "");
      gqErr.value = msg || "Thiếu câu hỏi — một câu một quẻ.";
      return;
    }
    if (!r.ok) { gqErr.value = friendlyGdError(r.status, d, "Không gieo được, thử lại."); return; }
    gqRes.value = d;
    gqResFor.value = i;
    gqOpen.value = -1;  // thu ô nhập, hiện kết quả (một việc một lần)
  } catch (e) {
    gqErr.value = "Lỗi kết nối, thử lại.";
  } finally {
    gqLoading.value = false;
  }
}

// 4 bước đoán quẻ -> mảng theo thứ tự để render
function bonBuocList(bb) {
  if (!bb) return [];
  const order = ["buoc_1_loi_que_hao", "buoc_2_the_dung", "buoc_3_ngoai_ung", "buoc_4_tu_the"];
  const out = [];
  for (const k of order) {
    const b = bb[k];
    if (!b) continue;
    out.push({
      ten: b.ten,
      huong_doc: b.huong_doc,
      cau_hoi_cho_user: b.cau_hoi_cho_user,
    });
  }
  return out;
}

// ── Luận chi tiết: nhóm xếp hạng yếu tố ──
const xepHangGroups = [
  { key: "truc_tiep", label: "Trực tiếp", icon: "🎯" },
  { key: "gian_tiep", label: "Gián tiếp", icon: "🔗" },
  { key: "tiem_an", label: "Tiềm ẩn", icon: "🌫" },
];
function fmtYeuTo(y) {
  if (y == null) return "";
  if (typeof y === "string") return y;
  if (typeof y === "object") {
    return [y.ten || y.yeu_to || y.ten_buoc, y.luan || y.mo_ta || y.ghi_chu]
      .filter(Boolean).join(" — ") || JSON.stringify(y);
  }
  return String(y);
}

// Món 2: lời văn ấm
const dtho = ref(""); const dthoLoading = ref(false);
async function runDuyenTho() {
  if (!db.value) return;
  if (authReady.value && !isAuthenticated.value) {
    dtho.value = "Bạn cần đăng nhập để nghe lời tâm tình về duyên của bạn.";
    return;
  }
  dthoLoading.value = true; dtho.value = "";
  try {
    const r = await fetch("/api/tu-vi/duyen-tho", {
      method: "POST",
      headers: _authHeaders(),
      credentials: "include",
      body: JSON.stringify(kemTuHoaPhai(kemMui({ birth: db.value, gender: dg.value }))),
    });
    if (r.status === 401) {
      dtho.value = "Bạn cần đăng nhập để nghe lời tâm tình về duyên của bạn.";
      return;
    }
    const d = await r.json().catch(() => ({}));
    if (!r.ok) {
      dtho.value = (r.status === 429 || d?.error === "rate_limited")
        ? loiDeHieu(429)
        : (r.status >= 500 || !r.status
          ? loiDeHieu(r.status)
          : (d?.narrative || "Hiện chưa tạo được lời tâm tình. Vui lòng thử lại sau ít phút."));
      return;
    }
    dtho.value = d?.narrative || "Hiện chưa tạo được lời tâm tình. Vui lòng thử lại sau ít phút.";
  } catch (e) { dtho.value = "Lỗi kết nối."; } finally { dthoLoading.value = false; }
}

// Món 1: so nhiều người
const soMe = ref({ ten: "", birth: "", gender: "nam" });
const soOthers = ref([{ ten: "", birth: "", gender: "nữ" }, { ten: "", birth: "", gender: "nữ" }]);
const soRes = ref(null); const soLoading = ref(false); const soErr = ref("");
function addOther() { if (soOthers.value.length < 8) soOthers.value.push({ ten: "", birth: "", gender: "nữ" }); }
function rmOther(i) { soOthers.value.splice(i, 1); }
async function runSoSanh() {
  if (!soMe.value.birth) { soErr.value = "Nhập lá số của bạn."; return; }
  const others = soOthers.value.filter(o => o.birth);
  if (!others.length) { soErr.value = "Nhập ít nhất 1 người để so."; return; }
  if (authReady.value && !isAuthenticated.value) {
    soErr.value = "Bạn cần đăng nhập để so sánh duyên nhiều người.";
    return;
  }
  soLoading.value = true; soErr.value = ""; soRes.value = null;
  try {
    const r = await fetch("/api/tu-vi/so-sanh-duyen", {
      method: "POST",
      headers: _authHeaders(),
      credentials: "include",
      body: JSON.stringify(kemTuHoaPhai({ me: kemMui(soMe.value), others: others.map((o) => kemMui(o)) })),
    });
    if (r.status === 401) {
      soErr.value = "Bạn cần đăng nhập để so sánh duyên nhiều người.";
      return;
    }
    const d = await r.json().catch(() => ({}));
    if (!r.ok) {
      soErr.value = friendlyGdError(r.status, d, "Hiện chưa so sánh được duyên. Vui lòng thử lại sau ít phút.");
      return;
    }
    if (d?.error) soErr.value = friendlyGdError(r.status, d, "Hiện chưa so sánh được duyên. Vui lòng thử lại sau ít phút."); else soRes.value = d;
  } catch (e) { soErr.value = "Lỗi kết nối."; } finally { soLoading.value = false; }
}

// Món 4: thẻ chia sẻ (SVG → tải ảnh)
function shareCard(title, line1, line2, score) {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="600" height="315" viewBox="0 0 600 315">
    <defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#fbf6eb"/><stop offset="1" stop-color="#f3ead6"/></linearGradient></defs>
    <rect width="600" height="315" fill="url(#g)"/>
    <rect x="12" y="12" width="576" height="291" rx="18" fill="none" stroke="#c5a882" stroke-width="2"/>
    <text x="300" y="70" text-anchor="middle" font-family="Georgia,serif" font-size="30" fill="#9e3a26">💞 Gieo Duyên</text>
    <text x="300" y="108" text-anchor="middle" font-family="sans-serif" font-size="16" fill="#7c2b1c">${_esc(title)}</text>
    ${score != null ? `<text x="300" y="185" text-anchor="middle" font-family="Georgia,serif" font-size="64" font-weight="bold" fill="#9e3a26">${score}<tspan font-size="22" fill="#765010">/100</tspan></text>` : ""}
    <text x="300" y="${score != null ? 230 : 175}" text-anchor="middle" font-family="sans-serif" font-size="15" fill="#433221">${_esc(line1)}</text>
    <text x="300" y="${score != null ? 256 : 205}" text-anchor="middle" font-family="sans-serif" font-size="13" fill="#5e4650">${_esc(line2)}</text>
    <text x="300" y="292" text-anchor="middle" font-family="sans-serif" font-size="11" fill="#6f573d">kinhdich.online · đọc đồng dạng, không bói toán</text>
  </svg>`;
  const img = new Image();
  const blob = new Blob([svg], { type: "image/svg+xml" });
  const url = URL.createObjectURL(blob);
  img.onload = () => {
    const c = document.createElement("canvas"); c.width = 1200; c.height = 630;
    const ctx = c.getContext("2d"); ctx.scale(2, 2); ctx.drawImage(img, 0, 0);
    URL.revokeObjectURL(url);
    c.toBlob((b) => {
      const a = document.createElement("a");
      a.href = URL.createObjectURL(b); a.download = "gieo-duyen.png"; a.click();
    });
  };
  img.src = url;
}
function _esc(s) { return String(s || "").slice(0, 80).replace(/[<>&]/g, ""); }

// ── Chế độ ĐANG TÌM: Duyên của tôi ──
const dn = ref(""); const db = ref(""); const dg = ref("nam");
const dloading = ref(false); const dres = ref(null); const derr = ref("");
async function runDuyen() {
  if (!db.value) {
    derr.value = "Vui lòng chọn hồ sơ hoặc nhập ngày sinh ở tab Hồ sơ trước khi xem duyên.";
    return;
  }
  dloading.value = true; derr.value = ""; dres.value = null;
  try {
    const r = await fetch("/api/tu-vi/duyen", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify(kemTuHoaPhai(kemMui({ birth: db.value, gender: dg.value }))),
    });
    const d = await r.json().catch(() => ({}));
    if (!r.ok || d?.error) derr.value = friendlyGdError(r.status, d, "Không lập được lá số, vui lòng kiểm tra lại thông tin ngày giờ sinh."); else dres.value = d;
  } catch (e) { derr.value = "Lỗi kết nối, thử lại."; } finally { dloading.value = false; }
}

// ── Công cụ Xem tuổi đôi lứa ──
const n1 = ref(""); const b1 = ref(""); const g1 = ref("nam");
const n2 = ref(""); const b2 = ref(""); const g2 = ref("nữ");
const loading = ref(false); const res = ref(null); const err = ref("");

onMounted(() => {
  // prefill lá số người dùng nếu đã đăng nhập / có active person
  const bd = activeBirthDatetime?.value;
  if (bd) { b1.value = String(bd).slice(0, 16); db.value = String(bd).slice(0, 16); }
  const p = activePerson?.value;
  if (p?.name) { n1.value = p.name; dn.value = p.name; }
  if (p?.gender) {
    const gg = p.gender === "nữ" || p.gender === "nu" || p.gender === "F" ? "nữ" : "nam";
    g1.value = gg; dg.value = gg;
  }
});

async function run() {
  if (!b1.value || !b2.value) return;
  loading.value = true; err.value = ""; res.value = null;
  try {
    const r = await fetch("/api/tu-vi/hop-hon", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify(kemTuHoaPhai(kemMui({
        birth1: b1.value, gender1: g1.value, ten1: n1.value || "Người 1",
        birth2: b2.value, gender2: g2.value, ten2: n2.value || "Người 2",
      }))),
    });
    const d = await r.json().catch(() => ({}));
    if (!r.ok || d?.error) { err.value = friendlyGdError(r.status, d, "Không xem được hợp hôn, vui lòng thử lại sau ít phút."); } else { res.value = d; }
  } catch (e) { err.value = "Lỗi kết nối, thử lại."; } finally { loading.value = false; }
}

// #55 — Hôn nhân song phái (12 khía cạnh). Ma trận đồng bộ engine
// engine/cross_paradigm/hon_nhan_song_phai.ASPECTS — KHUNG dựng sẵn, cắm dữ liệu khi mở luận.
const songPhaiAspects = [
  { id: 1, ten: "Tính cách / khí chất phối ngẫu", lead: "tu_vi" },
  { id: 2, ten: "Chất lượng hôn nhân tổng thể", lead: "tu_vi" },
  { id: 3, ten: "Ứng kỳ (khoảng kích hoạt quan hệ)", lead: "tu_vi" },
  { id: 4, ten: "Năng lượng tương tác hợp / khắc", lead: "bat_tu" },
  { id: 5, ten: "'Cao thấp' / lực của Thê tinh", lead: "bat_tu" },
  { id: 6, ten: "Hợp đôi (hai người)", lead: "bat_tu" },
  { id: 7, ten: "Điểm căng quan hệ (xa cách / biến động)", lead: "tu_vi" },
  { id: 8, ten: "Con cái — cách nuôi dưỡng / truyền tính", lead: "tu_vi" },
  { id: 9, ten: "Cha mẹ / anh chị em", lead: "bat_tu" },
  { id: 10, ten: "Tâm lý / EQ hôn nhân (khí số)", lead: "tu_vi" },
  { id: 11, ten: "Tài sản chung / kinh tế gia đình", lead: "bat_tu" },
  { id: 12, ten: "Định khắc giờ sinh (định bàn)", lead: "tu_vi" },
];
const spLoading = ref(false); const spResult = ref(null); const spErr = ref("");
const spById = computed(() => {
  const m = {};
  for (const k of (spResult.value?.khia_canh || [])) m[k.id] = k;
  return m;
});
function concordLabel(c) {
  return c === "đồng_tham" ? "✓ đồng hướng" : c === "dị_tham" ? "⚠ khác hướng" : "• một phía";
}
async function openSongPhai() {
  if (authReady.value && !isAuthenticated.value) {
    spErr.value = "Đăng nhập để mở luận sâu trên lá số của bạn.";
    return;
  }
  spLoading.value = true; spErr.value = "";
  try {
    const r = await fetch("/api/cross-paradigm/hon-nhan", {
      method: "POST",
      headers: _authHeaders(),
      credentials: "include",
      body: JSON.stringify({ person_key: "self" }),
    });
    if (r.status === 401) { spErr.value = "Đăng nhập để mở luận sâu trên lá số của bạn."; return; }
    if (r.status === 402) { spErr.value = "Không đủ xu (cần 30 xu). Mở ví để điểm danh nhận xu hoặc nhập mã quà."; return; }
    if (r.status === 422) { spErr.value = "Cần cập nhật giờ sinh của bạn trước khi luận."; return; }
    const d = await r.json().catch(() => ({}));
    if (!r.ok) { spErr.value = friendlyGdError(r.status, d, "Không mở được luận, thử lại."); return; }
    spResult.value = d;
  } catch (e) { spErr.value = "Lỗi kết nối, thử lại."; } finally { spLoading.value = false; }
}

// Markdown nhẹ → HTML (đủ cho sách: heading, đậm, nghiêng, trích dẫn, bảng, hr, list)
function renderMarkdown(md) {
  const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  const lines = md.split("\n");
  const out = [];
  let i = 0;
  const inline = (t) =>
    esc(t)
      .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
      .replace(/\*(.+?)\*/g, "<em>$1</em>")
      .replace(/`(.+?)`/g, "<code>$1</code>");
  while (i < lines.length) {
    let ln = lines[i];
    if (/^\s*$/.test(ln)) { i++; continue; }
    // bảng
    if (ln.includes("|") && i + 1 < lines.length && /^\s*\|?[\s:|-]+\|?\s*$/.test(lines[i + 1])) {
      const header = ln.split("|").map((c) => c.trim()).filter(Boolean);
      i += 2;
      const rows = [];
      while (i < lines.length && lines[i].includes("|")) {
        rows.push(lines[i].split("|").map((c) => c.trim()).filter((_, k, a) => !(k === 0 && a[0] === "") ));
        i++;
      }
      let t = "<table><thead><tr>" + header.map((h) => `<th>${inline(h)}</th>`).join("") + "</tr></thead><tbody>";
      for (const r of rows) {
        const cells = r.filter((c) => c !== "");
        t += "<tr>" + cells.map((c) => `<td>${inline(c)}</td>`).join("") + "</tr>";
      }
      t += "</tbody></table>";
      out.push(t);
      continue;
    }
    if (/^####\s/.test(ln)) { out.push(`<h5>${inline(ln.replace(/^####\s/, ""))}</h5>`); i++; continue; }
    if (/^###\s/.test(ln)) { out.push(`<h4>${inline(ln.replace(/^###\s/, ""))}</h4>`); i++; continue; }
    if (/^##\s/.test(ln)) { out.push(`<h3>${inline(ln.replace(/^##\s/, ""))}</h3>`); i++; continue; }
    if (/^#\s/.test(ln)) { out.push(`<h2 class="gd-h1">${inline(ln.replace(/^#\s/, ""))}</h2>`); i++; continue; }
    if (/^>\s?/.test(ln)) {
      const buf = [];
      while (i < lines.length && /^>\s?/.test(lines[i])) { buf.push(inline(lines[i].replace(/^>\s?/, ""))); i++; }
      out.push(`<blockquote>${buf.join("<br>")}</blockquote>`);
      continue;
    }
    if (/^(-{3,}|\*{3,})\s*$/.test(ln)) { out.push("<hr>"); i++; continue; }
    if (/^\s*[-*]\s+/.test(ln) || /^\s*\d+\.\s+/.test(ln)) {
      const ordered = /^\s*\d+\.\s+/.test(ln);
      const buf = [];
      while (i < lines.length && (/^\s*[-*]\s+/.test(lines[i]) || /^\s*\d+\.\s+/.test(lines[i]))) {
        buf.push(`<li>${inline(lines[i].replace(/^\s*(?:[-*]|\d+\.)\s+/, ""))}</li>`);
        i++;
      }
      out.push((ordered ? "<ol>" : "<ul>") + buf.join("") + (ordered ? "</ol>" : "</ul>"));
      continue;
    }
    // đoạn văn
    const buf = [];
    while (i < lines.length && !/^\s*$/.test(lines[i]) && !/^[#>|]/.test(lines[i]) && !/^(-{3,})/.test(lines[i]) && !/^\s*[-*]\s+/.test(lines[i]) && !/^\s*\d+\.\s+/.test(lines[i])) {
      buf.push(inline(lines[i]));
      i++;
    }
    out.push(`<p>${buf.join(" ")}</p>`);
  }
  return out.join("\n");
}

const rendered = computed(() => renderMarkdown(manuscript));
</script>

<style scoped>
/* Brand palette → biến hoá để dark-mode chuyển được (memory feedback_dark_mode_tokens:
   component mới PHẢI dùng --read-* tokens, cấm hardcode màu). Light = brand hồng/xanh/hổ-phách;
   dark = retone qua --read-* surface để không vỡ contrast. */
.gieo-duyen {
  --gd-accent: #9e3a26;          /* chu sa / son trầm (chữ nhấn, nút) */
  --gd-accent-deep: #7c2b1c;     /* son đậm (hover, heading phụ) */
  --gd-accent-soft: #b87c6a;     /* viền mềm ấm */
  --gd-on-accent: #fffaf0;       /* chữ trên nền accent */
  --gd-surface: var(--read-surface, #fbf6eb);
  --gd-surface-2: var(--read-bg-soft, #e9dec5);
  --gd-border: var(--read-border, rgba(114, 74, 28, 0.24));
  --gd-ok: #225a37;              /* xanh thuận */
  --gd-ok-bg: #eef7f1;
  --gd-ok-border: #a6cdb5;
  --gd-warn: #8a4b10;            /* hổ phách lưu ý */
  --gd-warn-bg: #f7efe2;
  --gd-warn-border: #dec6a0;
  --gd-input-bg: var(--read-surface, #fbf6eb);
  --gd-input-text: var(--read-text, #2c2015);
  --gd-text: var(--read-text-soft, #433221); --gd-text-soft: var(--read-text-dim, #614b33);
  --gd-hero-bg: linear-gradient(160deg, var(--read-surface, #fbf6eb), var(--read-bg-soft, #e9dec5)); --gd-hero-border: var(--read-border-strong, rgba(133, 70, 18, 0.46));
  --gd-card-bg: var(--read-surface, #fbf6eb);
  --gd-han: var(--read-han, #854612); --gd-han-bg: var(--read-cite-bg, rgba(150, 96, 30, 0.10)); --gd-han-border: var(--read-border-strong, rgba(133, 70, 18, 0.34));
  --gd-amber: #765010; --gd-blue-bg: #e7eef2; --gd-blue-text: #235778; --gd-err: var(--read-vermilion-text, #942314);
}
/* App bật theme qua [data-reading] trên <html> (KHÔNG theo prefers-color-scheme):
   default/:root + "dark" = nền TỐI, chỉ "paper" = nền SÁNG. Nên brand-token TỐI áp
   cho MỌI theme TRỪ paper (sửa 2026-06-26: trước dùng @media hệ thống → sai, dark app
   nhưng máy light thì panel giữ màu sáng → đọc không nổi). */
:root:not([data-reading="paper"]) .gieo-duyen {
    --gd-accent: #e2957e;
    --gd-accent-deep: #f0b39e;
    --gd-accent-soft: rgba(226, 149, 126, 0.56);
    --gd-on-accent: #1c0d09;
    --gd-surface: var(--read-surface, #1c1611);
    --gd-surface-2: var(--read-surface-elevated, #251d16);
    --gd-border: var(--read-border, rgba(232, 190, 90, 0.21));
    --gd-ok: var(--read-green, #9ecbb3);
    --gd-ok-bg: var(--read-note-bg, rgba(111, 163, 136, 0.12));
    --gd-ok-border: rgba(158, 203, 179, 0.34);
    --gd-warn: #e5b262;
    --gd-warn-bg: rgba(229, 178, 98, 0.12);
    --gd-warn-border: rgba(229, 178, 98, 0.36);
    --gd-input-bg: var(--read-surface, #1c1611);
    --gd-input-text: var(--read-text, #f0e6d5);
    --gd-text: var(--read-text-soft, #e0d2bc); --gd-text-soft: var(--read-text-dim, #bfa98b);
    --gd-hero-bg: linear-gradient(160deg, var(--read-surface-elevated, #251d16), var(--read-surface, #1c1611)); --gd-hero-border: var(--read-border-strong, rgba(232, 190, 90, 0.44));
    --gd-card-bg: var(--read-surface, #1c1611);
    --gd-han: var(--read-han, #e8be5a); --gd-han-bg: var(--read-cite-bg, rgba(232, 190, 90, 0.10)); --gd-han-border: var(--read-border-strong, rgba(232, 190, 90, 0.38));
    --gd-amber: #e2b859; --gd-blue-bg: rgba(111, 161, 184, 0.16); --gd-blue-text: #9bc5d9; --gd-err: var(--read-vermilion-text, #f27e68);
}
.gieo-duyen { max-width: 760px; margin: 0 auto; padding: 16px; }
.gd-hero { text-align: center; padding: 28px 16px 22px; background: var(--gd-hero-bg); border: 1px solid var(--gd-hero-border); border-radius: 16px; margin-bottom: 22px; }
.gd-hero-icon { font-size: 2.4em; }
.gd-hero h2 { margin: 6px 0 4px; font-size: 1.9em; color: var(--gd-accent); letter-spacing: 1px; }
.gd-sub { margin: 4px 0; color: var(--gd-text); font-size: 0.98em; }
.gd-tag { margin: 8px 0 0; color: var(--gd-text-soft); font-size: 0.84em; font-style: italic; }
.gd-actions { margin-top: 16px; }
.gd-pdf-btn { display: inline-block; padding: 10px 22px; border-radius: 24px; background: var(--gd-accent); color: var(--gd-on-accent); text-decoration: none; font-size: 0.92em; transition: background-color .15s var(--ease-out-quart), border-color .15s var(--ease-out-quart), color .15s var(--ease-out-quart), opacity .15s var(--ease-out-quart), transform .15s var(--ease-out-quart); }
.gd-pdf-btn:hover { background: var(--gd-accent-deep); transform: translateY(-1px); }

/* Chọn chế độ */
.gd-mode { display: flex; gap: 10px; justify-content: center; margin-bottom: 18px; }
.gd-mode button { flex: 1; max-width: 260px; padding: 12px; border: 1.5px solid var(--gd-accent-soft); border-radius: 24px; background: transparent; color: var(--gd-accent); font: inherit; font-size: 0.95em; cursor: pointer; transition: background-color .15s var(--ease-out-quart), border-color .15s var(--ease-out-quart), color .15s var(--ease-out-quart), opacity .15s var(--ease-out-quart), transform .15s var(--ease-out-quart); }
.gd-mode button.on { background: var(--gd-accent); color: var(--gd-on-accent); border-color: var(--gd-accent); }
.gd-mode button:hover:not(.on) { background: var(--gd-surface-2); }

/* Thẻ kết quả duyên */
.gd-card { margin: 12px 0; padding: 14px 16px; background: var(--gd-surface); border: 1px solid var(--gd-border); border-radius: 12px; }
.gd-card h5 { margin: 0 0 8px; color: var(--gd-accent); font-size: 1em; }
.gd-card h5 b { text-transform: capitalize; }
.gd-card ul { margin: 6px 0; padding-left: 18px; } .gd-card li { margin: 5px 0; font-size: 0.9em; line-height: 1.55; color: var(--read-text,#3a3a38); }
.gd-card ul.gd-do li { color: var(--gd-ok); }
.gd-mini { margin: 8px 0 2px; font-size: 0.86em; color: var(--gd-text-soft); }
.gd-mini b { color: var(--gd-accent); }
.gd-note { margin: 8px 0 0; font-size: 0.82em; font-style: italic; color: var(--read-text-faint,#888); line-height: 1.5; }
.gd-years { display: flex; flex-wrap: wrap; gap: 8px; margin: 6px 0; }
.gd-year { padding: 5px 12px; background: var(--gd-ok-bg); border: 1px solid var(--gd-ok-border); border-radius: 16px; font-size: 0.88em; }
.gd-year b { color: var(--gd-ok); }
.gd-tuoi { display: flex; flex-wrap: wrap; gap: 10px; margin: 6px 0; font-size: 0.88em; }
.gd-tuoi .ok { color: var(--gd-ok); } .gd-tuoi .warn { color: var(--gd-warn); }
.gd-year.dam { background: var(--gd-surface-2); border-color: var(--gd-accent-soft); } .gd-year.dam b { color: var(--gd-accent); }
.gd-card.gd-hit { background: var(--gd-ok-bg); border-color: var(--gd-ok-border); }
.gd-card.gd-hit h5 { color: var(--gd-ok); }
/* Lời văn ấm */
.gd-soft-btn { padding: 9px 18px; border: 1.5px solid var(--gd-accent-soft); border-radius: 20px; background: transparent; color: var(--gd-accent); font: inherit; font-size: 0.9em; cursor: pointer; transition: background-color .15s var(--ease-out-quart), border-color .15s var(--ease-out-quart), color .15s var(--ease-out-quart), opacity .15s var(--ease-out-quart), transform .15s var(--ease-out-quart); }
.gd-soft-btn:hover { background: var(--gd-accent); color: var(--gd-on-accent); }
.gd-tho-card { text-align: center; }
.gd-tho { white-space: pre-wrap; text-align: left; line-height: 1.85; color: var(--read-text,#3a3a38); font-size: 0.95em; margin-top: 8px; }
.gd-share { text-align: center; margin: 12px 0; }
/* So nhiều người */
.gd-other-row { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 8px; align-items: center; }
.gd-other-row .gd-other-name { flex: 1 1 150px; width: auto; min-width: 120px; margin-top: 0; box-sizing: border-box; }
.gd-other-row :deep(.pp) { flex: 1 1 220px; min-width: 0; max-width: 100%; }
.gd-other-row :deep(.pp-sel) { flex: 1 1 0%; width: auto; min-width: 0; max-width: 100%; margin-top: 0; min-height: 38px; box-sizing: border-box; }
.gd-other-row :deep(.pp-add) { flex: none; }
.gd-other-row .gd-other-gender { flex: 0 0 92px; width: auto; min-width: 84px; margin-top: 0; box-sizing: border-box; }
.gd-x { flex: none; min-width: 38px; min-height: 38px; padding: 6px 10px; border: 1px solid var(--gd-border); border-radius: 8px; background: var(--gd-card-bg); color: var(--gd-err); cursor: pointer; }
@media (max-width: 640px) {
  .gd-other-row {
    display: grid;
    grid-template-columns: minmax(0, 1fr) auto;
    gap: 8px;
    padding: 10px;
    background: var(--gd-surface);
    border: 1px solid var(--gd-border);
    border-radius: 10px;
  }
  .gd-other-row .gd-other-name {
    grid-column: 1 / -1;
    width: 100%;
    min-width: 0;
    min-height: 44px;
  }
  .gd-other-row :deep(.pp) {
    grid-column: 1 / -1;
    display: flex;
    width: 100%;
    min-width: 0;
  }
  .gd-other-row :deep(.pp-sel) {
    flex: 1 1 0%;
    width: auto;
    min-width: 0;
    min-height: 44px;
  }
  .gd-other-row .gd-other-gender {
    grid-column: 1;
    width: 100%;
    min-width: 0;
    min-height: 44px;
  }
  .gd-other-row .gd-other-gender:last-child {
    grid-column: 1 / -1;
  }
  .gd-other-row .gd-x {
    grid-column: 2;
    min-width: 44px;
    min-height: 44px;
  }
}
.gd-add { display: block; margin: 4px 0 0; padding: 6px 14px; border: 1px dashed var(--gd-accent-soft); border-radius: 16px; background: transparent; color: var(--gd-accent); font: inherit; font-size: 0.85em; cursor: pointer; }
.gd-rank { display: flex; gap: 12px; align-items: flex-start; padding: 12px; margin: 8px 0; background: var(--gd-surface); border: 1px solid var(--gd-border); border-radius: 12px; }
.gd-rank-no { flex: none; width: 30px; height: 30px; border-radius: 50%; background: var(--gd-accent); color: var(--gd-on-accent); display: flex; align-items: center; justify-content: center; font-weight: 700; }
.gd-rank-body { flex: 1; }
.gd-rank-top { display: flex; align-items: center; gap: 8px; }
.gd-rank-score { font-size: 1.3em; font-weight: 700; color: var(--gd-accent); }
.gd-ung { font-size: 0.78em; color: var(--gd-ok); background: var(--gd-ok-bg); padding: 1px 8px; border-radius: 10px; }
.gd-rank-muc { font-size: 0.85em; color: var(--gd-text-soft); margin: 2px 0; }
.gd-rank-k { font-size: 0.82em; color: var(--read-text-faint,#777); }

/* Công cụ Xem tuổi đôi lứa */
.gd-tool { margin: 0 0 30px; padding: 22px; background: var(--read-surface,#fff); border: 1px solid var(--gd-border); border-radius: 16px; }
.gd-tool h3 { margin: 0 0 4px; color: var(--gd-accent); font-size: 1.3em; text-align: center; }
.gd-tool-sub { margin: 0 0 16px; text-align: center; color: var(--read-text-faint,#777); font-size: 0.9em; }
.gd-form { display: flex; align-items: stretch; gap: 12px; flex-wrap: wrap; }
.gd-person { flex: 1; min-width: 210px; display: flex; flex-direction: column; gap: 8px; padding: 12px; background: var(--gd-surface); border-radius: 10px; }
.gd-person h4 { margin: 0 0 2px; color: var(--gd-accent-deep); font-size: 0.95em; }
.gd-in { padding: 8px 10px; border: 1px solid var(--gd-border); border-radius: 8px; font: inherit; font-size: 0.9em; background: var(--gd-input-bg); color: var(--gd-input-text); }
.gd-heart { display: flex; align-items: center; font-size: 1.6em; }
.gd-run { display: block; width: 100%; margin-top: 14px; padding: 12px; border: none; border-radius: 24px; background: var(--gd-accent); color: var(--gd-on-accent); font: inherit; font-size: 1em; cursor: pointer; transition: background-color .15s var(--ease-out-quart), border-color .15s var(--ease-out-quart), color .15s var(--ease-out-quart), opacity .15s var(--ease-out-quart), transform .15s var(--ease-out-quart); }
.gd-run:hover:not(:disabled) { background: var(--gd-accent-deep); }
.gd-run:disabled { opacity: .5; cursor: not-allowed; }
.gd-err { color: var(--gd-err); text-align: center; margin-top: 10px; font-size: 0.9em; }

.gd-result { margin-top: 22px; }
.gd-score { text-align: center; margin-bottom: 16px; }
.gd-score-num { font-size: 3em; font-weight: 700; color: var(--gd-accent); line-height: 1; }
.gd-score-num span { font-size: 0.35em; color: var(--gd-text-soft); font-weight: 400; }
.gd-score-muc { color: var(--gd-text-soft); font-size: 1.02em; margin-top: 4px; }
.gd-truc { padding: 12px 16px; border-radius: 10px; margin-bottom: 14px; font-size: 0.94em; }
.gd-truc.ung { background: var(--gd-ok-bg); border: 1px solid var(--gd-ok-border); }
.gd-truc.chua { background: var(--gd-warn-bg); border: 1px solid var(--gd-warn-border); }
.gd-truc b { color: var(--gd-accent); text-transform: capitalize; }
.gd-truc-gt { margin-top: 6px; color: var(--read-text,#444); font-size: 0.92em; line-height: 1.55; }
.gd-he { display: flex; justify-content: center; gap: 18px; margin-bottom: 16px; font-size: 0.9em; color: var(--gd-text-soft); }
.gd-he b { color: var(--gd-accent); font-size: 1.1em; }
.gd-cols { display: flex; gap: 12px; flex-wrap: wrap; margin-bottom: 14px; }
.gd-col { flex: 1; min-width: 230px; padding: 12px 14px; border-radius: 10px; }
.gd-col.khoa { background: var(--gd-ok-bg); border: 1px solid var(--gd-ok-border); }
.gd-col.giu { background: var(--gd-warn-bg); border: 1px solid var(--gd-warn-border); }
.gd-col h5 { margin: 0 0 8px; font-size: 0.95em; }
.gd-col.khoa h5 { color: var(--gd-ok); } .gd-col.giu h5 { color: var(--gd-warn); }
.gd-col ul { margin: 0; padding-left: 18px; } .gd-col li { margin: 6px 0; font-size: 0.88em; line-height: 1.5; color: var(--read-text,#3a3a38); }
.gd-giaquy { padding: 14px 16px; background: var(--gd-han-bg); border: 1px solid var(--gd-han-border); border-radius: 10px; margin-bottom: 14px; }
.gd-giaquy h5 { margin: 0 0 8px; color: var(--gd-han); }
.gd-giaquy ol { margin: 0; padding-left: 20px; } .gd-giaquy li { margin: 6px 0; font-size: 0.9em; line-height: 1.55; }
.gd-guide summary { cursor: pointer; color: var(--gd-amber); font-size: 0.9em; padding: 6px 0; }
.gd-guide ul { padding-left: 18px; } .gd-guide li { margin: 6px 0; font-size: 0.86em; color: var(--read-text-faint,#777); line-height: 1.5; }
.gd-para { font-style: italic; color: var(--gd-accent); font-size: 0.88em; margin-top: 8px; }

.gd-book-toggle { margin-top: 24px; border-top: 1px solid var(--gd-border); padding-top: 14px; }
.gd-book-toggle > summary { cursor: pointer; padding: 12px 16px; background: var(--gd-surface); border: 1px solid var(--gd-border); border-radius: 10px; color: var(--gd-accent); font-size: 0.98em; list-style: none; }
.gd-book-toggle > summary::-webkit-details-marker { display: none; }
.gd-book-toggle > summary::before { content: '▸ '; color: var(--gd-accent-soft); }
.gd-book-toggle[open] > summary::before { content: '▾ '; }
.gd-book-toggle > summary:hover { background: var(--gd-surface-2); }
.gd-body { line-height: 1.85; color: var(--read-text, #2b2b2b); font-size: var(--reading-scale, 1em); margin-top: 16px; }
.gd-body :deep(.gd-h1) { display: none; } /* tiêu đề sách đã ở hero */
.gd-body :deep(h3) { margin: 28px 0 10px; padding-top: 14px; border-top: 1px solid var(--gd-border); color: var(--gd-accent); font-size: 1.25em; }
.gd-body :deep(h4) { margin: 20px 0 8px; color: var(--gd-text-soft); font-size: 1.08em; }
.gd-body :deep(h5) { margin: 16px 0 6px; color: var(--gd-amber); font-size: 0.98em; }
.gd-body :deep(p) { margin: 12px 0; }
.gd-body :deep(blockquote) { margin: 16px 0; padding: 12px 18px; background: var(--gd-surface); border-left: 3px solid var(--gd-accent-soft); border-radius: 6px; color: var(--gd-text); font-style: italic; }
.gd-body :deep(table) { width: 100%; border-collapse: collapse; margin: 16px 0; font-size: 0.9em; }
.gd-body :deep(th), .gd-body :deep(td) { border: 1px solid var(--gd-border); padding: 7px 10px; text-align: left; vertical-align: top; }
.gd-body :deep(th) { background: var(--gd-surface-2); color: var(--gd-accent-deep); }
.gd-body :deep(ul), .gd-body :deep(ol) { margin: 12px 0; padding-left: 22px; }
.gd-body :deep(li) { margin: 5px 0; }
.gd-body :deep(hr) { border: none; border-top: 1px dashed var(--gd-border); margin: 26px 0; }
.gd-body :deep(code) { background: var(--gd-surface-2); padding: 1px 5px; border-radius: 4px; font-size: 0.88em; }
.gd-body :deep(strong) { color: var(--gd-accent-deep); }

.gd-foot { margin-top: 28px; padding: 16px; background: var(--gd-surface); border-radius: 12px; text-align: center; color: var(--read-text-faint,#777); font-size: 0.9em; }

/* #55 — khung Hôn nhân song phái (12 khía cạnh) */
.gd-songphai { margin-top: 18px; padding: 14px 16px; background: var(--gd-surface); border: 1px solid var(--gd-border); border-radius: 12px; }
.gd-songphai > summary { cursor: pointer; font-weight: 700; color: var(--gd-accent-deep); }
.gd-sp-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 10px; margin: 14px 0; }
.gd-sp-cell { border: 1px solid var(--gd-border); border-radius: 10px; padding: 10px; background: var(--gd-card-bg); }
.gd-sp-cell.c-đồng_tham { border-color: var(--gd-ok-border); background: var(--gd-ok-bg); }
.gd-sp-cell.c-dị_tham { border-color: var(--gd-warn-border); background: var(--gd-warn-bg); }
.gd-sp-head { display: flex; align-items: center; gap: 6px; }
.gd-sp-id { background: var(--gd-accent-deep); color: var(--gd-on-accent); border-radius: 50%; width: 20px; height: 20px; display: inline-flex; align-items: center; justify-content: center; font-size: 0.72em; flex: none; }
.gd-sp-ten { flex: 1; font-weight: 600; font-size: 0.86em; }
.gd-sp-lead { font-size: 0.68em; padding: 1px 6px; border-radius: 6px; background: var(--gd-surface-2); color: var(--gd-text-soft); flex: none; }
.gd-sp-lead.bat_tu { background: var(--gd-blue-bg); color: var(--gd-blue-text); }
.gd-sp-lead.tu_vi { background: var(--gd-surface-2); color: var(--gd-accent-deep); }
.gd-sp-body { margin-top: 7px; }
.gd-sp-concord { font-size: 0.74em; font-weight: 700; color: var(--gd-text-soft); }
.gd-sp-read { margin: 4px 0 0; font-size: 0.82em; color: var(--gd-text); }
.gd-sp-cross { margin: 3px 0 0; font-size: 0.78em; color: var(--gd-text-soft); }
.gd-sp-uns { color: var(--gd-text-soft); opacity: 0.6; font-size: 0.72em; }
.gd-sp-skel { opacity: 0.5; }
.gd-sp-open { margin-top: 6px; }

/* 💍 Tình duyên (nữ mệnh) */
.gd-td { font-size: var(--reading-scale, 1em); }
.gd-td-who { text-align: center; margin: 4px 0 12px; font-size: 0.88em; color: var(--read-text-faint, #7d4357); }
.gd-td-who b { color: var(--gd-accent); }
.gd-td-stage { background: var(--gd-ok-bg); border-color: var(--gd-ok-border); }
.gd-td-stage h5 { color: var(--gd-ok); }
.gd-td-quote { margin: 8px 0 0; font-style: italic; color: var(--read-text, #5d4450); font-size: 0.92em; line-height: 1.6; }
.gd-td-prof { margin: 10px 0; padding: 10px 12px; background: var(--read-surface, #fff); border: 1px solid var(--gd-border); border-radius: 10px; }
.gd-td-prof-h { color: var(--gd-accent); font-size: 0.96em; }
.gd-td-prof-h small { color: var(--read-text-faint, #999); font-weight: 400; }
.gd-td-kv { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 6px; }
.gd-td-tag { font-size: 0.76em; padding: 2px 8px; border-radius: 10px; background: var(--gd-surface-2); color: var(--gd-accent-deep); }
.gd-td-tag.ok { background: var(--gd-ok-bg); color: var(--gd-ok); }
.gd-td-tag.warn { background: var(--gd-warn-bg); color: var(--gd-warn); }
.gd-td-line { margin: 8px 0; padding: 8px 10px; border-left: 2px solid var(--gd-border); }
.gd-td-line b { color: var(--gd-accent); }
.gd-td-line b.gd-td-warn, .gd-td-warn { color: var(--gd-warn) !important; }
.gd-do-text { margin: 6px 0 0; font-size: 0.86em; color: var(--gd-ok); line-height: 1.55; }
.gd-td-recon { background: var(--gd-han-bg); border-color: var(--gd-han-border); }
.gd-td-recon h5 { color: var(--gd-han); }
.gd-td-recon-row { margin: 10px 0; padding: 10px 12px; background: var(--read-surface, #fff); border: 1px solid var(--gd-han-border); border-radius: 10px; }
.gd-td-recon-h { font-weight: 700; color: var(--gd-han); font-size: 0.92em; margin-bottom: 4px; }
.gd-td-pill { font-size: 0.72em; padding: 1px 7px; border-radius: 8px; margin-right: 5px; }
.gd-td-pill.tv { background: var(--gd-surface-2); color: var(--gd-accent-deep); }
.gd-td-pill.bt { background: var(--gd-blue-bg); color: var(--gd-blue-text); }
.gd-td-cach { margin: 8px 0; padding: 10px 12px; border-radius: 10px; border: 1px solid var(--gd-border); background: var(--read-surface, #fff); }
.gd-td-cach.cc-the_manh { border-color: var(--gd-ok-border); background: var(--gd-ok-bg); }
.gd-td-cach.cc-diem_can_chu_y { border-color: var(--gd-warn-border); background: var(--gd-warn-bg); }
.gd-td-cach-h { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.gd-td-cach-h b { color: var(--gd-accent); }
.gd-td-cach-tag { font-size: 0.72em; padding: 1px 8px; border-radius: 10px; background: var(--gd-surface-2); color: var(--gd-text-soft); }
.gd-td-cach-tag.cc-the_manh { background: var(--gd-ok-bg); color: var(--gd-ok); }
.gd-td-cach-tag.cc-diem_can_chu_y { background: var(--gd-warn-bg); color: var(--gd-warn); }
.gd-td-cach-pt { font-size: 0.72em; color: var(--gd-accent-deep); background: var(--gd-surface-2); padding: 1px 8px; border-radius: 10px; }
.gd-td-thoi { background: var(--gd-warn-bg); border-color: var(--gd-warn-border); }
.gd-td-thoi h5 { color: var(--gd-amber); }
.gd-td-narr-h { font-weight: 700; color: var(--gd-accent); margin-bottom: 6px; }

/* 🎨 Phác hoạ người phối ngẫu (chân dung BIỂU TƯỢNG) */
.gd-ph { background: linear-gradient(165deg, var(--read-surface, #fffaf7), var(--gd-surface-2)); border: 1.5px solid var(--gd-accent-soft); }
.gd-ph-disc { margin: 6px 0 10px; padding: 9px 12px; border-radius: 10px; background: var(--gd-warn-bg); border: 1px solid var(--gd-warn-border); color: var(--gd-warn); font-size: 0.86em; line-height: 1.5; }
.gd-ph-disc b { color: var(--gd-warn); }
.gd-ph-disc-bottom { margin-top: 12px; }
.gd-ph-form { display: flex; flex-direction: column; gap: 6px; margin-top: 8px; }
.gd-ph-lab { font-size: 0.86em; color: var(--read-text, #5d4450); font-weight: 600; margin-top: 4px; }
.gd-ph-range { width: 100%; accent-color: var(--gd-accent); }
.gd-ph-actions { display: flex; gap: 10px; align-items: center; margin-top: 10px; flex-wrap: wrap; }
.gd-ph-run { margin: 0; }
.gd-ph-res { margin-top: 10px; }
.gd-ph-img-wrap { display: flex; justify-content: center; margin: 10px 0; }
.gd-ph-img { max-width: 320px; width: 100%; border-radius: 14px; border: 1px solid var(--gd-border); box-shadow: 0 2px 14px rgba(158, 58, 38, 0.12); }
.gd-ph-noimg { text-align: center; padding: 22px 14px; border: 1.5px dashed var(--gd-accent-soft); border-radius: 14px; background: var(--gd-surface); width: 100%; }
.gd-ph-noimg-icon { font-size: 2em; display: block; margin-bottom: 6px; opacity: 0.7; }
.gd-ph-table { width: 100%; border-collapse: collapse; margin: 10px 0; font-size: 0.9em; }
.gd-ph-table th { text-align: left; width: 34%; padding: 7px 10px; color: var(--gd-accent); font-weight: 600; vertical-align: top; border-bottom: 1px solid var(--gd-border); }
.gd-ph-table td { padding: 7px 10px; color: var(--read-text, #3a3a38); line-height: 1.5; border-bottom: 1px solid var(--gd-border); }
.gd-ph-table tr:last-child th, .gd-ph-table tr:last-child td { border-bottom: none; }

/* ⭐ KHỐI CHẨN ĐOÁN CẤP ĐỘ (KILLER) */
.gd-cd { background: linear-gradient(165deg, var(--read-surface, #fffaf7), var(--gd-surface-2)); border: 1.5px solid var(--gd-accent-soft); box-shadow: 0 2px 14px rgba(158, 58, 38, 0.08); }
.gd-cd-top { display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; margin-bottom: 6px; }
.gd-cd-badge { display: inline-block; padding: 6px 14px; border-radius: 18px; background: var(--gd-accent); color: var(--gd-on-accent); font-size: 0.92em; font-weight: 600; }
.gd-cd-badge b { font-weight: 700; }
.gd-cd-badge.lv-1 { background: var(--gd-ok); } .gd-cd-badge.lv-2 { background: #3f7322; color: #fffaf0; }
.gd-cd-badge.lv-3 { background: #855f16; color: #fffaf0; } .gd-cd-badge.lv-4 { background: #9c4e18; color: #fffaf0; }
.gd-cd-badge.lv-5 { background: var(--gd-accent); }
.gd-cd-dots { display: flex; gap: 5px; }
.gd-cd-dot { width: 12px; height: 12px; border-radius: 50%; background: var(--gd-surface-2); border: 1px solid var(--gd-border); }
.gd-cd-dot.on { background: var(--gd-accent); border-color: var(--gd-accent); }
.gd-cd-summary { margin: 4px 0 6px; font-size: 0.96em; color: var(--read-text, #5d4450); }
.gd-cd-summary b { color: var(--gd-accent); font-size: 1.15em; }
.gd-cd-class { font-style: italic; color: var(--gd-text); }
.gd-cd-sec { margin: 12px 0 0; }
.gd-cd-h { margin: 0 0 5px; font-size: 0.9em; font-weight: 700; color: var(--gd-accent-deep); }
.gd-cd-signals { margin: 0; padding-left: 18px; }
.gd-cd-signals li { margin: 4px 0; font-size: 0.88em; color: var(--read-text, #3a3a38); line-height: 1.5; }
.gd-cd-steps { list-style: none; margin: 0; padding: 0; }
.gd-cd-steps li { display: flex; gap: 8px; align-items: flex-start; margin: 6px 0; padding: 8px 10px; background: var(--read-surface, #fff); border: 1px solid var(--gd-ok-border); border-radius: 8px; font-size: 0.9em; color: var(--read-text, var(--gd-ok)); line-height: 1.5; }
.gd-cd-check { flex: none; color: var(--gd-ok); font-weight: 700; }
.gd-cd-ren { margin: 8px 0; padding: 8px 10px; background: var(--read-surface, #fff); border-left: 3px solid var(--gd-accent-soft); border-radius: 6px; }
.gd-cd-ren-from { color: var(--read-text-faint, #999); } .gd-cd-ren-arrow { margin: 0 6px; color: var(--gd-accent); }
.gd-cd-ren-to { font-weight: 700; color: var(--gd-accent); }
.gd-cd-vang { margin: 14px 0 0; padding: 10px 14px; background: var(--gd-surface); border-left: 3px solid var(--gd-accent); border-radius: 6px; font-style: italic; font-size: 0.94em; color: var(--read-text, #5d4450); line-height: 1.6; }

/* KHỐI HỎI–ĐÁP THEO TUỔI */
.gd-cht-item { margin: 12px 0; padding: 12px; background: var(--read-surface, #fff); border: 1px solid var(--gd-border); border-radius: 10px; }
.gd-cht-q { display: flex; gap: 8px; align-items: baseline; flex-wrap: wrap; }
.gd-cht-text { font-weight: 600; font-size: 0.92em; color: var(--read-text, #3a3a38); }
.gd-cht-he { flex: none; font-size: 0.7em; padding: 2px 8px; border-radius: 8px; background: var(--gd-surface-2); color: var(--gd-text-soft); }
.gd-cht-he.he-tu_vi { background: var(--gd-surface-2); color: var(--gd-accent-deep); }
.gd-cht-he.he-bat_tu { background: var(--gd-blue-bg); color: var(--gd-blue-text); }
.gd-cht-he.he-mai_hoa { background: var(--gd-ok-bg); color: var(--gd-ok); }
.gd-cht-a { margin-top: 6px; }
.gd-cht-a p { margin: 0; font-size: 0.9em; color: var(--read-text, #444); line-height: 1.55; }
.gd-cht-dotin { display: inline-block; margin-top: 5px; font-size: 0.74em; color: var(--read-text-faint, #999); }
.gd-cht-gieo { margin-top: 8px; }
.gd-gieo-box { margin-top: 8px; }
.gd-gieo-ta { width: 100%; resize: vertical; box-sizing: border-box; }
.gd-gieo-actions { display: flex; gap: 10px; align-items: center; margin-top: 8px; }
.gd-gieo-run { width: auto; margin-top: 0; padding: 9px 20px; }

/* Kết quả quẻ */
.gd-que { margin-top: 12px; padding: 12px 14px; background: var(--gd-surface); border: 1px solid var(--gd-border); border-radius: 10px; }
.gd-que-cauhoi { margin: 0 0 10px; font-style: italic; color: var(--gd-accent-deep); font-size: 0.92em; }
.gd-que-row { display: grid; grid-template-columns: repeat(auto-fit, minmax(110px, 1fr)); gap: 8px; }
.gd-que-cell { display: flex; flex-direction: column; gap: 2px; padding: 8px 10px; background: var(--read-surface, #fff); border: 1px solid var(--gd-border); border-radius: 8px; text-align: center; }
.gd-que-tag { font-size: 0.7em; color: var(--read-text-faint, #999); text-transform: uppercase; letter-spacing: 0.5px; }
.gd-que-cell b { color: var(--gd-accent); font-size: 1.02em; }
.gd-que-cell small { color: var(--read-text-faint, #aaa); font-size: 0.75em; }
.gd-que-td { margin-top: 10px; }
.gd-que-quanhe { font-weight: 700; color: var(--gd-han); }
.gd-que-buoc { margin-top: 10px; }
.gd-que-buoc summary { color: var(--gd-accent-deep); }
.gd-que-buoc-item { margin: 8px 0; padding-left: 4px; }
.gd-que-tam { margin-top: 10px; }

/* KHỐI LUẬN CHI TIẾT 12+10 */
.gd-qt { padding: 0; overflow: hidden; }
.gd-qt-sum { cursor: pointer; padding: 14px 16px; color: var(--gd-accent); font-weight: 700; font-size: 0.98em; list-style: none; }
.gd-qt-sum::-webkit-details-marker { display: none; }
.gd-qt[open] .gd-qt-sum { border-bottom: 1px solid var(--gd-border); }
.gd-qt > *:not(summary) { margin-left: 16px; margin-right: 16px; }
.gd-qt > *:last-child { margin-bottom: 14px; }
.gd-qt-tong { margin: 14px 16px; padding: 10px 14px; background: var(--gd-han-bg); border-left: 3px solid var(--gd-han); border-radius: 6px; font-size: 0.92em; color: var(--read-text, #5d4450); line-height: 1.6; }
.gd-qt-rank { display: flex; flex-wrap: wrap; gap: 10px; margin: 12px 16px; }
.gd-qt-rank-grp { flex: 1; min-width: 180px; padding: 10px 12px; border-radius: 8px; background: var(--read-surface, #fff); border: 1px solid var(--gd-border); }
.gd-qt-rank-grp.xh-truc_tiep { border-color: var(--gd-ok-border); background: var(--gd-ok-bg); }
.gd-qt-rank-grp.xh-gian_tiep { border-color: var(--gd-han-border); background: var(--gd-han-bg); }
.gd-qt-rank-grp.xh-tiem_an { border-color: var(--gd-warn-border); background: var(--gd-warn-bg); }
.gd-qt-rank-grp ul { margin: 4px 0 0; padding-left: 18px; }
.gd-qt-rank-grp li { margin: 4px 0; font-size: 0.84em; color: var(--read-text, #444); line-height: 1.5; }
.gd-qt-sub { margin: 10px 16px; }
.gd-qt-sub > summary { cursor: pointer; color: var(--gd-accent-deep); font-size: 0.92em; font-weight: 600; padding: 6px 0; }
.gd-qt-step { margin: 8px 0; padding: 8px 10px; background: var(--read-surface, #fff); border: 1px solid var(--gd-border); border-radius: 8px; }
.gd-qt-step-h { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
.gd-qt-step-h b { color: var(--gd-accent); font-size: 0.9em; }
.gd-qt-step-h small { color: var(--read-text-faint, #999); }
.gd-qt-no { flex: none; width: 22px; height: 22px; border-radius: 50%; background: var(--gd-accent); color: var(--gd-on-accent); display: inline-flex; align-items: center; justify-content: center; font-size: 0.74em; font-weight: 700; }
.gd-qt-muc { margin-left: auto; font-size: 0.72em; color: var(--read-text-faint, #999); }
.gd-qt-step .gd-mini { margin: 6px 0 0; }

/* ── RENDERER v2: KẾT-QUẢ-TRƯỚC, CĂN-CỨ-ẨN (dùng --read-* tokens, dark-mode safe) ── */
/* "Căn cứ" CHÌM dưới kết quả — màu phụ, chevron, gập sẵn. KHÔNG tranh tiêu điểm với KẾT QUẢ. */
.gd-cc { margin-top: 10px; border-top: 1px dashed var(--gd-border); padding-top: 6px; }
.gd-cc > summary {
  cursor: pointer; list-style: none; padding: 4px 0;
  font-size: 0.8em; color: var(--read-text-faint, #999);
  transition: color .15s;
}
.gd-cc > summary::-webkit-details-marker { display: none; }
.gd-cc > summary::before { content: '▸ '; color: var(--gd-accent-soft); }
.gd-cc[open] > summary::before { content: '▾ '; }
.gd-cc > summary:hover { color: var(--gd-accent); }
.gd-cc-body { padding: 4px 0 2px; }
.gd-cc-line { margin: 8px 0; padding-left: 8px; border-left: 2px solid var(--gd-border); }
.gd-cc-line b { color: var(--read-text-dim, #5e4650); font-size: 0.88em; }
.gd-cc-meta { margin: 3px 0 0; font-size: 0.8em; color: var(--read-text-faint, #999); font-style: italic; }

/* mac_dinh_an: CẢ section là CĂN CỨ — gập đóng sẵn, tiêu đề chìm + '(căn cứ)'. */
.gd-sec-an { padding: 0; overflow: hidden; }
.gd-sec-an > summary {
  cursor: pointer; list-style: none; display: flex; align-items: center; gap: 6px;
  padding: 12px 16px; font-size: 0.92em; color: var(--read-text-faint, #888);
  transition: color .15s, background .15s;
}
.gd-sec-an > summary::-webkit-details-marker { display: none; }
.gd-sec-an > summary::before { content: '▸'; color: var(--gd-accent-soft); }
.gd-sec-an[open] > summary::before { content: '▾'; }
.gd-sec-an > summary:hover { color: var(--gd-accent); background: var(--gd-surface-2); }
.gd-sec-an-t { font-weight: 600; }
.gd-sec-an-tag { font-size: 0.78em; font-style: italic; color: var(--read-text-dim); }
.gd-sec-an-body { padding: 0 16px 14px; }
.gd-sec-an[open] > summary { border-bottom: 1px solid var(--gd-border); margin-bottom: 10px; }

.gd-sec-h { display: flex; align-items: center; gap: 6px; }
.gd-sec-ic { font-size: 1.05em; line-height: 1; }
.gd-prose .gd-td-line:last-child, .gd-pairs .gd-td-recon-row:last-child,
.gd-list .gd-td-cach:last-child, .gd-tl .gd-tl-row:last-child { margin-bottom: 0; }

/* pairs — trạng thái hội tụ / dị biệt */
.gd-pairs-tt { font-size: 0.72em; padding: 1px 8px; border-radius: 10px; margin-left: 6px; }
.gd-pairs-tt.ok { background: var(--gd-ok-bg); color: var(--gd-ok); }
.gd-pairs-tt.warn { background: var(--gd-warn-bg); color: var(--gd-warn); }

/* timeline — định thời */
.gd-tl-row { margin: 8px 0; padding: 9px 11px; border-radius: 10px; border: 1px solid var(--gd-border); background: var(--read-surface, #fff); }
.gd-tl-row.kh { border-color: var(--gd-ok-border); background: var(--gd-ok-bg); }
.gd-tl-row.gg { border-color: var(--gd-warn-border); background: var(--gd-warn-bg); }
.gd-tl-age b { color: var(--gd-accent); } .gd-tl-age small { color: var(--read-text-faint, #999); }
.gd-tl-tag { font-size: 0.72em; padding: 1px 8px; border-radius: 10px; margin-left: 8px; }
.gd-tl-tag.ok { background: var(--gd-ok-bg); color: var(--gd-ok); }
.gd-tl-tag.warn { background: var(--gd-warn-bg); color: var(--gd-warn); }
.gd-tl-row .gd-mini { margin: 6px 0 0; }

/* refs — nguồn */
.gd-refs { margin: 0; padding-left: 18px; }
.gd-refs li { margin: 4px 0; font-size: 0.84em; color: var(--read-text-faint, #777); line-height: 1.5; }

/* cta_gieo_que độc lập */
.gd-gieo-cta { text-align: left; }

.gd-missing-birth {
  margin: 8px 0 0;
  font-size: 0.9em;
  line-height: 1.5;
  text-align: center;
  color: var(--read-text-dim);
}
.gd-link-btn {
  padding: 4px 2px;
  border: 0;
  background: transparent;
  color: var(--gd-accent);
  font: inherit;
  font-weight: 600;
  text-decoration: underline;
  cursor: pointer;
}
@media (max-width: 640px) {
  .gd-link-btn {
    display: inline-flex;
    align-items: center;
    min-height: 44px;
    padding: 6px 4px;
  }
}
.gd-link-btn:focus-visible {
  outline: 2px solid var(--gd-accent);
  outline-offset: 2px;
  border-radius: 3px;
}

.gd-base-rate {
  margin: 14px 0;
  padding: 12px 14px;
  border: 1px solid var(--read-border);
  border-radius: 10px;
  background: var(--read-surface-elevated, var(--read-surface));
  color: var(--read-text-dim);
  font-size: 0.88em;
  line-height: 1.55;
}
.gd-br-copy, .gd-br-pdf { margin: 0; }
.gd-br-pdf { margin-top: 6px; }
.gd-br-pdf a { color: var(--read-han, var(--read-heading)); font-weight: 600; text-decoration: underline; }
</style>
