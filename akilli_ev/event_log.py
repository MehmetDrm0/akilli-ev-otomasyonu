"""SINGLETON (Yaratımsal): sistemde tek bir olay günlüğü vardır.

Hub, komut yöneticisi ve sahneler aynı kayda yazar; böylece olayların tek ve sıralı bir
geçmişi (ör. alarm geçmişi) tutulur. Birden fazla örnek olsaydı kayıtlar parçalanır,
zaman sırası bozulurdu.
"""
import threading
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Event:
    time: datetime
    source: str
    message: str
    level: str = "INFO"

    def __str__(self) -> str:
        return f"{self.time:%H:%M:%S} [{self.level}] {self.source}: {self.message}"


class EventLog:                             # Singleton
    _instance = None
    _creation_lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:                         # 1. denetim: kilitsiz hızlı yol
            with cls._creation_lock:
                if cls._instance is None:                 # 2. denetim: kilit altında (çok iş parçacıklı güvenlik)
                    inst = super().__new__(cls)
                    inst._entries = []
                    inst._entries_lock = threading.Lock()
                    cls._instance = inst
        return cls._instance                              # EventLog() her zaman aynı nesneyi döndürür

    @classmethod
    def instance(cls) -> "EventLog":
        """Tek örneğe erişim noktası."""
        return cls()

    def record(self, source: str, message: str, level: str = "INFO") -> Event:
        event = Event(datetime.now(), source, message, level)
        with self._entries_lock:
            self._entries.append(event)
        return event

    def entries(self, level: str = None) -> list:
        """Kayıtların kopyasını döndürür (dışarıdan değiştirilemez); isteğe bağlı seviye süzgeci."""
        with self._entries_lock:
            items = list(self._entries)
        return items if level is None else [e for e in items if e.level == level]

    def clear(self) -> None:
        with self._entries_lock:
            self._entries.clear()
