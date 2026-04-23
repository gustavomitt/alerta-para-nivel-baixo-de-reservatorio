import network
import time
import urequests as requests
from machine import Pin
from config import WIFI_SSID, WIFI_PASSWORD, TOKEN, CHAT_ID, DEBUG

SENSOR_PIN = 14   # D5 (GPIO14)
LED_PIN = 2       # LED onboard (D4 normalmente)

# ===== LOGGING =====
def log(msg):
    if DEBUG:
        print("[DEBUG]", msg)

def log_config():
    if not DEBUG:
        return
    print("=" * 40)
    print("[DEBUG] Configurações carregadas:")
    print("  WIFI_SSID    :", WIFI_SSID)
    print("  WIFI_PASSWORD:", WIFI_PASSWORD)
    print("  TOKEN        :", TOKEN[:10] + "***" if TOKEN else "(vazio)")
    print("  CHAT_ID      :", CHAT_ID if CHAT_ID else "(vazio)")
    print("  SENSOR_PIN   :", SENSOR_PIN)
    print("  LED_PIN      :", LED_PIN)
    print("=" * 40)

# ===== TELEGRAM =====
def _urlencode(s):
    safe = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_.~'
    result = []
    for char in s:
        if char in safe:
            result.append(char)
        else:
            for byte in char.encode('utf-8'):
                result.append('%{:02X}'.format(byte))
    return ''.join(result)

def send_telegram_message(message):
    url = "https://api.telegram.org/bot{}/sendMessage?chat_id={}&text={}".format(
        TOKEN, CHAT_ID, _urlencode(message)
    )
    try:
        log("URL: " + url)
        r = requests.get(url)
        log("Status: " + str(r.status_code) + " " + r.text)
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
log_config()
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
            log("ALERTA: nível baixo")
            send_telegram_message("⚠️ ALERTA: Nível baixo!\nVerifique o reservatório.")
            ultimo_estado = "baixo"
    else:
        led_off()
        if ultimo_estado != "normal":
            log("Nível normal")
            send_telegram_message("✅ Nível normal.")
            ultimo_estado = "normal"

    time.sleep(2)