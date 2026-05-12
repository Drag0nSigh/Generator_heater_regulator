"""
Библиотека для работы с датчиком MAX31855 (термопарный датчик)
Работает по SPI интерфейсу
"""
from machine import SPI, Pin
import time

class MAX31855:
    """Класс для работы с датчиком MAX31855"""
    
    # Константы для ошибок
    ERROR_OPEN = 0x01  # Обрыв термопары
    ERROR_SHORT_GND = 0x02  # Замыкание на землю
    ERROR_SHORT_VCC = 0x04  # Замыкание на питание
    
    def __init__(self, spi, cs_pin):
        """
        Инициализация MAX31855
        
        Args:
            spi: объект SPI
            cs_pin: пин Chip Select (CS)
        """
        self.spi = spi
        self.cs = Pin(cs_pin, Pin.OUT)
        self.cs.value(1)  # CS высокий уровень (неактивен)
        
    def read_raw(self):
        """
        Чтение 32-битных данных с датчика
        
        Returns:
            32-битное значение
        """
        self.cs.value(0)  # Активируем CS
        time.sleep_us(100)  # Небольшая задержка
        
        # Читаем 4 байта
        data = self.spi.read(4)
        
        self.cs.value(1)  # Деактивируем CS
        
        # Объединяем байты в 32-битное значение
        value = (data[0] << 24) | (data[1] << 16) | (data[2] << 8) | data[3]
        return value
    
    def read_temp_thermocouple(self):
        """
        Чтение температуры термопары
        
        Returns:
            Температура в градусах Цельсия или None при ошибке
        """
        raw = self.read_raw()
        
        # Проверка на ошибки
        if raw & 0x7:
            return None  # Ошибка чтения
        
        # Извлекаем температуру термопары (биты 31-18)
        # Температура в формате 14-битного знакового числа
        temp_raw = (raw >> 18) & 0x3FFF
        
        # Преобразуем в знаковое число
        if temp_raw & 0x2000:  # Проверка знака (бит 13)
            temp_raw = temp_raw - 0x4000  # Отрицательное число
        
        # Температура в градусах Цельсия (разрешение 0.25°C)
        temperature = temp_raw * 0.25
        return temperature
    
    def read_temp_internal(self):
        """
        Чтение внутренней температуры датчика
        
        Returns:
            Температура в градусах Цельсия или None при ошибке
        """
        raw = self.read_raw()
        
        # Проверка на ошибки
        if raw & 0x7:
            return None  # Ошибка чтения
        
        # Извлекаем внутреннюю температуру (биты 15-4)
        # Температура в формате 12-битного знакового числа
        temp_raw = (raw >> 4) & 0xFFF
        
        # Преобразуем в знаковое число
        if temp_raw & 0x800:  # Проверка знака (бит 11)
            temp_raw = temp_raw - 0x1000  # Отрицательное число
        
        # Температура в градусах Цельсия (разрешение 0.0625°C)
        temperature = temp_raw * 0.0625
        return temperature
    
    def read_fault(self):
        """
        Чтение кода ошибки
        
        Returns:
            Код ошибки (0 = нет ошибки)
        """
        raw = self.read_raw()
        return raw & 0x7
    
    def get_fault_string(self):
        """
        Получить строковое описание ошибки
        
        Returns:
            Строка с описанием ошибки или None
        """
        fault = self.read_fault()
        if fault == 0:
            return None
        
        errors = []
        if fault & self.ERROR_OPEN:
            errors.append("Обрыв термопары")
        if fault & self.ERROR_SHORT_GND:
            errors.append("Замыкание на землю")
        if fault & self.ERROR_SHORT_VCC:
            errors.append("Замыкание на питание")
        
        return ", ".join(errors)
    
    def read(self):
        """
        Чтение всех данных с датчика
        
        Returns:
            Кортеж (temp_thermocouple, temp_internal, fault_code, fault_string)
        """
        temp_tc = self.read_temp_thermocouple()
        temp_int = self.read_temp_internal()
        fault = self.read_fault()
        fault_str = self.get_fault_string()
        
        return (temp_tc, temp_int, fault, fault_str)
