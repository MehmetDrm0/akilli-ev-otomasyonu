"""FACTORY METHOD (Yaratımsal): her sahne yaratıcı alt sınıfı kendi komut dizisini üretir.

Sahneler daha önce SmartHomeFacade içinde birer metottu; her yeni sahne Facade'ı değiştirmeyi
gerektirirdi. Artık Facade yalnızca SceneCreator arayüzünü bilir.
"""
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

from .commands import (Command, CommandInvoker, MacroCommand,
                       SetBrightnessCommand, SetTemperatureCommand)
from .event_log import EventLog

if TYPE_CHECKING:
    from .mediator import HomeHub


class SceneCreator(ABC):                    # Creator
    name = ""

    @abstractmethod
    def create_scene(self, hub: "HomeHub") -> Command:     # factory method
        ...

    def activate(self, hub: "HomeHub", invoker: CommandInvoker) -> None:   # ortak akış
        scene = self.create_scene(hub)      # her seferinde YENİ komut nesnesi (geri alma bozulmaz)
        EventLog.instance().record("Sahne", f"'{self.name}' etkinleştiriliyor")
        invoker.run(scene)


class FilmSceneCreator(SceneCreator):       # ConcreteCreator
    name = "film"

    def create_scene(self, hub):
        cmds = [SetBrightnessCommand(hub.light(r), 20 if r == "salon" else 0) for r in hub.rooms()]
        cmds.append(SetTemperatureCommand(hub.thermostat, 22))
        return MacroCommand(self.name, cmds)


class SleepSceneCreator(SceneCreator):      # ConcreteCreator
    name = "uyku"

    def create_scene(self, hub):
        cmds = [SetBrightnessCommand(hub.light(r), 0) for r in hub.rooms()]
        cmds.append(SetTemperatureCommand(hub.thermostat, 19))
        return MacroCommand(self.name, cmds)


class MorningSceneCreator(SceneCreator):    # ConcreteCreator (yeni sahne: yalnızca yeni bir sınıf)
    name = "sabah"

    def create_scene(self, hub):
        cmds = [SetBrightnessCommand(hub.light(r), 60) for r in hub.rooms()]
        cmds.append(SetTemperatureCommand(hub.thermostat, 22))
        return MacroCommand(self.name, cmds)
