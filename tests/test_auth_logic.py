import sys
from pathlib import Path
import pytest

# เพิ่ม Root Path ให้ Python มองเห็นโฟลเดอร์ src
sys.path.append(str(Path(__file__).parent.parent))

import src.script as auth


@pytest.fixture
def setup_temp_user_file(tmp_path, monkeypatch):
    """สร้างไฟล์ users.txt จำลองชั่วคราวสำหรับ Test"""
    user_file = tmp_path / "users.txt"
    user_file.write_text("")  # สร้างไฟล์เปล่าไว้รอ
    
    # Overwrite ตัวแปรในสคริปต์หลักให้อ่าน/เขียนที่ไฟล์ชั่วคราวนี้แทน
    monkeypatch.setattr(auth, "FILE", str(user_file))
    monkeypatch.setattr(auth, "FILEPATH", str(tmp_path) + "/")
    monkeypatch.setattr(auth, "FILENAME", "users.txt")
    
    return user_file


# --- TEST CASES FOR REGISTER ---

def test_register_success(setup_temp_user_file):
    """ทดสอบการสมัครสมาชิกสำเร็จ (ต้องได้ return 2)"""
    result = auth.register("rider", "Mike", "Wazowski", "mike@mail.com", "1234", "1234")
    assert result == 2
    
    # เช็กว่าเขียนลงไฟล์จำลองสำเร็จ
    content = setup_temp_user_file.read_text()
    assert "rider,Mike,Wazowski,mike@mail.com,1234" in content


def test_register_password_mismatch(setup_temp_user_file):
    """ทดสอบกรณีรหัสผ่านกับยืนยันรหัสผ่านไม่ตรงกัน (ต้องได้ return 1)"""
    result = auth.register("rider", "Mike", "Wazowski", "mike@mail.com", "1234", "5678")
    assert result == 1


def test_register_duplicate_email(setup_temp_user_file):
    """ทดสอบกรณีสมัครซ้ำด้วยอีเมลเดิม (ต้องได้ return 0)"""
    auth.register("rider", "Mike", "Wazowski", "mike@mail.com", "1234", "1234")
    result = auth.register("customer", "John", "Doe", "mike@mail.com", "9999", "9999")
    assert result == 0


# --- TEST CASES FOR LOGIN ---

def test_login_customer_success(setup_temp_user_file):
    """ทดสอบ Login สำหรับ Customer (ต้องได้ return 1)"""
    auth.register("customer", "John", "Doe", "john@mail.com", "pass123", "pass123")
    result = auth.login("john@mail.com", "pass123")
    assert result == 1


def test_login_rider_success(setup_temp_user_file):
    """ทดสอบ Login สำหรับ Rider (ต้องได้ return 2)"""
    auth.register("rider", "Mike", "Wazowski", "mike@mail.com", "pass123", "pass123")
    result = auth.login("mike@mail.com", "pass123")
    assert result == 2


def test_login_wrong_password(setup_temp_user_file):
    """ทดสอบ Login ด้วยรหัสผ่านผิด (ต้องได้ return 0)"""
    auth.register("rider", "Mike", "Wazowski", "mike@mail.com", "pass123", "pass123")
    result = auth.login("mike@mail.com", "wrongpass")
    assert result == 0


def test_login_user_not_found(setup_temp_user_file):
    """ทดสอบ Login ด้วยอีเมลที่ไม่มีในระบบ (ต้องได้ return 0)"""
    result = auth.login("nobody@mail.com", "1234")
    assert result == 0