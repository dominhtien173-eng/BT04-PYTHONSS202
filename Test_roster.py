"""
Unit Tests — Hệ Thống Quản Lý Đội Hình Rikkei Esports
=======================================================
Bảo vệ logic cốt lõi của hàm calculate_actual_pay(player_dict).
Chạy bằng lệnh: python -m pytest test_roster.py -v
hoặc:           python -m unittest test_roster -v
"""

import unittest
from Roster_main import calculate_actual_pay


class TestCalculateActualPay(unittest.TestCase):
    """Test suite cho hàm calculate_actual_pay."""

    # ── Test Case 1: Tuyển thủ Active → nhận 100% lương ──────────────────────
    def test_active_player_receives_full_salary(self):
        """Tuyển thủ Active phải nhận đúng 100% lương gốc."""
        player = {
            "player_id": "P01",
            "name": "Faker",
            "role": "Mid Lane",
            "salary": 5000.0,
            "status": "Active",
        }
        actual_pay = calculate_actual_pay(player)
        self.assertEqual(actual_pay, 5000.0)

    # ── Test Case 2: Tuyển thủ Benched → nhận 50% lương ─────────────────────
    def test_benched_player_receives_half_salary(self):
        """Tuyển thủ Benched phải nhận đúng 50% lương gốc (Bẫy 2)."""
        player = {
            "player_id": "P03",
            "name": "Ruler",
            "role": "ADC",
            "salary": 6000.0,
            "status": "Benched",
        }
        actual_pay = calculate_actual_pay(player)
        self.assertEqual(actual_pay, 3000.0)

    # ── Test Case 3: Lương gốc = 0 → vẫn trả về 0 cho cả 2 trạng thái ───────
    def test_zero_salary_returns_zero(self):
        """Tuyển thủ có lương gốc 0 thì lương thực nhận cũng là 0."""
        player_active = {
            "player_id": "P10",
            "name": "TestA",
            "role": "Support",
            "salary": 0.0,
            "status": "Active",
        }
        player_benched = {
            "player_id": "P11",
            "name": "TestB",
            "role": "Support",
            "salary": 0.0,
            "status": "Benched",
        }
        self.assertEqual(calculate_actual_pay(player_active),  0.0)
        self.assertEqual(calculate_actual_pay(player_benched), 0.0)

    # ── Test Case 4: Lương lẻ (float) tính chính xác ─────────────────────────
    def test_benched_player_float_salary(self):
        """Kiểm tra độ chính xác khi lương gốc là số thập phân."""
        player = {
            "player_id": "P02",
            "name": "Oner",
            "role": "Jungle",
            "salary": 3500.0,
            "status": "Benched",
        }
        actual_pay = calculate_actual_pay(player)
        self.assertAlmostEqual(actual_pay, 1750.0, places=2)

    # ── Test Case 5: Bẫy — Dictionary thiếu key 'salary' → KeyError ──────────
    def test_missing_salary_key_raises_key_error(self):
        """Phải ném KeyError nếu dictionary tuyển thủ thiếu key 'salary'."""
        player_without_salary = {
            "player_id": "P99",
            "name": "Ghost",
            "role": "ADC",
            "status": "Active",
            # key 'salary' bị thiếu — mô phỏng dữ liệu bẩn từ API
        }
        with self.assertRaises(KeyError):
            calculate_actual_pay(player_without_salary)

    # ── Test Case 6: Bẫy — Dictionary thiếu key 'status' → KeyError ──────────
    def test_missing_status_key_raises_key_error(self):
        """Phải ném KeyError nếu dictionary tuyển thủ thiếu key 'status'."""
        player_without_status = {
            "player_id": "P98",
            "name": "Phantom",
            "role": "Jungle",
            "salary": 4000.0,
            # key 'status' bị thiếu
        }
        with self.assertRaises(KeyError):
            calculate_actual_pay(player_without_status)


if __name__ == "__main__":
    unittest.main(verbosity=2)