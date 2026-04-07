from langchain_core.tools import tool
from typing import Dict, Any
import logging

# Thiết lập logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

FLIGHTS_DB = {
    ("Hà Nội", "Đà Nẵng"): [
        {"airline": "Vietnam Airlines", "departure": "06:00", "arrival": "07:20", "price": 1_450_000, "class": "economy"},
        {"airline": "Vietnam Airlines", "departure": "14:00", "arrival": "15:20", "price": 2_800_000, "class": "business"},
        {"airline": "VietJet Air", "departure": "08:30", "arrival": "09:50", "price": 890_000, "class": "economy"},
        {"airline": "Bamboo Airways", "departure": "11:00", "arrival": "12:20", "price": 1_200_000, "class": "economy"},
    ],
    ("Hà Nội", "Phú Quốc"): [
        {"airline": "Vietnam Airlines", "departure": "07:00", "arrival": "09:15", "price": 2_100_000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "10:00", "arrival": "12:15", "price": 1_350_000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "16:00", "arrival": "18:15", "price": 1_100_000, "class": "economy"},
    ],
    ("Hà Nội", "Hồ Chí Minh"): [
        {"airline": "Vietnam Airlines", "departure": "06:00", "arrival": "08:10", "price": 1_600_000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "07:30", "arrival": "09:40", "price": 950_000, "class": "economy"},
        {"airline": "Bamboo Airways", "departure": "12:00", "arrival": "14:10", "price": 1_300_000, "class": "economy"},
        {"airline": "Vietnam Airlines", "departure": "18:00", "arrival": "20:10", "price": 3_200_000, "class": "business"},
    ],
    ("Hồ Chí Minh", "Đà Nẵng"): [
        {"airline": "Vietnam Airlines", "departure": "09:00", "arrival": "10:20", "price": 1_300_000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "13:00", "arrival": "14:20", "price": 780_000, "class": "economy"},
    ],
    ("Hồ Chí Minh", "Phú Quốc"): [
        {"airline": "Vietnam Airlines", "departure": "08:00", "arrival": "09:00", "price": 1_000_000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "15:00", "arrival": "16:00", "price": 650_000, "class": "economy"},
    ],
}

HOTELS_DB = {
    "Đà Nẵng": [
        {"name": "Mường Thanh Luxury", "stars": 5, "price_per_night": 1_800_000, "area": "Mỹ Khê", "rating": 4.5},
        {"name": "Sala Danang Beach", "stars": 4, "price_per_night": 1_200_000, "area": "Mỹ Khê", "rating": 4.3},
        {"name": "Rivitel Danang", "stars": 3, "price_per_night": 650_000, "area": "Sơn Trà", "rating": 4.1},
        {"name": "Memory Hostel", "stars": 2, "price_per_night": 250_000, "area": "Hải Châu", "rating": 4.6},
        {"name": "Christina's Homestay", "stars": 2, "price_per_night": 350_000, "area": "An Thượng", "rating": 4.7},
    ],
    "Phú Quốc": [
        {"name": "Vinpearl Resort", "stars": 5, "price_per_night": 3_500_000, "area": "Bãi Dài", "rating": 4.4},
        {"name": "Sol by Meliá", "stars": 4, "price_per_night": 1_500_000, "area": "Bãi Trường", "rating": 4.2},
        {"name": "Lahana Resort", "stars": 3, "price_per_night": 800_000, "area": "Dương Đông", "rating": 4.0},
        {"name": "9Station Hostel", "stars": 2, "price_per_night": 200_000, "area": "Dương Đông", "rating": 4.5},
    ],
    "Hồ Chí Minh": [
        {"name": "Rex Hotel", "stars": 5, "price_per_night": 2_800_000, "area": "Quận 1", "rating": 4.3},
        {"name": "Liberty Central", "stars": 4, "price_per_night": 1_400_000, "area": "Quận 1", "rating": 4.1},
        {"name": "Cochin Zen Hotel", "stars": 3, "price_per_night": 550_000, "area": "Quận 3", "rating": 4.4},
        {"name": "The Common Room", "stars": 2, "price_per_night": 180_000, "area": "Quận 1", "rating": 4.6},
    ],
}

