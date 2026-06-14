"""
Hệ Thống Quản Lý Đội Hình & Quỹ Lương Rikkei Esports
======================================================
Cung cấp đầy đủ các chức năng:
  1. Xem đội hình thi đấu hiện tại
  2. Chiêu mộ tuyển thủ mới
  3. Cập nhật lương & Trạng thái thi đấu
  4. Báo cáo quỹ lương hàng tháng
  5. Thoát hệ thống

Chuẩn: PEP 8 | Docstrings | Single Responsibility | Logging | Exception Handling
"""

import logging

# ─── HẰNG SỐ NGHIỆP VỤ ──────────────────────────────────────────────────────
BENCHED_PAY_RATE = 0.5   # Tuyển thủ dự bị nhận 50% lương gốc
ACTIVE_PAY_RATE  = 1.0   # Tuyển thủ thi đấu nhận 100% lương gốc

# ─── CẤU HÌNH LOGGING ────────────────────────────────────────────────────────
logging.basicConfig(
    filename="roster_app.log",
    level=logging.DEBUG,
    format="[%(asctime)s] - [%(levelname)s] - %(message)s",
    encoding="utf-8",
)
logger = logging.getLogger(__name__)


# ─── DỮ LIỆU MẪU ─────────────────────────────────────────────────────────────
roster = [
    {
        "player_id": "P01",
        "name": "Faker",
        "role": "Mid Lane",
        "salary": 5000.0,
        "status": "Active",
    },
    {
        "player_id": "P02",
        "name": "Oner",
        "role": "Jungle",
        "salary": 3500.0,
        "status": "Active",
    },
    {
        "player_id": "P03",
        "name": "Ruler",
        "role": "ADC",
        "salary": 6000.0,
        "status": "Benched",
    },
]


# ─── HÀM PHỤ TRỢ (HELPER FUNCTIONS) ─────────────────────────────────────────

def find_player_by_id(roster_list: list, player_id: str) -> dict | None:
    """
    Tìm kiếm tuyển thủ trong danh sách theo mã ID.

    Args:
        roster_list (list): Danh sách các dictionary tuyển thủ.
        player_id (str): Mã tuyển thủ cần tìm (đã được chuẩn hóa upper).

    Returns:
        dict | None: Dictionary tuyển thủ nếu tìm thấy, None nếu không.
    """
    for player in roster_list:
        if player["player_id"].upper() == player_id:
            return player
    return None


def calculate_actual_pay(player_dict: dict) -> float:
    """
    Tính lương thực nhận của một tuyển thủ dựa trên trạng thái thi đấu.

    Quy tắc nghiệp vụ:
      - Active  → 100% lương gốc
      - Benched → 50% lương gốc

    Args:
        player_dict (dict): Dictionary tuyển thủ, phải có key 'salary' và 'status'.

    Returns:
        float: Số tiền lương thực nhận.

    Raises:
        KeyError: Nếu dictionary thiếu key 'salary' hoặc 'status'.
    """
    base_salary = player_dict["salary"]
    status = player_dict["status"]

    if status == "Benched":
        return base_salary * BENCHED_PAY_RATE
    return base_salary * ACTIVE_PAY_RATE


def input_valid_salary(prompt: str) -> float:
    """
    Yêu cầu người dùng nhập mức lương hợp lệ (số dương).
    Lặp cho đến khi nhận được giá trị đúng. Ghi WARNING nếu nhập sai.

    Args:
        prompt (str): Dòng chữ hiển thị khi yêu cầu nhập.

    Returns:
        float: Mức lương hợp lệ do người dùng nhập.
    """
    while True:
        raw_input = input(prompt)
        try:
            salary = float(raw_input)
            if salary <= 0:
                print("Lương phải là số dương. Vui lòng nhập lại.")
                continue
            return salary
        except ValueError:
            logger.warning("Failed to sign player - Invalid salary input")
            print("Lương phải là số. Vui lòng nhập lại.")


# ─── CHỨC NĂNG 1: XEM ĐỘI HÌNH ──────────────────────────────────────────────

