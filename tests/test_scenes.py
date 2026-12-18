"""FACTORY METHOD: sahne yaratıcıları komut üretir; Facade yalnızca SceneCreator arayüzünü bilir."""
from akilli_ev import (EventLog, FilmSceneCreator, LumaFactory, MacroCommand, MorningSceneCreator,
                       NovaFactory, SceneCreator, SetBrightnessCommand, SetTemperatureCommand,
                       SleepSceneCreator, SmartHomeFacade)
from tests.helpers import QuietTestCase


def make_home():
    home = SmartHomeFacade()
    home.add_light("salon", LumaFactory())
    home.add_light("mutfak", NovaFactory())
    home.add_light("yatak odası", NovaFactory())
    home.set_thermostat(LumaFactory())
    return home


class SceneCreatorTests(QuietTestCase):
    def test_creator_is_abstract(self):
        with self.assertRaises(TypeError):
            SceneCreator()

    def test_factory_method_returns_a_new_macro_each_call(self):
        hub = make_home()._hub
        creator = FilmSceneCreator()
        first, second = creator.create_scene(hub), creator.create_scene(hub)
        self.assertIsInstance(first, MacroCommand)
        self.assertIsNot(first, second)

    def test_creating_a_scene_does_not_execute_it(self):
        home = make_home()
        FilmSceneCreator().create_scene(home._hub)
        self.assertEqual(home.brightness("salon"), 0)
        self.assertEqual(home.target_temperature(), 20)

    def test_each_concrete_creator_has_its_own_name_and_steps(self):
        home = make_home()
        for creator, name in ((FilmSceneCreator(), "film"), (SleepSceneCreator(), "uyku"),
                              (MorningSceneCreator(), "sabah")):
            self.assertEqual(creator.name, name)
            self.assertEqual(creator.create_scene(home._hub).describe(), f"Sahne '{name}' (4 adım)")

    def test_default_scene_names_are_registered(self):
        self.assertEqual(make_home().scene_names(), ["film", "sabah", "uyku"])


class SceneEffectTests(QuietTestCase):
    def test_morning_scene_lights_every_room_and_warms_the_house(self):
        home = make_home()
        home.run_scene("sabah")
        self.assertEqual([home.brightness(r) for r in ("salon", "mutfak", "yatak odası")], [60, 60, 60])
        self.assertEqual(home.target_temperature(), 22)

    def test_morning_scene_can_be_undone(self):
        home = make_home()
        home.run_scene("sabah")
        home.undo()
        self.assertEqual(home.brightness("salon"), 0)
        self.assertEqual(home.target_temperature(), 20)

    def test_activation_is_recorded_in_the_event_log(self):
        home = make_home()
        home.run_scene("film")
        sources = [(e.source, e.message) for e in EventLog.instance().entries()]
        self.assertIn(("Sahne", "'film' etkinleştiriliyor"), sources)


class ExtensibilityTests(QuietTestCase):
    def test_new_scene_needs_only_a_new_creator_class(self):
        class PartySceneCreator(SceneCreator):      # yalnızca yeni bir sınıf
            name = "parti"

            def create_scene(self, hub):
                cmds = [SetBrightnessCommand(hub.light(r), 100) for r in hub.rooms()]
                cmds.append(SetTemperatureCommand(hub.thermostat, 21))
                return MacroCommand(self.name, cmds)

        home = make_home()
        home.register_scene(PartySceneCreator())
        self.assertIn("parti", home.scene_names())
        home.run_scene("parti")
        self.assertEqual(home.brightness("mutfak"), 100)
        self.assertEqual(home.target_temperature(), 21)

    def test_registering_same_name_replaces_the_scene(self):
        class DimFilm(SceneCreator):
            name = "film"

            def create_scene(self, hub):
                return MacroCommand(self.name, [SetBrightnessCommand(hub.light("salon"), 5)])

        home = make_home()
        home.register_scene(DimFilm())
        home.run_scene("film")
        self.assertEqual(home.brightness("salon"), 5)
        self.assertEqual(home.brightness("mutfak"), 0)
