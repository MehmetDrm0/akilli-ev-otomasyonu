"""Soru: "Yeni bir sahne eklersem kodda ne değişir?"

Cevap: yalnızca yeni bir SceneCreator alt sınıfı yazılır ve kaydedilir. SmartHomeFacade ve
diğer mevcut sınıflara dokunulmaz (Factory Method). Çalıştırma: python -m examples.yeni_sahne_ornegi
"""
from akilli_ev import (LumaFactory, MacroCommand, NovaFactory, SceneCreator,
                       SetBrightnessCommand, SetTemperatureCommand, SmartHomeFacade)


class PartySceneCreator(SceneCreator):      # YENİ ConcreteCreator (tek yeni sınıf)
    name = "parti"

    def create_scene(self, hub):
        cmds = [SetBrightnessCommand(hub.light(r), 100) for r in hub.rooms()]
        cmds.append(SetTemperatureCommand(hub.thermostat, 21))
        return MacroCommand(self.name, cmds)


if __name__ == "__main__":
    home = SmartHomeFacade()
    home.add_light("salon", LumaFactory())
    home.add_light("mutfak", NovaFactory())
    home.set_thermostat(LumaFactory())

    print("Önceki sahneler:", home.scene_names())
    home.register_scene(PartySceneCreator())
    print("Sonraki sahneler:", home.scene_names())
    home.run_scene("parti")
    home.undo()