def display_roster(roster_list: list) -> None:
    """
    Hiển thị danh sách tuyển thủ dưới dạng bảng có định dạng cột.
    Tuyển thủ Benched được đánh dấu [DỰ BỊ] bên cạnh tên.
    Bẫy KeyError nếu tuyển thủ bị thiếu key 'status' (Bẫy 1).

    Args:
        roster_list (list): Danh sách các dictionary tuyển thủ.

    Returns:
        None
    """
    logger.info("Coach viewed the team roster.")

    if not roster_list:
        print("Đội hình hiện đang trống.")
        return

    print("\n--- ĐỘI HÌNH RIKKEI ESPORTS ---")
    header = (
        f"{'ID':<9}| {'Tên tuyển thủ':<21}| "
        f"{'Vị trí':<16}| {'Lương':<13}| {'Trạng thái'}"
    )
    print(header)
    print("-" * 80)

    for player in roster_list:
        try:
            status = player["status"]
        except KeyError:
            # Bẫy 1: Thiếu key "status" → hiển thị mặc định "Unknown"
            logger.error(
                "Missing key 'status' for player %s", player.get("player_id", "?")
            )
            status = "Unknown"

        # Thêm nhãn [DỰ BỊ] nếu tuyển thủ đang bị bench
        display_name = player["name"]
        if status == "Benched":
            display_name = f"{player['name']} [DỰ BỊ]"

        print(
            f"{player['player_id']:<9}| "
            f"{display_name:<21}| "
            f"{player['role']:<16}| "
            f"{player['salary']:<13,}| "
            f"{status}"
        )


# ─── CHỨC NĂNG 2: CHIÊU MỘ TUYỂN THỦ MỚI ───────────────────────────────────

def sign_player(roster_list: list) -> None:
    """
    Thu thập thông tin và chiêu mộ tuyển thủ mới vào đội hình.
    Kiểm tra trùng ID, tên/vị trí rỗng, và lương hợp lệ.
    Tự động chuẩn hóa ID, Tên, Vị trí (Bẫy 3).

    Args:
        roster_list (list): Danh sách tuyển thủ (được cập nhật trực tiếp).

    Returns:
        None
    """
    print("\n--- CHIÊU MỘ TUYỂN THỦ MỚI ---")

    # Bẫy 3: Chuẩn hóa ID đầu vào
    player_id = input("Nhập mã tuyển thủ: ").strip().upper()
    if not player_id:
        print("Mã tuyển thủ không được để trống.")
        return

    if find_player_by_id(roster_list, player_id):
        print(f"Lỗi: Mã tuyển thủ {player_id} đã tồn tại.")
        logger.warning("Failed to sign player - Duplicate player ID %s", player_id)
        return

    player_name = input("Nhập tên tuyển thủ: ").strip().title()
    if not player_name:
        print("Tên tuyển thủ không được để trống.")
        return

    player_role = input("Nhập vị trí thi đấu: ").strip().title()
    if not player_role:
        print("Vị trí thi đấu không được để trống.")
        return

    salary = input_valid_salary("Nhập mức lương hàng tháng: ")

    new_player = {
        "player_id": player_id,
        "name": player_name,
        "role": player_role,
        "salary": salary,
        "status": "Active",
    }
    roster_list.append(new_player)

    print(f"\nThành công: Đã chiêu mộ tuyển thủ {player_name}.")
    logger.info("Signed new player %s with salary %s", player_name, salary)


# ─── CHỨC NĂNG 3: CẬP NHẬT LƯƠNG & TRẠNG THÁI ───────────────────────────────

def update_player_status(roster_list: list) -> None:
    """
    Cập nhật mức lương hoặc trạng thái thi đấu của một tuyển thủ.
    Bẫy lỗi nhập chữ vào ô lương. Chuẩn hóa ID đầu vào (Bẫy 3).

    Args:
        roster_list (list): Danh sách tuyển thủ (được cập nhật trực tiếp).

    Returns:
        None
    """
    print("\n--- CẬP NHẬT LƯƠNG & TRẠNG THÁI THI ĐẤU ---")

    # Bẫy 3: Chuẩn hóa ID
    player_id = input("Nhập mã tuyển thủ cần cập nhật: ").strip().upper()
    target_player = find_player_by_id(roster_list, player_id)

    if not target_player:
        print(f"Không tìm thấy tuyển thủ mang mã {player_id}.")
        logger.warning(
            "Failed to update player - Player ID %s not found", player_id
        )
        return

    # Hiển thị thông tin hiện tại
    print(f"\nTuyển thủ: {target_player['name']}")
    print(f"Vị trí: {target_player['role']}")
    print(f"Lương hiện tại: {target_player['salary']:,}")
    print(f"Trạng thái hiện tại: {target_player['status']}")

    print("\nBạn muốn cập nhật:")
    print("1. Cập nhật lương")
    print("2. Cập nhật trạng thái thi đấu")
    sub_choice = input("Chọn chức năng cập nhật (1-2): ").strip()

    if sub_choice == "1":
        old_salary = target_player["salary"]
        new_salary = input_valid_salary("Nhập mức lương mới: ")
        target_player["salary"] = new_salary
        print(f"\nThành công: Đã cập nhật lương cho tuyển thủ {player_id}.")
        logger.info(
            "Updated player %s salary from %s to %s",
            player_id, old_salary, new_salary,
        )

    elif sub_choice == "2":
        print("\nChọn trạng thái mới:")
        print("1. Active")
        print("2. Benched")
        status_choice = input("Nhập lựa chọn trạng thái (1-2): ").strip()

        if status_choice == "1":
            new_status = "Active"
        elif status_choice == "2":
            new_status = "Benched"
        else:
            print("Lựa chọn không hợp lệ.")
            return

        old_status = target_player["status"]
        target_player["status"] = new_status
        print(f"\nThành công: Đã cập nhật trạng thái cho tuyển thủ {player_id}.")
        logger.info(
            "Updated player %s status from %s to %s",
            player_id, old_status, new_status,
        )

    else:
        print("Lựa chọn không hợp lệ.")


