# Константы железа и путей (composition root использует их для сборки графа)

# I2C BME280
I2C_SDA = 4
I2C_SCL = 5

# SPI MAX31855
SPI_SCK = 12
SPI_MISO = 13
SPI_CS = 10

# Реле (active-low: LOW = включено)
# Реле обогрева платы (Board heating relay) — управляется от датчика BME280
BOARD_HEATING_RELAY_PIN = 6
# Реле обогрева антифриза (Antifreeze relay) — управляется от датчика MAX31855 (термопара)
ANTIFREEZE_RELAY_PIN = 7

# Wi-Fi
AP_SSID = "ESP32_Setup"
AP_PASSWORD = "12345678"
WIFI_CONFIG_PATH = "/wifi_config.json"
RELAY_CONFIG_PATH = "/relay_config.json"

# Кнопка BOOT / сброс Wi-Fi (долгое удержание)
RESET_BUTTON_PIN = 0
RESET_BUTTON_HOLD_TIME_S = 3

# Порт HTTP
HTTP_PORT = 80