@tool
def search_flights(origin: str, destination: str) -> str:
    """
    Tra cứu chuyến bay dựa trên điểm khởi hành (origin) và điểm đến (destination).
    Danh sách được sắp xếp theo giá tăng dần (rẻ nhất ở đầu).
    Cách dùng:
    - origin: Tên thành phố xuất phát (VD: 'Hà Nội', 'Hồ Chí Minh', 'Đà Nẵng')
    - destination: Tên thành phố đến (VD: 'Đà Nẵng', 'Phú Quốc', 'Hồ Chí Minh')
    """
    logging.info(f"Đang thực thi search_flights với origin={origin}, destination={destination}")
    try:
        route = (origin, destination)
        flights = FLIGHTS_DB.get(route)
        if not flights:
            msg = f"Không tìm thấy chuyến bay nào từ {origin} đến {destination}."
            logging.warning(msg)
            return msg
        
        # Sắp xếp chuyến bay theo giá tăng dần (rẻ nhất ở đầu)
        flights_sorted = sorted(flights, key=lambda x: x['price'])
        
        result = f"Danh sách chuyến bay từ {origin} đi {destination} (sắp xếp theo giá từ rẻ đến đắt):\n"
        for idx, f in enumerate(flights_sorted, 1):
            result += f"{idx}. Hãng: {f['airline']} - Đi: {f['departure']} - Đến: {f['arrival']} - Giá: {f['price']:,} VNĐ - Nhóm: {f['class']}\n"
        
        logging.info("Tìm thấy danh sách chuyến bay thành công.")
        return result
    except Exception as e:
        error_msg = f"Đã xảy ra lỗi khi tra cứu chuyến bay: {e}"
        logging.error(error_msg)
        return error_msg

@tool
def search_hotels(city: str, max_price_per_night: int) -> str:
    """
    Tra cứu khách sạn tại một thành phố với định mức giá tối đa mỗi đêm.
    Cách dùng:
    - city: Tên thành phố muốn tìm khách sạn (VD: 'Đà Nẵng', 'Phú Quốc', 'Hồ Chí Minh')
    - max_price_per_night: Giá phòng tối đa mỗi đêm mà khách mong muốn (số nguyên, VNĐ).
    """
    logging.info(f"Đang thực thi search_hotels với city={city}, max_price_per_night={max_price_per_night}")
    try:
        hotels_in_city = HOTELS_DB.get(city)
        if not hotels_in_city:
            msg = f"Không có dữ liệu khách sạn tại thành phố {city}."
            logging.warning(msg)
            return msg
        
        matched_hotels = [h for h in hotels_in_city if h["price_per_night"] <= max_price_per_night]
        
        if not matched_hotels:
            msg = f"Không tìm thấy khách sạn nào ở {city} có giá dưới {max_price_per_night:,} VNĐ/đêm."
            logging.warning(msg)
            return msg
            
        # Sort asc by price
        matched_hotels.sort(key=lambda x: x["price_per_night"])
        
        result = f"Danh sách khách sạn phù hợp ở {city} (Giá <= {max_price_per_night:,} VNĐ):\n"
        for idx, h in enumerate(matched_hotels, 1):
            result += f"{idx}. Khách sạn {h['name']} ({h['stars']} sao) - Khu vực {h['area']} - Đánh giá: {h['rating']} - Giá: {h['price_per_night']:,} VNĐ/đêm\n"
        
        logging.info("Tìm thấy danh sách khách sạn thành công.")
        return result
    except Exception as e:
        error_msg = f"Đã xảy ra lỗi khi tra cứu khách sạn: {e}"
        logging.error(error_msg)
        return error_msg

@tool
def calculate_budget(total_budget: int, expenses: Dict[str, int]) -> str:
    """
    Tính toán số tiền còn lại sau khi chi trả các khoản từ một tổng ngân sách ban đầu.
    - total_budget: Tổng số tiền khách hàng có (VD: 5000000)
    - expenses: Dictionary chứa tên các khoản tiền và lượng tiền (VD: {'Vé máy bay': 1500000, 'Khách sạn': 1200000})
    Trả về chi tiết các khoản chi và trạng thái ngân sách so với giá trị cho phép.
    """
    logging.info(f"Đang thực thi calculate_budget với total={total_budget}, expenses={expenses}")
    try:
        total_expenses = sum(expenses.values())
        remaining = total_budget - total_expenses
        
        result = "BẢNG TÍNH NGÂN SÁCH:\n"
        result += "-" * 30 + "\n"
        result += f"Tổng ngân sách: {total_budget:,} VNĐ\n"
        result += "Các khoản chi:\n"
        for name, amount in expenses.items():
            result += f"- {name}: {amount:,} VNĐ\n"
        result += "-" * 30 + "\n"
        result += f"Tổng chi phí: {total_expenses:,} VNĐ\n"
        result += f"Số tiền còn lại: {remaining:,} VNĐ\n\n"
        
        if remaining >= 0:
            result += f"Trạng thái: Hợp lý (Còn dư {remaining:,} VNĐ)."
        else:
            result += f"Trạng thái: Vượt ngân sách (Thiếu {abs(remaining):,} VNĐ). Vui lòng chọn lại các dịch vụ rẻ hơn."
            
        logging.info("Tính toán ngân sách thành công.")
        return result
    except Exception as e:
        error_msg = f"Đã xảy ra lỗi khi tính toán ngân sách. Vui lòng kiểm tra lại định dạng chi phí. Chi tiết: {e}"
        logging.error(error_msg)
        return error_msg
