import cv2
import time
import qrcode
from datetime import datetime


# ---------- CUSTOMER ID ----------
def get_customer_id():
    try:
        with open("customer_id.txt", "r") as f:
            cid = int(f.read())
    except:
        cid = 0

    cid += 1

    with open("customer_id.txt", "w") as f:
        f.write(str(cid))

    return cid


customer_id = get_customer_id()

phone_number = ""
entering_phone = True
input_buffer = ""

print("Enter phone number and press ENTER:")


# ---------- PRODUCT DATA ----------
prices = {
    "Aashirvaad": 250, "Boost": 300, "Chicken masala": 80, "Cashew": 500,
    "Chocolate": 100, "Cinthol soap": 40, "Colgate paste": 90, "Comfort": 120,
    "Dabur paste": 85, "Fortune oil": 180, "Gold winner": 170, "Garam masala": 60,
    "Hamam soap": 35, "Himalaya soap": 50, "Rice bag": 1200, "Rin powder": 70,
    "White sugar": 45, "Vicco vajradanti": 95, "Sunrise coffee": 150, "Oats": 130,
    "Pickle": 110, "Meera shampoo": 75, "Clinic plus": 85, "Tata salt": 25,
    "Chilli powder": 60,
    "Biscuit": 20, "Milk": 40, "Fries": 60, "Maggie": 15
}

# ---------- PRODUCT INDEX ----------
product_list = list(prices.keys())
product_map = {str(i + 1): item for i, item in enumerate(product_list)}

# ---------- CART ----------
cart = {}
total = 0
last_time = 0

# ---------- QR DETECTOR ----------
detector = cv2.QRCodeDetector()
last_scanned = ""
scan_time = 0


# ---------- PAYMENT QR ----------
def generate_qr(amount):
    data = f"upi://pay?pa=shop@upi&am={amount}"
    img = qrcode.make(data)
    img.save("payment.png")


# ---------- FINAL BILL ----------
def final_bill():
    now = datetime.now()
    print("\n----- FINAL BILL -----")
    print("Customer ID:", customer_id)
    print("Phone:", phone_number)
    print("Date:", now.strftime("%d-%m-%Y"))
    print("Time:", now.strftime("%H:%M:%S"))
    print("----------------------")

    for item, qty in cart.items():
        print(f"{item} x{qty} = {prices[item] * qty}")

    print("----------------------")
    print("TOTAL:", total)
    print("----------------------")


# ---------- CAMERA ----------
cam = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not cam.isOpened():
    print("Camera not detected!")
    exit()


# ---------- MAIN LOOP ----------
while True:
    ret, frame = cam.read()

    if not ret or frame is None:
        print("Camera error...")
        continue

    key = cv2.waitKey(1)

    # ---------- PHONE INPUT ----------
    if entering_phone:
        if key >= ord('0') and key <= ord('9'):
            phone_number += chr(key)

        elif key == 13:
            entering_phone = False
            print("Phone number saved:", phone_number)

        elif key == 8:
            phone_number = phone_number[:-1]

        cv2.putText(frame, "Enter Phone:", (10, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8,
                    (0, 255, 255), 2)

        cv2.putText(frame, phone_number, (10, 100),
                    cv2.FONT_HERSHEY_SIMPLEX, 1,
                    (0, 255, 0), 3)

        cv2.imshow("Smart Billing System", frame)
        continue

    current_time = time.time()

    # ---------- PRODUCT INPUT ----------
    if key >= ord('0') and key <= ord('9'):
        input_buffer += chr(key)

    elif key == 13:  # ENTER
        if input_buffer in product_map:
            item = product_map[input_buffer]

            cart[item] = cart.get(item, 0) + 1
            total += prices[item]

            print(item, "added")

        input_buffer = ""

    elif key == 8:  # BACKSPACE
        input_buffer = input_buffer[:-1]

    # ---------- OTHER CONTROLS ----------
    if current_time - last_time > 1:

        if key == ord('r'):
            if cart:
                last_item = list(cart.keys())[-1]

                cart[last_item] -= 1
                total -= prices[last_item]

                if cart[last_item] == 0:
                    del cart[last_item]

                print("Removed:", last_item)

        elif key == ord('p'):
            generate_qr(total)
            print("QR Generated - Press 'd' after payment")

        elif key == ord('d'):
            print("Payment Done ✅")
            final_bill()
            break

        elif key == ord('c'):
            print("Cash Payment Selected")
            final_bill()
            break

        last_time = current_time

    # ---------- OPTIONAL QR SCANNING ----------
    data, bbox, _ = detector.detectAndDecode(frame)

    if data:
        if data != last_scanned or (time.time() - scan_time > 2):
            if data in product_map:
                item = product_map[data]

                cart[item] = cart.get(item, 0) + 1
                total += prices[item]

                print(item, "added via QR")

                last_scanned = data
                scan_time = time.time()

    # ---------- DISPLAY ----------
    now = datetime.now()

    cv2.putText(frame, now.strftime("%d-%m-%Y %H:%M:%S"),
                (10, 20),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 0), 2)

    cv2.putText(frame, f"ID: {customer_id}", (400, 20),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                (0, 255, 255), 2)

    cv2.putText(frame, f"Phone: {phone_number}", (10, 300),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                (255, 255, 255), 2)

    # INPUT DISPLAY
    cv2.putText(frame, f"Select Item #: {input_buffer}",
                (300, 250),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 255), 2)

    # PRODUCT MENU (first 10 items)
    y_menu = 60
    for i, item in enumerate(product_list[:10]):
        text = f"{i+1}. {item}"
        cv2.putText(frame, text, (300, y_menu),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                    (255, 255, 255), 1)
        y_menu += 20

    # CART DISPLAY
    y = 60
    for item, qty in list(cart.items())[-5:]:
        text = f"{item} x{qty}"
        cv2.putText(frame, text, (10, y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                    (0, 255, 0), 2)
        y += 30

    cv2.putText(frame, f"Total: Rs {total}",
                (10, 250),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 0, 255), 3)

    cv2.imshow("Smart Billing System", frame)

    # EXIT
    if key == 27:
        final_bill()
        break


# ---------- CLEANUP ----------
cam.release()
cv2.destroyAllWindows()