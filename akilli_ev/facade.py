"""FACADE (Yapısal): istemci için tek ve basit giriş noktası."""
from .commands import CommandInvoker
from .event_log import EventLog
from .factories import DeviceFactory
from .mediator import HomeHub, MotionSensor, TemperatureSensor
from .scenes import FilmSceneCreator, MorningSceneCreator, SceneCreator, SleepSceneCreator


# =====================================================================
# FACADE - istemci için tek ve basit giriş noktası
# =====================================================================
class SmartHomeFacade:                      # Facade
    def __init__(self):
        self._invoker = CommandInvoker()
        self._hub = HomeHub(self._invoker)
        self._motion: dict[str, MotionSensor] = {}
        self._temp_sensor = None
        self._scenes: dict[str, SceneCreator] = {}
        for creator in (FilmSceneCreator(), SleepSceneCreator(), MorningSceneCreator()):
            self.register_scene(creator)

    # kurulum
    def add_light(self, room: str, factory: DeviceFactory):
        self._hub.register_light(room, factory.create_light(room))
        self._motion[room] = MotionSensor(room, self._hub)

    def set_thermostat(self, factory: DeviceFactory):
        self._hub.register_thermostat(factory.create_thermostat("ana"))
        self._temp_sensor = TemperatureSensor("salon", self._hub)

    def wrap_light(self, room: str, decorator_cls, **kwargs):
        """Odadaki ışığı çalışma anında bir dekoratörle sarmalar (yeni dekoratör için bu sınıf değişmez)."""
        self._hub.register_light(room, decorator_cls(self._hub.light(room), **kwargs))

    def register_scene(self, creator: SceneCreator):
        """Yeni bir sahne yaratıcısı kaydeder (aynı adlı sahnenin yerine geçer)."""
        self._scenes[creator.name] = creator

    # kullanım
    def set_light(self, room: str, percent: int): self._hub.set_light(room, percent)
    def describe_light(self, room: str) -> str: return self._hub.light(room).describe()
    def brightness(self, room: str) -> int: return self._hub.light(room).get_brightness()
    def target_temperature(self) -> float: return self._hub.thermostat.get_target()
    def mode_name(self) -> str: return self._hub.modes.current_name
    def event_history(self, level: str = None) -> list: return EventLog.instance().entries(level)
    def run_scene(self, name: str):
        if name not in self._scenes:
            raise ValueError(f"Bilinmeyen sahne: {name}")
        self._scenes[name].activate(self._hub, self._invoker)

    def scene_names(self) -> list: return sorted(self._scenes)
    def set_mode(self, key: str): self._hub.modes.set_mode(key)
    def undo(self): self._invoker.undo()
    def motion(self, room: str): self._motion[room].trigger()
    def temperature(self, celsius: float): self._temp_sensor.report(celsius)
