import network
import time
import urequests as requests
from machine import Pin
from config import WIFI_SSID, WIFI_PASSWORD, TOKEN, CHAT_ID

SENSOR_PIN = 14   # D5 (GPIO14)
LED_PIN = 2       # LED onboard (D4 normalmente)

# ===== TELEGRAM =====
def send_telegram_message(message):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": message}
    try:
        requests.post(url, data=payload)
        print("Mensagem enviada:", message)
    except Exception as e:
        print("Erro ao enviar mensagem:", e)

# ===== WIFI =====
def conectar_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    
    if not wlan.isconnected():
        print("Conectando ao Wi-Fi...")
        wlan.connect(WIFI_SSID, WIFI_PASSWORD)
        
        while not wlan.isconnected():
            time.sleep(1)
    
    print("Wi-Fi conectado:", wlan.ifconfig())

# ===== SETUP =====
sensor = Pin(SENSOR_PIN, Pin.IN)   # pull-up é externo (resistor 10k)
led = Pin(LED_PIN, Pin.OUT)

# LED onboard é invertido
def led_on():
    led.value(0)

def led_off():
    led.value(1)

# ===== MAIN =====
conectar_wifi()

ultimo_estado = None

while True:
    leitura = sensor.value()

    # Lógica:
    # HIGH (1) = sem água = nível baixo
    # LOW  (0) = com água = nível OK
    nivel_baixo = (leitura == 1)

    if nivel_baixo:
        led_on()
        if ultimo_estado != "baixo":
            print("ALERTA: nível baixo")
            send_telegram_message("⚠️ ALERTA: Nível baixo!\nVerifique o reservatório.")
            ultimo_estado = "baixo"
    else:
        led_off()
        if ultimo_estado != "normal":
            print("Nível normal")
            send_telegram_message("✅ Nível normal.")
            ultimo_estado = "normal"

    time.sleep(2)