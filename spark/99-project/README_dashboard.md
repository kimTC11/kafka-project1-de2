# Báo cáo Phân tích Hành vi Người dùng (Star Schema Dashboard)

Đây là tài liệu báo cáo về Dashboard phân tích hành vi người dùng (User Behavior), được xây dựng bằng **Streamlit** và truy xuất trực tiếp từ mô hình **Star Schema** trên PostgreSQL.

## 1. Tổng quan (Overview)

Dashboard cung cấp một góc nhìn trực quan và toàn diện về dữ liệu tương tác của người dùng trên nền tảng. Các chỉ số được cập nhật và truy vấn dựa trên các chiều dữ liệu (Dimensions) như thiết bị, quốc gia, nguồn truy cập và thời gian thực.

Người dùng có thể dễ dàng chuyển đổi Ngày phân tích thông qua **Sidebar** (Cài đặt chung).

## 2. Chi tiết các biểu đồ và báo cáo

Dashboard được chia thành 6 hạng mục báo cáo chính:

### 1. Top 10 Sản phẩm xem nhiều nhất trong ngày
- Hiển thị danh sách 10 sản phẩm (Product ID) thu hút nhiều lượt xem nhất.
- Bảng dữ liệu chi tiết và Biểu đồ cột (Bar Chart) giúp so sánh trực quan độ lệch lượt xem giữa các sản phẩm.

![Screenshot 1: Top 10 Sản phẩm](screenshots/section1.jpeg)

---

### 2. Top 10 Quốc gia xem nhiều nhất trong ngày
- Phân tích vị trí địa lý của người dùng (dựa trên địa chỉ IP).
- Biểu đồ cột thể hiện 10 quốc gia có lượng truy cập cao nhất, giúp xác định thị trường mục tiêu và mức độ phổ biến theo khu vực.

![Screenshot 2: Top 10 Quốc gia](screenshots/section2_3.jpeg)

---

### 3. Top 5 Nguồn (Referrer URL) trong ngày
- Liệt kê 5 nguồn mang lại lượng truy cập lớn nhất (ví dụ: Google, Facebook, hoặc Direct truy cập).
- Giúp đánh giá hiệu quả của các kênh phân phối và Marketing.

![Screenshot 3: Top 5 Referrer URL](screenshots/section2_3.jpeg)

---

### 4. Lượt xem theo Store ID của một quốc gia (Từ IP)
- Cho phép người dùng chọn một Quốc gia cụ thể từ Dropdown.
- Hiển thị phân bổ lượt xem tương ứng với từng Store ID tại quốc gia đó thông qua bảng dữ liệu chi tiết.

![Screenshot 4: Lượt xem theo Store ID](screenshots/section4_5.jpeg)

---

### 5. Phân bố lượt xem theo giờ của 1 sản phẩm
- Theo dõi sự quan tâm của khách hàng đối với một sản phẩm cụ thể (có thể chọn qua Dropdown) theo từng khung giờ trong ngày (0-23h).
- Biểu đồ đường (Line Chart) giúp nhận diện rõ ràng "Giờ vàng" (Peak Hours) có lượt tương tác cao nhất đối với sản phẩm.

![Screenshot 5: Lượt xem theo giờ của sản phẩm](screenshots/section4_5.jpeg)

---

### 6. Dữ liệu view theo giờ của Browser, OS
- Trực quan hóa lượng truy cập theo từng giờ trong ngày, phân chia theo **Trình duyệt (Browser)** và **Hệ điều hành (OS)**.
- Gồm hai biểu đồ đường riêng biệt:
  - **Views by Hour (Browser)**: Chrome, Firefox, Safari,...
  - **Views by Hour (OS)**: Windows, MacOS, iOS, Android,...
- Hỗ trợ phân tích hành vi thiết bị để tối ưu hóa UI/UX trên nền tảng phù hợp.

![Screenshot 6: Phân bố theo Browser và OS](screenshots/section6.jpeg)
