# Koh Refine

Tựa game hành động roguelite 3D WebGL 2 chạy trực tiếp trên trình duyệt — Việt hoá toàn bộ giao diện, cốt truyện, Đạo Quyết, Hợp Quyết, Hồ Sơ Cổ Lục và hệ thống chiến đấu.

## Tính năng nổi bật
- **Hành trình 3 Quyển**: Đạp tuyết nhập sơn qua *Sương Lô Độ*, *Thính Trúc Giản* và *Trấn Nhạc Đài*, trao tận tay *Triệt Phòng Lệnh* trễ hẹn ba trăm năm cho *Lệ Thương* với 3 kết cục khác nhau.
- **Chiến đấu 3D mượt mà**: 3 chủ binh (*Chiếu Tuyết Kiếm*, *Trầm Sơn Đao*, *Thính Đào Kích*), 3 phó khí (*Lưu Huỳnh Phi Kiếm*, *Hộ Tâm Chung*, *Xích Nha Luân*), 4 đạo thuật (*Lạc Kiếm Thức*, *Dẫn Lôi Chú*, *Ngưng Sương Trận*, *Trục Nhật Trảm*) và 3 tuyệt chiêu (*Vạn Kiếm Quy Tông*, *Thái Hư Kiếp Lôi*, *Thanh Liên Độ Ách*).
- **Hệ thống Đạo Quyết & Hợp Quyết**: 31 Đạo Quyết thuộc 6 hệ phái cùng 6 Hợp Quyết song hệ, kết hợp 12 Thiên Phú Mệnh Hỏa và 6 Tín Vật.
- **Việt hoá 100%**: Toàn bộ giao diện, lời thoại, mở màn 4 hồi, mô tả kỹ năng, bách khoa quái vật và bảng phân tích sát thương đều hiển thị mặc định bằng tiếng Việt chuẩn tiên hiệp (hỗ trợ chuyển đổi sang English / 简体中文).

## Điều khiển cơ bản
- `W A S D`: Di chuyển | `Chuột trái`: Đánh thường & liên kích | `Chuột phải`: Đạo thuật
- `R`: Phó khí | `Q`: Tuyệt chiêu (khi đầy Kiếm Ý) | `Space`: Thuấn Thân
- `Shift / F`: Cách Đáng & Cách Đáng Hoàn Mỹ | `C`: Ngự Kiếm | `E`: Phục dược / Tương tác
- `B`: Hành Nang | `M`: Dư Đồ | `Esc`: Tạm dừng | `P`: Chế độ chụp ảnh

## Mã nguồn bổ sung
- `combat-fx.js`, `combat-fx.css`: hiệu ứng Hội Tâm, Liên Trảm, Phá Thế, tuyệt chiêu, xoáy kiếm khí.
- `hero-motion.js`: lớp thân pháp (đà nghiêng, xoắn vai–hông, quán tính) chạy trên khung xương nhân vật, không đổi sát thương hay thời điểm trúng đòn.
- `touch-ipad.css`: bố trí nút cảm ứng cho iPad, ngang và dọc.
- `design/seal.py`, `design/icons.py`: dựng ấn ký KOHR bằng Blender và xuất logo, biểu tượng.
- `design/prologue.py`: dựng phim mở màn `assets/video/prologue.mp4`.
- `functions/assets/video/`: hàm Cloudflare Pages trả video theo từng đoạn, bắt buộc để phát trên Safari/iPad.
- `assets/fx/qi-swirl.webp`: kết xuất bằng Blender 5.3 (Cycles).
- `game.23181368.js` gọi hai lớp trên qua `window.KohFX` và `window.KohMotion`.

## Triển khai
- Ứng dụng tĩnh HTML/CSS/JS + Three.js r170, đầy đủ 281 tài nguyên 3D/âm thanh/hình ảnh nội bộ.
- Phát hành chính thức trên **Cloudflare Pages** (tài khoản `koh.hiep`): https://koh-refine.pages.dev