# ─── CHỨC NĂNG 4: BÁO CÁO QUỸ LƯƠNG ─────────────────────────────────────────

def generate_payroll_report(roster_list: list) -> None:
    """
    Tạo báo cáo quỹ lương hàng tháng.
    Active → 100% lương gốc. Benched → 50% lương gốc (Bẫy 2 — logic đúng).
    Bẫy KeyError nếu tuyển thủ thiếu key 'salary' hoặc 'status'.

    Args:
        roster_list (list): Danh sách các dictionary tuyển thủ.

    Returns:
        None
    """
    print("\n--- BÁO CÁO QUỸ LƯƠNG HÀNG THÁNG ---")

    if not roster_list:
        print("Đội hình hiện đang trống. Tổng quỹ lương: 0.0")
        return

    header = (
        f"{'ID':<9}| {'Tên tuyển thủ':<16}| "
        f"{'Trạng thái':<11}| {'Lương gốc':<13}| {'Lương thực nhận'}"
    )
    print(header)
    print("-" * 80)

    total_payroll = 0.0
    has_error = False

    for player in roster_list:
        try:
            # Bẫy 2: Dùng hàm calculate_actual_pay với logic đúng (50% cho Benched)
            actual_pay = calculate_actual_pay(player)
            total_payroll += actual_pay

            print(
                f"{player['player_id']:<9}| "
                f"{player['name']:<16}| "
                f"{player['status']:<11}| "
                f"{player['salary']:<13,}| "
                f"{actual_pay:,}"
            )

        except KeyError as error:
            # Bẫy 3: Dữ liệu API thiếu key
            logger.error(
                "Missing key while generating payroll report: %s", error
            )
            print("Lỗi: Một tuyển thủ đang bị thiếu dữ liệu.")
            has_error = True

    print("-" * 80)

    if has_error:
        print(f"Tổng quỹ lương hàng tháng: 0.0")
    else:
        print(f"Tổng quỹ lương hàng tháng: {total_payroll:,}")
        logger.info(
            "Generated monthly payroll report. Total: %s", total_payroll
        )


# ─── VÒNG LẶP MENU CHÍNH ─────────────────────────────────────────────────────

def show_menu() -> None:
    """In ra menu chính của hệ thống quản lý đội hình."""
    print("\n===== HỆ THỐNG QUẢN LÝ ĐỘI HÌNH RIKKEI ESPORTS =====")
    print("1. Xem đội hình thi đấu hiện tại")
    print("2. Chiêu mộ tuyển thủ mới")
    print("3. Cập nhật lương & Trạng thái thi đấu")
    print("4. Báo cáo quỹ lương hàng tháng")
    print("5. Thoát hệ thống")
    print("=" * 50)


def run_application() -> None:
    """
    Vòng lặp chính của ứng dụng. Điều phối các chức năng
    dựa trên lựa chọn của HLV.

    Returns:
        None
    """
    logger.info("Roster management system started.")

    while True:
        show_menu()
        user_choice = input("Chọn chức năng (1-5): ").strip()

        if user_choice == "1":
            display_roster(roster)

        elif user_choice == "2":
            sign_player(roster)

        elif user_choice == "3":
            update_player_status(roster)

        elif user_choice == "4":
            generate_payroll_report(roster)

        elif user_choice == "5":
            print("Đang thoát hệ thống. Tạm biệt!")
            logger.info("Roster management system closed by user.")
            break

        else:
            print("Lựa chọn không hợp lệ. Vui lòng nhập số từ 1 đến 5.")
            logger.warning("Invalid menu choice selected: '%s'", user_choice)


# ─── ĐIỂM KHỞI CHẠY ──────────────────────────────────────────────────────────
if __name__ == "__main__":
    run_application()